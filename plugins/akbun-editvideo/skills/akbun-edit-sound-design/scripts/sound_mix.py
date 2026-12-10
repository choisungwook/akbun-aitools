"""Sound design plan -> checked layers -> role stems + master at rules.json target loudness (+ muxed mp4).

  sound_mix.py scan   audio.wav [step]     RMS shape per step (default 0.5 s) to find builds, peaks, drops
  sound_mix.py check  plan.json            key and level check per layer
  sound_mix.py render plan.json --out DIR  stems/<role>.wav, master.wav, master.mp4 (if plan.video)
  sound_mix.py --selftest
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

RULES = json.loads((Path(__file__).resolve().parent.parent / "references" / "rules.json").read_text())
ROLES = RULES["roles"]
TARGET_LUFS = RULES["master"]["lufs"]
LUFS_TOL = RULES["master"]["lufs_tolerance"]
LIMIT_DBTP = RULES["master"]["true_peak_db"]
TP_TOL = RULES["master"]["true_peak_tolerance"]
DUCK_RAMP = RULES["duck"]["ramp_s"]
BELOW, ABOVE = RULES["check"]["peak_below_db"], RULES["check"]["peak_above_db"]


def ff(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    return r.stderr


def load(plan_path):
    plan = json.loads(Path(plan_path).read_text())
    base = Path(plan_path).resolve().parent
    for i, L in enumerate(plan["layers"]):
        L["file"] = str((base / L["file"]).resolve())
        L["_mono"] = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                                     "stream=channels", "-of", "csv=p=0", L["file"]],
                                    capture_output=True, text=True).stdout.strip() == "1"
        if L["role"] not in ROLES:
            sys.exit(f"layer {i}: unknown role {L['role']} (roles: {', '.join(ROLES)})")
    if plan.get("video"):
        plan["video"] = str((base / plan["video"]).resolve())
    return plan


def chain(L, duration):
    """Filter chain for one layer, output aligned to the timeline and exactly `duration` long."""
    src_in, src_out = L.get("in", 0), L["out"]
    length = src_out - src_in
    f = [# mono is copied to both sides at full level (plain upmix would drop it 3 dB)
         "pan=stereo|c0=c0|c1=c0" if L.get("_mono") else "aformat=channel_layouts=stereo",
         "aformat=sample_rates=48000", f"atrim=start={src_in}:end={src_out}", "asetpts=N/SR/TB", f"volume={L.get('gain_db', 0)}dB"]
    if L.get("lowpass"):
        f.append(f"lowpass=f={L['lowpass']}")
    if L.get("reverb"):
        f.append("aecho=0.8:0.6:60|140:0.35|0.2")
    if L.get("fade_in"):
        f.append(f"afade=t=in:d={L['fade_in']}")
    if L.get("fade_out"):
        f.append(f"afade=t=out:st={max(0, length - L['fade_out'])}:d={L['fade_out']}")
    # place by timestamp and let async resampling write the leading silence; adelay only shifted timestamps
    # in ffmpeg 9, so the wav came out with the clip at 0 s
    f += [f"asetpts=PTS+{L['at']}/TB", "aresample=48000:async=1:first_pts=0",
          f"apad=whole_dur={duration}", f"atrim=0:{duration}"]
    for a, b, db in L.get("duck", []):
        g = 10 ** (db / 20)
        f.append(f"volume='1-(1-{g:.4f})*clip(min(t-{a},{b}-t)/{DUCK_RAMP},0,1)':eval=frame")
    return ",".join(f)


def peak_db(L):
    """Peak dBFS of the layer segment after gain/filters (no fades, so it is the loudest it gets)."""
    probe = dict(L, at=0, fade_in=0, fade_out=0, duck=[])
    err = ff(["-i", L["file"], "-af", chain(probe, L["out"] - L.get("in", 0)) + ",volumedetect", "-f", "null", "-"])
    return float(re.search(r"max_volume: (-?[\d.]+|-inf) dB", err).group(1).replace("-inf", "-200"))


def scan(path, step=0.5):
    """RMS level per `step` seconds, as text bars. Pick music sections and riser peaks by shape, not by ear."""
    n = int(48000 * step)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
                        f"aresample=48000,asetnsamples=n={n}:p=0,astats=metadata=1:reset=1,"
                        "ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-", "-f", "null", "-"],
                       capture_output=True, text=True)
    levels = [float(v.replace("-inf", "-120")) for v in re.findall(r"RMS_level=(-?[\d.]+|-inf)", r.stdout)]
    for i, db in enumerate(levels):
        print(f"{i * step:7.1f}s {db:6.1f} dB " + "#" * max(0, int((db + 60) / 2)))
    return levels


def check(plan):
    problems = []
    key = plan.get("key")
    for i, L in enumerate(plan["layers"]):
        role, name = L["role"], f"{i}:{L['role']}:{Path(L['file']).name}"
        lo, hi = ROLES[role]["peak_db"]
        p = peak_db(L)
        if not lo - BELOW <= p <= hi + ABOVE:
            problems.append(f"{name} peak {p:.1f} dBFS outside {lo}..{hi}; change gain_db by {((lo + hi) / 2 - p):+.1f}")
        if ROLES[role]["key"] != "any" and L.get("key") and key and L["key"] != key:
            problems.append(f"{name} key {L['key']} != plan key {key}")
        if ROLES[role].get("required_key") and key and not L.get("key"):
            problems.append(f"{name} has no key; {role} must state its key")
        if L["at"] + L["out"] - L.get("in", 0) > plan["duration"] + 0.01:
            problems.append(f"{name} runs past plan duration {plan['duration']}s")
        print(f"{name:40s} at {L['at']:6.2f}s peak {p:6.1f} dBFS (target {lo}..{hi})")
    for p in problems:
        print("PROBLEM", p)
    return problems


def loudness(path):
    err = ff(["-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    summary = err[err.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary).group(1).replace("-inf", "-200"))
    return I, tp


def render(plan, out):
    out = Path(out)
    (out / "stems").mkdir(parents=True, exist_ok=True)
    dur = plan["duration"]
    raw = {}
    for role in ROLES:
        layers = [L for L in plan["layers"] if L["role"] == role]
        if not layers:
            continue
        args, graph = [], []
        for j, L in enumerate(layers):
            args += ["-i", L["file"]]
            graph.append(f"[{j}:a]{chain(L, dur)}[l{j}]")
        graph.append("".join(f"[l{j}]" for j in range(len(layers))) + f"amix=inputs={len(layers)}:normalize=0[o]")
        raw[role] = out / "stems" / f"_{role}.wav"
        ff([*args, "-filter_complex", ";".join(graph), "-map", "[o]", "-c:a", "pcm_s24le", str(raw[role])])
    args = sum((["-i", str(p)] for p in raw.values()), [])
    pre = out / "stems" / "_premaster.wav"
    ff([*args, "-filter_complex", f"amix=inputs={len(raw)}:normalize=0", "-c:a", "pcm_s24le", str(pre)])
    I, _ = loudness(pre)
    gain = TARGET_LUFS - I  # one linear gain for stems and master so stems sum to the master in Resolve
    for role, p in raw.items():
        ff(["-i", str(p), "-af", f"volume={gain:.2f}dB", "-c:a", "pcm_s24le", str(out / "stems" / f"{role}.wav")])
        p.unlink()
    lim = 10 ** (LIMIT_DBTP / 20)
    master = out / "master.wav"
    ff(["-i", str(pre), "-af", # limit at 192 kHz so inter-sample (true) peaks are caught, not just 48 kHz sample peaks
        f"volume={gain:.2f}dB,aresample=192000,alimiter=limit={lim:.4f}:level=disabled,aresample=48000",
        "-c:a", "pcm_s24le", str(master)])
    pre.unlink()
    I2, tp2 = loudness(master)
    print(f"master {master} {I2:.1f} LUFS, true peak {tp2:.1f} dBTP (gain {gain:+.1f} dB)")
    if abs(I2 - TARGET_LUFS) > LUFS_TOL or tp2 > LIMIT_DBTP + TP_TOL:
        print(f"PROBLEM master outside {TARGET_LUFS} LUFS +-{LUFS_TOL} / {LIMIT_DBTP} dBTP: lower the loudest layer (hit, boom) and render again")
    if plan.get("video"):
        mp4 = out / "master.mp4"
        ff(["-i", plan["video"], "-i", str(master), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "320k", "-shortest", str(mp4)])
        print(f"video  {mp4}")
    return I2, tp2


def selftest():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        ff(["-f", "lavfi", "-i", "aevalsrc=sin(2*PI*220*t):d=10", "-c:a", "pcm_s16le", str(d / "score.wav")])
        ff(["-f", "lavfi", "-i", "aevalsrc=sin(2*PI*330*t):d=10:s=96000", "-c:a", "pcm_s16le", str(d / "pad.wav")])
        ff(["-f", "lavfi", "-i", "anoisesrc=d=1:a=0.5", "-c:a", "pcm_s16le", str(d / "hit.wav")])
        plan = {"duration": 8, "key": "a-minor", "layers": [
            {"role": "score", "file": "score.wav", "at": 0, "in": 0, "out": 8, "gain_db": -9, "key": "a-minor",
             "fade_out": 2, "duck": [[3, 5, -10]]},
            {"role": "pad", "file": "pad.wav", "at": 1, "in": 2, "out": 6, "gain_db": -18, "key": "e-major"},
            {"role": "hit", "file": "hit.wav", "at": 4, "in": 0, "out": 1, "gain_db": -2, "lowpass": 800, "reverb": True},
        ]}
        (d / "plan.json").write_text(json.dumps(plan))
        problems = check(load(d / "plan.json"))
        assert any("key e-major" in p for p in problems), problems
        assert not any("score.wav peak" in p for p in problems), problems  # 0 dBFS sine at -9 dB gain sits inside -12..-6
        I, tp = render(load(d / "plan.json"), d / "out")
        assert abs(I - TARGET_LUFS) < LUFS_TOL, I
        assert tp <= LIMIT_DBTP + TP_TOL, tp
        assert {p.name for p in (d / "out" / "stems").iterdir()} == {"score.wav", "pad.wav", "hit.wav"}
        # the duck must actually lower the score between 3 s and 5 s
        quiet = ff(["-ss", "3.5", "-t", "1", "-i", str(d / "out/stems/score.wav"), "-af", "volumedetect", "-f", "null", "-"])
        loud = ff(["-ss", "1", "-t", "1", "-i", str(d / "out/stems/score.wav"), "-af", "volumedetect", "-f", "null", "-"])
        mv = lambda e: float(re.search(r"mean_volume: (-?[\d.]+)", e).group(1))
        assert mv(loud) - mv(quiet) > 8, (mv(loud), mv(quiet))
        pad = scan(d / "out/stems/pad.wav", 1.0)  # 96 kHz source placed at 1..5 s must stay there
        assert pad[0] < -90 and pad[2] > -40 and pad[6] < -90, pad
        lv = scan(d / "out/stems/score.wav", 1.0)
        assert len(lv) == 8 and lv[1] - lv[4] > 5, lv  # the duck shows up in the scan too
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) in (3, 4) and sys.argv[1] == "scan":
        scan(sys.argv[2], float(sys.argv[3]) if len(sys.argv) == 4 else 0.5)
    elif len(sys.argv) >= 3 and sys.argv[1] == "check":
        sys.exit(1 if check(load(sys.argv[2])) else 0)
    elif len(sys.argv) == 5 and sys.argv[1] == "render" and sys.argv[3] == "--out":
        render(load(sys.argv[2]), sys.argv[4])
    else:
        sys.exit(__doc__)
