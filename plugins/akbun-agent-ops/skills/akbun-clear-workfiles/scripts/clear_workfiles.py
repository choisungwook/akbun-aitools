# /// script
# requires-python = ">=3.11"
# ///
"""Find and delete files AI work sessions left behind, so the disk does not fill up.

scan    list candidates with size and age, biggest first (deletes nothing)
delete  delete only the given paths, and only if each is still a candidate kind
--selftest

Candidates:
  tmp      a direct child of an AI tool temp root (default: Claude Code's /private/tmp/claude-<uid>/ and
           $TMPDIR/claude-<uid>/), at any depth listed per session folder, untouched for --older-than hours
  ignored  an untracked, git-ignored path inside a repo given with --repo (render outputs, caches)
Tracked files, directories containing .git, the repo root, $HOME and anything outside these places are refused.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

KEEP_IGNORED = {".venv", "venv", "node_modules", ".env", ".git"}  # rebuilt slowly or holds secrets: never offered


def tmp_roots():
    uid = os.getuid()
    roots = {Path(f"/private/tmp/claude-{uid}"), Path(tempfile.gettempdir()) / f"claude-{uid}"}
    extra = os.environ.get("CLEAR_WORKFILES_TMP_ROOTS", "")
    roots |= {Path(p) for p in extra.split(os.pathsep) if p}
    return sorted(r.resolve() for r in roots if r.is_dir())


def size_of(p: Path) -> int:
    if p.is_symlink() or p.is_file():
        return p.lstat().st_size
    total = 0
    for dirpath, _, files in os.walk(p, onerror=lambda e: None):
        for f in files:
            try:
                total += (Path(dirpath) / f).lstat().st_size
            except OSError:
                pass
    return total


def newest_mtime(p: Path) -> float:
    newest = p.lstat().st_mtime
    if p.is_dir() and not p.is_symlink():
        for dirpath, dirs, files in os.walk(p, onerror=lambda e: None):
            for name in dirs + files:
                try:
                    newest = max(newest, (Path(dirpath) / name).lstat().st_mtime)
                except OSError:
                    pass
    return newest


def session_entries(folder: Path):
    try:
        entries = sorted(folder.iterdir())
    except OSError:
        return None
    if any(entry.name.casefold() == ".git" for entry in entries):
        return None
    return entries


def tmp_candidates(older_than_h: float, roots=None):
    """Session folders under each temp root. A session folder is idle when nothing inside changed recently."""
    cutoff = time.time() - older_than_h * 3600
    out = []
    for root in roots if roots is not None else tmp_roots():
        # Claude Code keeps sessions one or two levels down (<root>/s/<id>, <root>/<project>/<session>)
        for top in session_entries(root) or []:
            kids = session_entries(top) if not top.is_symlink() and top.is_dir() else []
            if kids is None:
                continue
            groups = kids if kids and all(k.is_dir() for k in kids) else [top]
            for p in groups:
                try:
                    if newest_mtime(p) < cutoff:
                        out.append(("tmp", p))
                except OSError:
                    continue
    return out


def ignored_candidates(repo: Path):
    r = subprocess.run(["git", "-C", str(repo), "status", "--ignored", "--porcelain", "-z"],
                       capture_output=True, text=True, check=True)
    top = Path(subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel"],
                              capture_output=True, text=True, check=True).stdout.strip())
    out = []
    for entry in r.stdout.split("\0"):
        if entry.startswith("!! "):
            p = top / entry[3:].rstrip("/")
            if not (set(p.relative_to(top).parts) & KEEP_IGNORED):
                out.append(("ignored", p))
    return out


def safe_tree(path: Path) -> bool:
    """A linked worktree has a .git file, a regular checkout a .git directory."""
    if path.name.casefold() == ".git":
        return False
    if path.is_symlink() or path.is_file():
        return True
    errors = []
    for _, dirs, files in os.walk(path, onerror=errors.append):
        if any(name.casefold() == ".git" for name in dirs + files):
            return False
    return not errors


def candidates(older_than_h: float, repos):
    rows = tmp_candidates(older_than_h) + [c for r in repos for c in ignored_candidates(Path(r))]
    return [(kind, path) for kind, path in rows if safe_tree(path)]


def match(raw: str, cands):
    """The candidate a user-given path names, or None.

    Only an exact candidate is accepted, so delete can never reach wider than scan offered: no `..`, no parent
    of a candidate, no live session. The parent is resolved (/var -> /private/var on macOS) but the last part is
    not, so a symlink is removed as a link and never followed.
    """
    if ".." in Path(raw).parts:
        return None
    p = Path(os.path.abspath(raw))
    key = Path(os.path.realpath(p.parent)) / p.name
    for kind, c in cands:
        if Path(os.path.realpath(c.parent)) / c.name == key:
            return kind, c
    return None


def human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f}{unit}" if unit == "B" else f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def disk_free(path="/"):
    return shutil.disk_usage(path).free


def cmd_scan(a):
    rows = candidates(a.older_than, a.repo)
    rows = [(kind, p, size_of(p), (time.time() - newest_mtime(p)) / 3600) for kind, p in rows]
    rows.sort(key=lambda r: -r[2])
    print(f"free disk: {human(disk_free())}")
    print("kind\tsize\tidle_h\tpath")
    for kind, p, size, age in rows:
        print(f"{kind}\t{human(size)}\t{age:.0f}\t{p}")
    print(f"total: {human(sum(r[2] for r in rows))} in {len(rows)} paths")


def remove(p: Path):
    """Delete p (a symlink as a link). Returns an error string, or None."""
    errors = []
    if p.is_dir() and not p.is_symlink():
        shutil.rmtree(p, onexc=lambda _fn, path, exc: errors.append(f"{path}: {exc}"))
    else:
        try:
            p.unlink()
        except OSError as exc:
            errors.append(str(exc))
    if p.exists() or p.is_symlink():
        return "; ".join(errors) or "still there"
    return None


def cmd_delete(a):
    if not a.yes:
        sys.exit("refusing without --yes: show the scan to the user and get their OK first")
    # ponytail: candidates are rebuilt right before deleting; a folder swapped between this check and rmtree is
    # not caught. Delete by open directory fd if that race ever matters.
    cands = candidates(a.older_than, a.repo)
    before, freed, bad = disk_free(), 0, []
    for raw in a.paths:
        hit = match(raw, cands)
        if hit is None:
            bad.append(f"refused\t{raw}\t(not a current scan candidate)")
            continue
        kind, p = hit
        n = size_of(p)
        err = remove(p)
        if err:
            bad.append(f"failed\t{p}\t{err}")
            continue
        freed += n
        print(f"deleted\t{kind}\t{human(n)}\t{p}")
    for line in bad:
        print(line)
    print(f"freed: {human(freed)}, free disk {human(before)} -> {human(disk_free())}")
    sys.exit(1 if bad else 0)


def selftest():
    from unittest.mock import patch

    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        root = d / "claude-tmp"
        old, new = root / "proj" / "old-session", root / "proj" / "live-session"
        for p in (old, new):
            p.mkdir(parents=True)
            (p / "render.png").write_bytes(b"x" * 2048)
        past = time.time() - 48 * 3600
        for p in (old / "render.png", old):
            os.utime(p, (past, past))
        found = [p for _, p in tmp_candidates(24, [root])]
        assert old in found and new not in found, found

        repo = d / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        (repo / ".gitignore").write_text("out/\n.venv/\nworktrees/\nprojects/\n")
        (repo / "out").mkdir()
        (repo / "out" / "a.png").write_bytes(b"y" * 100)
        (repo / ".venv").mkdir()
        (repo / "kept.txt").write_text("tracked")
        subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
        assert not tmp_candidates(0, [repo])
        assert not any(p.is_relative_to(repo) for _, p in tmp_candidates(0, [d]))
        blocked = root / "blocked"
        blocked.mkdir()
        original = Path.iterdir

        def deny_one(path):
            if path == blocked:
                raise PermissionError
            return original(path)

        with patch.object(Path, "iterdir", deny_one):
            paths = [p for _, p in tmp_candidates(0, [root])]
            assert blocked not in paths and old in paths
        ign = [p.name for _, p in ignored_candidates(repo)]
        assert ign == ["out"], ign  # .venv never offered, tracked file never offered

        os.environ["CLEAR_WORKFILES_TMP_ROOTS"] = str(root)
        outside = d / "outside"
        (outside / "sub").mkdir(parents=True)
        (outside / "old").mkdir()
        (outside / "old" / "precious").write_text("keep")
        (root / "proj" / "link").symlink_to(outside / "sub")
        cands = candidates(24, [repo])
        kind_of = lambda raw: (match(raw, cands) or ("none",))[0]  # noqa: E731
        assert kind_of(str(old)) == "tmp"
        assert match(str(new), cands) is None  # live session
        assert match(str(root / "proj"), cands) is None  # container of sessions
        assert match(str(root), cands) is None
        assert match(str(root / "proj" / "link" / ".." / "old"), cands) is None  # `..` through a symlink
        assert match(str(repo / "kept.txt"), cands) is None
        assert kind_of(str(repo / "out")) == "ignored"
        tree = repo / "worktrees" / "feature"
        tree.mkdir(parents=True)
        (tree / "pending.txt").write_text("pending")
        (repo / "worktrees" / "cache.txt").write_text("cache")
        (tree / ".git").write_text("gitdir: ../../.git/worktrees/feature\n")
        (repo / "projects" / "nested" / ".git").mkdir(parents=True)
        (repo / "projects" / "nested" / "pending.txt").write_text("pending")
        (repo / "out" / "link").symlink_to(tree, target_is_directory=True)
        fresh = candidates(24, [repo])
        assert match(str(repo / "worktrees"), fresh) is None
        assert match(str(repo / "projects"), fresh) is None
        assert match(str(repo / "out"), fresh) == ("ignored", (repo / "out").resolve())
        (repo / "out" / ".git").mkdir()
        assert match(str(repo / "out"), candidates(24, [repo])) is None
        (old / ".git").mkdir()
        for p in (old / ".git", old):
            os.utime(p, (past, past))
        assert match(str(old), candidates(24, [])) is None
        assert match(str(Path.home()), cands) is None
        # the link is a candidate only once idle; it is removed as a link and its target survives
        os.utime(root / "proj" / "link", (past, past), follow_symlinks=False)
        link = next(c for _, c in candidates(24, []) if c.name == "link")
        assert remove(link) is None and not link.is_symlink() and (outside / "sub").is_dir()
        assert remove(old) is None and not old.exists()
        assert (outside / "old" / "precious").exists()
        assert size_of(new) == 2048
    print("selftest ok")


def main():
    if "--selftest" in sys.argv:
        selftest()
        return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--older-than", type=float, default=24, help="hours a temp session folder must be idle")
    s.add_argument("--repo", action="append", default=[], help="repo whose ignored untracked paths are candidates")
    s.set_defaults(func=cmd_scan)
    x = sub.add_parser("delete")
    x.add_argument("paths", nargs="+")
    x.add_argument("--repo", action="append", default=[])
    x.add_argument("--older-than", type=float, default=24, help="must match the scan the user approved")
    x.add_argument("--yes", action="store_true")
    x.set_defaults(func=cmd_delete)
    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
