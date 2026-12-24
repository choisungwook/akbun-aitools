#!/bin/bash
# git push·gh pr create 직전에만 동작한다. plugin·규칙·결정·검사를 바꿨는데 knowledges/에 log와 의사결정이 없으면 막고,
# 기록이 있으면 scripts/check.sh(빠른 검사)를 돌려 실패하면 막는다.
# Claude Code·Codex: stdin .tool_input.command, 막으면 stderr + exit 2.
# Antigravity(--agy): stdin .toolCall.args.CommandLine, 막으면 stdout {"decision":"deny"}, 아니면 {}.
# KNOW_RANGE: 비교 범위(시험용). 기본은 origin/main...HEAD.

agy=0; [ "$1" = --agy ] && agy=1
pass() { [ $agy = 1 ] && echo '{}'; exit 0; }

# Codex는 command를 argv 배열로 줄 수 있어 공백으로 잇는다.
input=$(cat)
cmd=$(printf '%s' "$input" | jq -r '(.tool_input.command // .toolCall.args.CommandLine // "") | if type == "array" then join(" ") else . end')
# 따옴표 안의 글(커밋 메시지 등)은 빼고 본다. git·gh 뒤의 전역 옵션(-C x, -c k=v, -R o/r)과 gh pr new 별칭도 잡는다.
bare=$(printf '%s' "$cmd" | sed -E "s/\"[^\"]*\"//g; s/'[^']*'//g")
printf '%s' "$bare" | grep -Eq '(^|[;&|(){}[:space:]])(git([[:space:]]+-[cC][[:space:]]+[^[:space:]]+|[[:space:]]+--[^[:space:]]+)*[[:space:]]+push|gh([[:space:]]+-R[[:space:]]+[^[:space:]]+)*[[:space:]]+pr[[:space:]]+(create|new))([;&|(){}[:space:]]|$)' || pass
# 명령이 실행될 checkout을 본다. 세션 도중 worktree로 들어가면 CLAUDE_PROJECT_DIR은 원본에 남고 stdin의 cwd만 따라간다.
# cwd가 없거나 다른 저장소면(그 저장소의 검사를 실행하지 않도록) CLAUDE_PROJECT_DIR을 쓴다.
common() { git -C "$1" rev-parse --path-format=absolute --git-common-dir 2>/dev/null; }
root="${CLAUDE_PROJECT_DIR:-.}"
cwd=$(printf '%s' "$input" | jq -r '.cwd // ""')
[ -n "$cwd" ] && [ "$(common "$cwd")" = "$(common "$root")" ] && root="$cwd"
cd "$root" && cd "$(git rev-parse --show-toplevel)" || pass

range="${KNOW_RANGE:-origin/main...HEAD}"
changed=$(git diff --name-only "$range" 2>/dev/null) || pass
[ -z "$changed" ] && pass

msg=""
if echo "$changed" | grep -Eq '^(plugins/|knowledges/decisions/|scripts/|AGENTS\.md$)'; then
  missing=""
  echo "$changed" | grep -q '^knowledges/log\.md$' || missing="$missing
- knowledges/log.md: 오늘 날짜 아래 무엇이 바뀌었는지 한 줄"
  # 의사결정: knowledges/decisions/NNNN-*.md 결정 문서를 추가·수정하거나(index.md만 고친 것은 세지 않는다), 남길 결정이 없으면 log에 '결정 없음: <이유>' 줄을 더한다(규칙을 인용한 '<이유>' 자리표시는 세지 않는다).
  echo "$changed" | grep -Eq '^knowledges/decisions/[0-9]{4}-[^/]*\.md$' || git diff "$range" -- knowledges/log.md | grep -q '^+.*결정 없음: [^<]' || missing="$missing
- knowledges/decisions/NNNN-slug.md: AGENTS.md 결정 기록 규칙의 세 조건(되돌리기 어려움, 맥락 없이 이상해 보임, 실제 트레이드오프)을 만족하는 결정. 아니면 log.md 줄에 '결정 없음: <이유>'"
  [ -n "$missing" ] && msg="knowledges/에 기록이 빠졌다. push·PR 전에 같은 브랜치에 커밋한다.$missing
- 바뀐 plugin·규칙·검사의 concept(knowledges/plugins|policies|checks/)도 본문과 generated를 고친다
바뀐 경로:
$(echo "$changed" | grep -E '^(plugins/|knowledges/decisions/|scripts/|AGENTS\.md$)' | cut -d/ -f1-2 | sort -u | sed 's/^/  /')"
fi

# 기록이 갖춰졌으면 빠른 검사를 돌린다. CI와 같은 명령이고, 실패하면 push를 막는다.
# uv가 없으면(종료 코드 127) 막지 않는다. 그 경우 검사는 CI가 한다. CHECK_BEFORE_PUSH=0은 이 hook의 시험용이다.
if [ -z "$msg" ] && [ "${CHECK_BEFORE_PUSH:-1}" = 1 ] && [ -x scripts/check.sh ]; then
  out=$(scripts/check.sh 2>&1); code=$?
  if [ $code != 0 ] && [ $code != 127 ]; then
    msg="scripts/check.sh가 실패했다. 고친 뒤 다시 push한다.
$(printf '%s\n' "$out" | tail -n 40)"
  fi
fi
[ -z "$msg" ] && pass

if [ $agy = 1 ]; then
  jq -n --arg r "$msg" '{decision: "deny", reason: $r}'
  exit 0
fi
echo "$msg" >&2
exit 2
