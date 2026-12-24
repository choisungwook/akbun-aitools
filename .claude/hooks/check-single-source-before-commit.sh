#!/bin/bash
# git commit 직전에만 동작한다. plugins/*/skills/가 바뀌었는데 'SINGLE_SOURCE_CHECKED=1' 표시가 없으면 막고,
# 역할(디자인 값·그리기·움직임·타이밍·규칙 문장)마다 원천이 저장소 안 한 곳인지 AI에게 검사시킨다.
# Claude Code·Codex: stdin .tool_input.command, 막으면 stderr + exit 2.
# Antigravity(--agy): stdin .toolCall.args.CommandLine, 막으면 stdout {"decision":"deny"}, 아니면 {}.
# --selftest: 임시 저장소와 그 worktree에서 여러 경우를 돌린다.

if [ "$1" = --selftest ]; then
  self="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
  tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
  git -C "$tmp" init -q && git -C "$tmp" -c user.name=t -c user.email=t@t commit -q --allow-empty -m init
  mkdir -p "$tmp/plugins/p/skills/s" "$tmp/docs"
  run() { printf '{"tool_input":{"command":%s}}' "$(jq -Rn --arg c "$1" '$c')" | CLAUDE_PROJECT_DIR="$tmp" bash "$self" 2>/dev/null; echo $?; }
  fail=0
  check() { [ "$2" = "$3" ] && echo "ok   $1" || { echo "FAIL $1 (want $2, got $3)"; fail=1; }; }
  echo a > "$tmp/plugins/p/skills/s/SKILL.md"; git -C "$tmp" add plugins
  check "(a) skill 변경 + 표시 없음 → 막힘" 2 "$(run 'git -C . commit -m "x"')"
  check "(b) 표시 있음 → 통과" 0 "$(run 'SINGLE_SOURCE_CHECKED=1 git commit -m "x"')"
  check "(d) 따옴표 안 git commit → 통과" 0 "$(run "echo 'git commit -m x'")"
  check "(d') 따옴표 안 표시로는 못 지나감" 2 "$(run 'git commit -m "SINGLE_SOURCE_CHECKED=1"')"
  out=$(printf '{"toolCall":{"args":{"CommandLine":"git commit -m x"}}}' | CLAUDE_PROJECT_DIR="$tmp" bash "$self" --agy)
  check "(e) --agy 막힘 → decision deny + reason" "deny:true" "$(printf '%s' "$out" | jq -r '"\(.decision):\(.reason | contains("SKILL.md"))"')"
  git -C "$tmp" reset -q; echo b > "$tmp/docs/x.md"; git -C "$tmp" add docs
  check "(c) skill 변경 없음 → 통과" 0 "$(run 'git commit -m x')"
  out=$(printf '{"toolCall":{"args":{"CommandLine":"git commit -m x"}}}' | CLAUDE_PROJECT_DIR="$tmp" bash "$self" --agy)
  check "(e') --agy 통과 → {}" "{}" "$out"
  git -C "$tmp" reset -q
  check "(f) 같은 명령의 git add로 올릴 skill도 잡음" 2 "$(run 'git add -A && git commit -m x')"
  check "(g) git add docs만이면 안 스테이지된 skill은 안 봄" 0 "$(run 'git add docs && git commit -m x')"
  echo k > "$tmp/plugins/p/skills/s/예시.md"; git -C "$tmp" add plugins
  check "(h) 한글 파일명 skill도 잡음" 2 "$(run 'git commit -m x')"
  check "(i) 여러 줄 메시지 안 표시로는 못 지나감" 2 "$(run "git commit -m \"\$(cat <<'M'
x
SINGLE_SOURCE_CHECKED=1 git checked
M
)\"")"
  check "(j) 표시가 git 앞이 아니면 못 지나감" 2 "$(run 'echo SINGLE_SOURCE_CHECKED=1 ; git commit -m x')"
  git -C "$tmp" -c user.name=t -c user.email=t@t commit -qm s; git -C "$tmp" mv plugins/p/skills/s/SKILL.md docs/moved.md
  check "(k) skill 밖으로 옮긴 파일도 잡음" 2 "$(run 'git commit -m x')"
  # worktree: CLAUDE_PROJECT_DIR은 원본($tmp), cwd는 명령이 실행될 곳
  run_at() { jq -n --arg d "$1" '{cwd: $d, tool_input: {command: "git commit -m x"}}' | CLAUDE_PROJECT_DIR="$tmp" bash "$self" 2>/dev/null; echo $?; }
  git -C "$tmp" worktree add -q "$tmp/w" -b w
  check "(l) 원본만 skill 변경, worktree에서 커밋 → 통과" 0 "$(run_at "$tmp/w")"
  check "(m) 원본에서 커밋 → 막힘" 2 "$(run_at "$tmp")"
  git -C "$tmp" reset -q --hard; echo w > "$tmp/w/plugins/p/skills/s/SKILL.md"; git -C "$tmp/w" add plugins
  check "(n) worktree만 skill 변경, 그 하위 폴더에서 커밋 → 막힘" 2 "$(run_at "$tmp/w/plugins")"
  check "(o) 원본에서 커밋 → 통과" 0 "$(run_at "$tmp")"
  echo o > "$tmp/plugins/p/skills/s/SKILL.md"; git -C "$tmp" add plugins; git init -q "$tmp/other"
  check "(p) cwd가 다른 저장소 → 원본을 봐서 막힘" 2 "$(run_at "$tmp/other")"
  exit $fail
fi

agy=0; [ "$1" = --agy ] && agy=1
pass() { [ $agy = 1 ] && echo '{}'; exit 0; }

# Codex는 command를 argv 배열로 줄 수 있어 공백으로 잇는다.
input=$(cat)
cmd=$(printf '%s' "$input" | jq -r '(.tool_input.command // .toolCall.args.CommandLine // "") | if type == "array" then join(" ") else . end')
# 따옴표 안의 글(커밋 메시지 등)은 빼고 본다. git 뒤의 전역 옵션(-C x, -c k=v, --no-pager)도 잡는다.
# 줄을 먼저 이어 heredoc 커밋 메시지처럼 여러 줄에 걸친 따옴표도 뺀다.
bare=$(printf '%s' "$cmd" | tr '\n' ' ' | sed -E "s/\"[^\"]*\"//g; s/'[^']*'//g")
printf '%s' "$bare" | grep -Eq '(^|[;&|(){}[:space:]])git([[:space:]]+-[cC][[:space:]]+[^[:space:]]+|[[:space:]]+--[^[:space:]]+)*[[:space:]]+commit([;&|(){}[:space:]]|$)' || pass
printf '%s' "$bare" | grep -Eq '(^|[;&|(){}[:space:]])SINGLE_SOURCE_CHECKED=1[[:space:]]+(env[[:space:]]+)?git[[:space:]]' && pass
# 명령이 실행될 checkout을 본다. 세션 도중 worktree로 들어가면 CLAUDE_PROJECT_DIR은 원본에 남고 stdin의 cwd만 따라간다.
# cwd가 없거나 다른 저장소면(그 저장소의 검사를 실행하지 않도록) CLAUDE_PROJECT_DIR을 쓴다.
common() { git -C "$1" rev-parse --path-format=absolute --git-common-dir 2>/dev/null; }
root="${CLAUDE_PROJECT_DIR:-.}"
cwd=$(printf '%s' "$input" | jq -r '.cwd // ""')
[ -n "$cwd" ] && [ "$(common "$cwd")" = "$(common "$root")" ] && root="$cwd"
cd "$root" && cd "$(git rev-parse --show-toplevel)" || pass

g() { git -c core.quotePath=false "$@" 2>/dev/null; }
changed=$(g diff --cached --name-only --no-renames)
# 같은 명령 안의 git add -A·.·-u·plugins/…나 commit -a로 올라갈 파일도 본다(PreToolUse 시점엔 아직 스테이지 전이다).
if printf '%s' "$bare" | grep -Eq 'git([[:space:]]+-[cC][[:space:]]+[^[:space:]]+|[[:space:]]+-[^[:space:]]+)*[[:space:]]+add[^;&|]*[[:space:]](-A|--all|-u|--update|\.|plugins[^[:space:]]*)([[:space:]]|$)|commit[^;&|]*[[:space:]](-[a-zA-Z]*a[a-zA-Z]*|--all)([[:space:]]|$)'; then
  changed="$changed
$(g diff --name-only --no-renames HEAD)
$(g ls-files --others --exclude-standard)"
fi
skills=$(printf '%s\n' "$changed" | grep -E '^plugins/[^/]+/skills/' | sort -u)
[ -z "$skills" ] && pass

msg="커밋 전에 '역할마다 원천은 저장소 안 한 곳' 원칙을 검사한다(AGENTS.md 플러그인 변경 규칙).
바뀐 skill 파일:
$(printf '%s\n' "$skills" | sed 's/^/  /')
1. 위 파일마다 맡은 역할을 적는다: 디자인 값(색·글꼴·크기·위치), 그리기(렌더) 코드, 움직임(보간) 코드, 타이밍 계산, 규칙 문장.
2. 같은 역할이 다른 skill·plugin에 있는지 grep과 읽기로 찾는다(예: grep -rn '<값·함수명·규칙 핵심어>' plugins/ AGENTS.md).
3. 있으면 복사본을 지우고 원천 하나를 출력 폴더 계약 등으로 쓰게 합치거나, 둘로 두는 이유를 커밋 메시지에 한 줄 적는다.
4. 검사를 마쳤으면 같은 명령 앞에 SINGLE_SOURCE_CHECKED=1 을 붙여 다시 실행한다."
if [ $agy = 1 ]; then
  jq -n --arg r "$msg" '{decision: "deny", reason: $r}'
  exit 0
fi
echo "$msg" >&2
exit 2
