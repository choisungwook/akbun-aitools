# AGENTS.md

## 목적

Agent는 이 저장소의 plugin skill을 만들고 유지보수한다. 실행 지침의 원본은 항상 각 skill의 `SKILL.md`다. 세션에서 배운 것은 별도 문서가 아니라 실행 경로에 있는 문서, 즉 관련 `SKILL.md`와 이 파일에 남긴다. 실행 경로에 없는 문서는 읽히지 않고, 읽히지 않는 문서는 갱신되지 않는다.

## 읽는 순서

1. 이 파일 전체.
2. 작업 대상 skill의 `SKILL.md`와 그것이 참조하는 `references/`, `scripts/`.
3. `knowledges/decisions/index.md`의 결정 목록. 작업 대상 plugin·skill에 해당하는 결정이 있으면 그 파일까지 읽는다. 결정을 뒤집는 변경은 새 결정 기록 없이 하지 않는다.
4. plugin을 추가·배포하거나 manifest를 만질 때 `docs/guide_deploy_plugins.md`.
5. 저장소 전체 맥락(plugin 역할, 규칙, 결정, 검사)이 필요하면 `knowledges/index.md`(OKF v0.3 bundle). plugin·규칙·결정·검사를 바꾸면 push와 PR 생성 전에 세 가지를 같은 브랜치에 커밋한다. 해당 concept의 본문과 `generated`, `knowledges/log.md` 한 줄, 그리고 결정 기록 규칙의 세 조건을 만족하는 결정이 있으면 `knowledges/decisions/NNNN-slug.md`에. 세 조건을 만족하지 않으면 log 줄에 `결정 없음: <이유>`를 쓴다. 사람이 확인했으면 `verified`에 `human:<id>`를 남긴다. `git push`·`gh pr create` 직전에 `.claude/hooks/check-knowledges-before-push.sh`가 `plugins/`·`knowledges/decisions/`·`scripts/`·`AGENTS.md`가 바뀌었는데 log나 의사결정이 빠졌으면 막고, 기록이 있으면 `scripts/check.sh`(빠른 검사)를 돌려 실패하면 막는다. Claude Code는 `.claude/settings.json`, Codex는 `.codex/hooks.json`, Antigravity는 `.agents/hooks.json`(`--agy`)이 이 스크립트를 부르고, Codex·Antigravity는 처음 한 번 hook·폴더 신뢰를 승인해야 동작한다. hook이 없는 도구에서는 같은 조건을 직접 확인한다.

`README.md`의 `## plugin 목록`은 사람용 색인이다. 규칙의 원본이 아니다.

## 세션 시작과 끝

- 세션 시작 시 `knowledges/decisions/index.md`를 읽어 이번 작업이 기존 결정과 충돌하는지 확인한다. 이전 작업을 이어갈 때는 `akbun-recall`(akbun-agent-ops)로 맥락을 복원한다. 설치돼 있지 않으면 git 로그와 열린 PR로 직접 복원한다.
- 세션을 끝내기 전에 남길 학습이 있으면 `akbun-reflect`(akbun-agent-ops)를 부른다. 학습의 자리는 셋이다. skill을 쓰다 드러난 빈틈은 그 `SKILL.md`, 매 세션 지켜야 할 규칙은 이 파일, 되돌리기 어려운 결정은 `knowledges/decisions/`. 새 디렉터리나 새 문서를 만들어 남기지 않는다.
- 같은 지시를 두 번째로 쓰고 있다면 그 지시는 텍스트가 아니라 스크립트·검사로 갈 신호다. 규칙을 추가하기 전에 아래 순서로 앞 단계에서 막을 수 있는지 본다. 앞 단계일수록 일찍, 싸게 잡는다. (1) 타입: 틀린 값을 만들 수 없게 한다(`scripts/repo_model.py`의 `SemVer`·`RiskTier`). (2) 정적 분석: 린트·import 경계·ast-grep 규칙(`scripts/lint-rules/`). (3) 테스트: 통합·속성·차등·계약·골든(selftest). (4) 증명: 모든 입력에서 성립해야 하는 산술·접두사 규칙은 `scripts/prove_rules.py`. (5) 실행 중 확인: 불변 조건과 시뮬레이션. (6) 위 어느 것으로도 판정할 수 없고 판단이 필요할 때만 관련 `SKILL.md`나 이 파일에 한 줄로 둔다. 새 검사는 `scripts/check.py`의 단계로 넣어 로컬·클라우드 세션·CI가 같은 명령으로 돌게 한다.
- 저장소 여러 곳의 코드를 같은 모양으로 바꿀 때는 `sed`·찾아 바꾸기 대신 구문 트리로 바꾼다. 예: `uv run --locked ast-grep run -l python -p 'old_name($$$A)' -r 'new_name($$$A)' -U scripts plugins`. 바꾼 뒤 `scripts/check.sh`를 돌린다.

## 플러그인 변경 규칙

`plugins/<plugin-name>/` 아래에서 skill이나 agent를 추가, 수정, 삭제하면 사용자가 따로 말하지 않아도 해당
plugin의 버전을 올린다. 사용자에게 버전 업데이트 여부를 묻지 않는다.

- 버전을 올리는 파일: `plugins/<plugin-name>/.claude-plugin/plugin.json`, `plugins/<plugin-name>/.codex-plugin/plugin.json`, `plugins/<plugin-name>/.antigravity-plugin/plugin.json`
- 세 파일의 `version`은 항상 동일하게 맞춘다. 손으로 고치지 않고 `uv run --locked scripts/bump_version.py`로 올린다(base와 비교해 바뀐 plugin만 한 번 올리고, 다시 실행해도 더 오르지 않는다. minor는 `--minor`).
- 기본은 patch 증가(예: `1.0.14` -> `1.0.15`). 새 skill/agent 추가도 patch로 본다. 동작이 크게 바뀌거나
  호환이 깨지면 minor 증가.
- 버전은 **배포된 마지막 버전에서 +1** 한 값이다. 한 PR/작업 안에서 같은 plugin을 여러 번 고쳐도 매번
  올리지 않는다. 기준점은 `origin/main`의 현재 `version`이며, 그 값에서 한 번만 올린다(예: main이 `1.0.20`
  이면 이번 작업은 몇 번을 수정하든 `1.0.21`). 이미 이번 작업에서 올려둔 상태로 추가 수정이 생기면 번호를
  더 올리지 말고 그대로 둔다.
- skill을 새로 추가하면, 해당 plugin manifest의 `interface.defaultPrompt`에 그 skill을 부르는 예시 한 줄을 추가한다.
- 스타일을 고정하는 skill(그림체·편집 스타일 등)은 이름 끝에 그 스타일을 대표하는 쉬운 영어 한 단어나 기억하기 쉬운 짧은 고유명사를 붙인다(예: `akbun-draw-code-window-lilac`, `akbun-draw-code-nari`). 같은 종류의 다른 스타일은 끝 단어만 바꿔 나란히 추가한다.
- 정적 그림(16:9 SVG) 그림체는 `plugins/akbun-draw/skills/akbun-draw-chalkboard/` 하나뿐이고, 그림체는 `styles/chalkboard.json` 디자인 토큰(`id`·`concept`·`canvas`·`colors`·`colorRoles`·`typography`·`geometry`·`effects`·`rules`·`checks`)이 정한다. 토큰은 색(hex)·선 굵기(px)·글꼴(SIL OFL)·효과(defs 문자열)·여백 비율만 고정하고, 요소 수·배치·화살표 방향 같은 구도 문장은 `rules`에 넣지 않는다. 토큰을 고치면 `references/chalkboard.svg`가 `check_style_svg.py --style chalkboard`를 통과하는지와 `--selftest`를 같은 변경에서 확인한다. 새 정적 SVG 그림체는 라우터를 되살리지 않고 이 skill을 복사해 끝에 스타일 단어를 붙인 새 skill로 만든다. 근거는 `knowledges/decisions/0008-explainer-svg-reduced-to-chalkboard.md`.
- `README.md`에는 plugin·skill 개수처럼 skill을 추가·삭제할 때마다 고쳐야 하는 숫자를 쓰지 않는다.
- `README.md`는 처음 읽는 사람이 1분 안에 훑는 존댓말(-습니다) 문서다. 설치·재설치 명령은 링크로 넘기지 않고 본문에 쓴다. `## 재설치`의 도구별 명령은 `<details><summary><도구> 깨끗하게 재설치</summary>` 접는 패널 안에 둔다. AGENTS.md·배포 가이드와 겹치는 절은 두지 않는다. skill을 추가했는데 그 plugin에 `### <plugin> 예시` 갤러리가 있으면 `imgs/<skill 이름>.jpg` 또는 `.png`를 그 skill의 `SKILL.md` 링크로 넣는다. 배경 없는 캐릭터 skill은 투명 배경 png를 권장한다. 예시 갤러리는 한 줄 3칸 HTML 표다. 칸 하나에 skill 하나만 두고, 맨 위에 `<a href="SKILL.md"><b>skill 이름</b></a>`, 그 아래에 그 skill의 그림(`./imgs/<skill 이름>`으로 시작)을 같은 `SKILL.md` 링크로 감싸 넣는다. 그림이 여러 장이면 같은 칸에 모으고, 꼭 필요한 짧은 안내만 이름 아래 `<sub>`로 붙인다. 칸은 skill 이름순이므로 새 skill은 이름 자리에 끼우고 뒤 칸을 민다. 예시 헤더는 `## plugin 목록`의 `### <plugin>` 헤더와 이름이 겹치지 않게 한다. 첫 문단 아래 목차는 `##` 헤더만 담고, `##` 헤더를 더하거나 바꾸면 목차도 고친다.
- 기존 skill의 동작을 바꿀 때는 새 절·불릿을 덧붙이지 않고 그 규칙이 원래 있던 문장을 고친다. 바뀐 규칙과 같은 말을 하거나 어긋나는 문장은 같은 변경에서 지운다. 덧붙이기만 하면 skill이 계속 길어지고 규칙끼리 충돌해 망가진다.
- skill을 만들거나 고칠 때 디자인 값·그리기(렌더) 코드·움직임(보간) 코드·타이밍 계산·규칙 문장 같은 역할마다 원천은 저장소 안 한 곳이다. 다른 skill·plugin에 같은 역할이 있으면 복사하지 않고 그 원천을 출력 폴더 계약 등으로 쓰거나 한 곳으로 합친다. 예: 다크 발표 디자인은 `plugins/akbun-presentation/skills/akbun-presentation/references/tokens.json`·`scripts/render.html`이 원천이다(근거 `knowledges/decisions/0010-presentation-is-design-source.md`). `git commit` 직전에 `.claude/hooks/check-single-source-before-commit.sh`가 `plugins/*/skills/`가 바뀌었으면 이 검사를 시키고, 마친 뒤 `SINGLE_SOURCE_CHECKED=1`을 붙인 명령만 통과시킨다. 세 도구 등록은 읽는 순서 5의 knowledges hook과 같다.
- skill을 새로 만들면 `SKILL.md` frontmatter에 `disable-model-invocation: true`를 기본으로 넣는다. 모델이
  알아서 부르지 않고 사용자가 직접 호출할 때만 실행되게 한다. 다른 skill이 참조하는 기준 skill이거나
  사용자가 자동 호출을 요청한 경우에만 뺀다.
- plugin을 추가/삭제하거나 plugin 아래 skill을 추가/삭제하면 `README.md`의 `## plugin 목록` 섹션도 함께 갱신한다.
  plugin이 추가되면 해당 plugin의 `### <plugin-name>` 하위 섹션과 skill 표를 만들고, 삭제되면 그 섹션을 지운다.
  skill이 추가/삭제되면 해당 plugin 표에서 행을 추가/삭제한다. 표 머리줄은 `| skill | 이럴 때 쓰세요 |`이고, 행은 그 skill을 쓰면 좋은 상황을 "~할 때"로 끝나는 한 줄로 쓴다(하는 일이 아니라 상황). `akbun-draw` skill이면 `docs/manual_draw.md`의 상황 표도 같은 변경에서 갱신한다. 머리줄, 행 끝 "때", `docs/manual_draw.md` 목록은 `scripts/validate_plugins.py`가 검사한다. `docs/` 같이 `SKILL.md`가 없는 디렉터리는 목록에 넣지 않는다.
- `akbun-editvideo` skill을 추가·수정·삭제하거나 스킬의 사용 흐름을 바꾸면 `docs/manual_editvideo.md`와 `docs/terms_editvideo.md`를 같은 변경에서 함께 갱신한다. 매뉴얼은 상황별 안내·해결하는 문제·동작 요약·스킬 링크를, 용어사전은 관련 용어와 정의를 실제 `SKILL.md`와 일치시킨다.
- `akbun-editvideo` 변경은 `uv run --python 3.12 scripts/validate_editvideo.py`로 frontmatter·문서 목록·링크·defaultPrompt를 검사한다(manifest version은 `validate_plugins.py`가 본다). 공용 `quick_validate.py`가 `disable-model-invocation`을 거부하더라도 필수 키를 삭제하지 않는다.
- 이 저장소에서만 쓰는 skill(`repo-` 접두사)은 plugin이 아니라 `.agents/skills/<이름>/SKILL.md`에 둔다. `.claude/skills`와 `.codex/skills`는 이 디렉터리를 가리키는 symlink이고 Antigravity는 `.agents/skills`를 직접 읽는다. `.claude/commands/`는 쓰지 않는다. 본문은 세 도구가 함께 읽으므로 `$ARGUMENTS` 같은 한 도구 전용 문법을 쓰지 않고, 직접 호출 전용이면 frontmatter `disable-model-invocation: true`와 Codex용 `agents/openai.yaml`(`allow_implicit_invocation: false`)을 함께 둔다.
- marketplace의 description/category가 바뀐 경우에만 `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`도 함께 수정한다.
- 배포 절차 상세는 `docs/guide_deploy_plugins.md`를 따른다.

## 이미지 작업 규칙

사용자가 참고 이미지·영상을 주며 그리기(프롬프트·SVG·일러스트·모션그래픽 등)를 요청하면, 목표는 **원본을 따라 그리는 것이
아니라 스타일을 찾아내는 것**이다.

- 참고 이미지에서 재사용 가능한 스타일 요소를 추출한다: 레이아웃과 상하좌우 간격, 색 팔레트, 선·형태의
  그림 언어, 타이포그래피, 여백.
- 추출한 스타일은 어떤 주제가 와도 적용할 수 있는 일반 규칙(비율, 좌표, 색 값 등)으로 기록한다.
- 원본의 피사체·장면·문구를 복제하지 않는다. 예시가 필요하면 원본과 다른 주제로 만든다.
- 피사체만 바꿔도 모방은 남는다. 규칙의 예시·표·템플릿에 원본의 캐릭터 특징 조합, 장면 요소의 순서,
  손글씨 글자 형태, 화면 문구 형식을 쓰지 않는다. 다 쓴 뒤 원본에서 눈에 띈 조합을 나열해 산출물과 대조한다.
- 산출물(skill, 문서 등)에 참고 이미지 자체나 그 출처 맥락을 넣지 않는다. 출처 흔적을 지울 때도 닮음 검수
  항목(알려진 캐릭터·장면과 닮지 않았는가)은 원본을 언급하지 않는 일반 문장으로 남긴다.
- 참고 영상 한 편에서만 보인 특성(선 흔들림, 특정 모션)은 기본 규칙으로 올리지 않는다. 다른 참고 자료에서도
  반복될 때만 기본값으로 하고, 아니면 옵션으로 두거나 짧은 샘플을 먼저 사용자에게 보여 준다.
- 그리기 skill은 서로 다른 모델 2개 이상으로 시험한다. 결과가 한 모양으로 몰리면 skill의 예시·기본값이
  그 모양을 유도한다는 신호이므로 선택지 표로 바꾼다.
- 시험 agent에게는 이미지를 열지 말고 숫자로만 검수하고, 저장소를 고치지 말고, 출력 폴더 하나만 쓰고,
  규칙이 모호하거나 충돌해 추측한 곳을 목록으로 보고하라고 지시한다. 보고를 SKILL.md에 반영한 뒤 2라운드를 돌린다.
  부모 agent는 결과를 한 장으로 붙여 한 번만 본다.
- 그리기 skill의 수치 규칙은 값만 쓰지 않고 세는 법, 단위, 반올림 방향, 경계 포함 여부까지 쓴다.
- "~를 그려줘" 요청을 처리하는 skill이나 스타일 토큰을 새로 만들 때도 같은 원칙으로 설계한다. 특정 구도가 아니라
  그림체·색감(스타일)을 고정하고, 무엇을 그릴지(소재·구도)는 입력에 맞춰 자유롭게 정하도록 만든다.
  gold reference 예시는 참고 이미지와 다른 구도로 만들어 스타일이 소재와 무관하게 재사용됨을 보인다.
- Figma/Canva 편집이 필요하면 이미지 프롬프트와 함께, 기본 요소만 쓰고 텍스트를 편집 가능한 `text`로
  남긴 SVG를 만든다.
- SVG `<text>`의 폰트는 결과물이 편집용 SVG든 렌더한 이미지·영상이든 저작권 없는 폰트(예: SIL OFL)를 쓴다.
  컴퓨터에 설치돼 있다는 이유로 고르지 않는다. 폰트 파일이 필요하면 공식 배포처에서 받는다.

## 작업 기록 흐름

Discussion과 PR 둘로 나눠 쓴다. 기록용 Issue는 만들지 않는다.

| | Discussion | PR |
|---|---|---|
| 단계 | 결정 전 | 작업 후 |
| 답하는 질문 | 무엇이 문제인가, 대안은 무엇인가 | 왜 했나, 무엇이 달라졌나, 어떻게 증명했나 |
| 여는 조건 | 답을 모름, 대안 2개 이상, 의견이 필요함 | diff가 있음 |
| 끝나는 조건 | 결론이 나서 PR로 넘어감, 또는 안 하기로 함 | 머지 또는 닫힘 |
| 남는 것 | 비교 과정, 버린 논거 전체 | 증거 |

왜 하는지는 PR `구현` 근거의 `이유:` 한 줄, 버린 대안은 `버린 대안:` 한 줄로 둔다. 완료 조건은 작업 전에 정하고 PR `검증` 표의 대상 칸에 하나씩 적는다. 되돌리기 어려운 결정은 결정 기록 규칙대로 `knowledges/decisions/`에 둔다.

1. Discussion 열기. 문제와 후보 대안을 적는다. 카테고리는 아래 표에서 고른다. 무엇을 할지 바로 정해지면 이 단계를 건너뛴다.
2. 결론 내기. Q&A 카테고리면 답변 채택. 아니면 마지막 코멘트로 "결론:" 한 줄과 버린 대안을 남긴다.
3. PR. `.github/pull_request_template.md` 형식. Discussion에서 넘어왔으면 `구현` 근거에 Discussion 링크를 둔다.
4. 머지 후 정리. Discussion이 있었으면 PR 링크를 코멘트로 남기고 resolved로 닫는다. 안 하기로 했으면 outdated로 닫고 이유 한 줄.

Discussion 카테고리:

| 카테고리 | 형식 | 용도 |
|---|---|---|
| RFC | Open-ended | 설계 대안 비교. 되돌리기 어려운 결정 전에. 템플릿은 `.github/DISCUSSION_TEMPLATE/rfc.yml` |
| Q&A | Question/Answer | 모르는 것 질문. 답변 채택으로 닫힘 |
| Ideas | Open-ended | 아직 문제 정의도 안 된 아이디어, PR 밖에서 발견한 기존 문제 |
| Weekly | Announcement | github-period-pulse 결과 게시. 주간 보고 누적 |
| Learning | Open-ended | 공부한 내용 기록. 나중에 akbun-writing의 입력 |

## 검증

검증은 PR을 올린 뒤가 아니라 고치는 동안 한다. "확인했다"고 말하지 않고 돌린 명령과 출력을 보여 준다. 검증할 수단이 없으면 먼저 만든다. 스크립트는 `--selftest`나 `test_*.py`, 렌더 결과는 contact sheet, 화면은 스크린샷. 초록을 만들려고 테스트를 건너뛰거나 검사 기준을 낮추지 않는다.

검사 도구 버전은 `pyproject.toml`과 `uv.lock`이 고정한다. `scripts/check.sh`의 빠른 검사는 네트워크와 홈 디렉터리 쓰기 없이 돌게 유지한다(Claude Code 샌드박스와 클라우드 세션에서 같은 결과). 그래서 네트워크·Chrome이 필요한 selftest는 `scripts/check.py`의 `FULL_ONLY_SELFTESTS`에 적어 `--full`로 보낸다. 처음 한 번 도구를 받을 때만 `pypi.org`·`files.pythonhosted.org`가 필요하다. 설치할 때 다른 곳에서 내려받는 도구는 `pyproject.toml`에 넣지 않는다.

바꾼 것마다 돌리는 검사. 한 PR에 여러 줄이 해당하면 전부 돌린다.

| 바꾼 것 | 돌리는 것 | 보는 것 |
|---|---|---|
| 무엇이든(push 전) | `scripts/check.sh` | 린트·포맷·타입·죽은 코드·import 경계·ast-grep 규칙·셸, 아래 두 정합성 검사, `scripts/test_*.py`, 네트워크 없이 도는 skill selftest, Z3 증명. 단계 목록은 `scripts/check.sh --list` |
| `scripts/**`, `.claude/hooks/**`, `mods/**`, `pyproject.toml`, skill의 `scripts/` | `scripts/check.sh --full` | 위에 더해 뮤테이션 테스트 점수(기준은 `scripts/mutation_test.py`의 `MIN_SCORE`), 느리거나 Chrome·네트워크가 필요한 selftest, `claude plugin test`(mod, 결정론적 시뮬레이션 포함) |
| `plugins/**` 전부, `README.md`, `docs/manual_draw.md` | `uv run --python 3.12 scripts/validate_plugins.py --base origin/main` | manifest 세 파일의 version 일치와 base에서 +1, frontmatter `name`, `README.md` 목록·표 머리줄·행 끝 "때"·예시 갤러리(칸마다 skill 이름과 그 skill의 그림, 이름순), `docs/manual_draw.md` skill 목록·로컬 링크 |
| `plugins/akbun-editvideo/**`, `docs/**` | `uv run --python 3.12 scripts/validate_editvideo.py` | 매뉴얼·용어사전·defaultPrompt 정합성 |
| `scripts/**/*.py`, skill의 `scripts/` | 그 스크립트의 `--selftest` 또는 `test_*.py` | 바꾼 분기를 검사가 실제로 지나는지. `scripts/`는 `uv run --locked scripts/mutation_test.py <모듈>`에서 살아남은 변이가 늘지 않는지 |
| `SKILL.md`의 동작·수치·흐름 | 그 skill을 실제 입력 하나로 끝까지 실행 | 결과 파일 또는 출력 요약과 틀린 곳 |
| 그림·영상 스타일 skill | 이미지 작업 규칙의 모델 2개 이상 시험 | 결과가 한 모양으로 몰리지 않는지 |
| `.github/workflows/**`, `scripts/` 검사 | 같은 명령을 로컬에서 돌리고, 일부러 틀린 입력으로 실패하는지 확인 | 빨강이 났다가 초록이 되는지 |
| PR 본문 | `PR_BODY="$(cat body.md)" uv run --python 3.12 scripts/check_pr_body.py --files changed.txt` | 검증 표, 리스크 등급, 40줄 |

돌리지 않은 검사는 PR 검증 표의 결과 칸에 "검증하지 않음"과 이유를 남긴다.

PR을 만들기 전에 `scripts/check.sh --full`(CI `Check` workflow가 job 3개로 나눠 돌리는 단계 전체)을 로컬에서 돌리고, 마지막 줄의 `건너뜀`이 0인지 본다(0이 아니면 그 단계를 PR 검증 표에 "검증하지 않음"으로 적는다). 그리고 머지 전에는 `gh pr checks <번호>`가 전부 pass인지 본다. 이 PR과 무관하게 main에서 이미 빨간 기존 실패라도 "기존 문제"로 넘겨 머지하지 않고, 그 실패를 같은 PR이나 먼저 올리는 수정 PR에서 고쳐 초록으로 만든다.

### 새 컨텍스트 리뷰

PR을 올리기 전에 diff를 작성 맥락이 없는 새 subagent에게 준다. 체크리스트는 이 파일의 규칙과 diff가 건드린 skill의 `SKILL.md`. 작성 의도나 "이건 괜찮다"는 설명을 같이 주지 않는다. 지적마다 고치거나 안 고치는 이유를 적고, 결과를 PR 검증 표에 "지적 N건, 고침 M건, 나머지 이유" 한 줄로 남긴다. diff 밖이 깨질 수 있는 변경(공용 스크립트, 다른 skill이 참조하는 기준 skill)은 `akbun-analysis-gitdiff-blast-radius`로 안전한 이유를 실행으로 증명한다.

## 리스크 등급

등급은 바뀐 경로가 정한다. 작성자가 사람인지 agent인지, 변경이 몇 줄인지는 보지 않는다. 한 PR에 여러 등급이 섞이면 가장 높은 등급. `scripts/check_pr_body.py`가 같은 표로 계산해 PR 본문의 `등급:` 줄과 대조한다.

| 등급 | 경로 | 자동 검사 외에 필요한 것 |
|---|---|---|
| 낮음 | `README.md`, `docs/`, `imgs/`, 그 밖의 문서 | 없음. CI 초록이면 머지 |
| 중간 | `plugins/**`, `mods/**` (`SKILL.md`, `references/`, `scripts/`, manifest, mod의 hook 코드) | 사람 1명이 PR 검증 절의 증거(명령, 출력, 결과 파일)를 읽고 머지 |
| 높음 | `.github/**`, `AGENTS.md`, `CLAUDE.md`, `scripts/**`, `.claude/**`, `.claude-plugin/**`, `.agents/**`, `.codex/**`, `pyproject.toml`, `uv.lock`, `sgconfig.yml` | 사람 1명이 diff 전체와 검증 절을 읽는다. agent는 머지하지 않는다 |

- agent의 승인·리뷰 코멘트는 사람 승인이 아니다. agent에게 작업을 시킨 사람이 리뷰어이고, 코드를 직접 쓴 것과 같은 책임으로 검증 절의 증거를 읽는다.
- 사람이 읽은 뒤 커밋이 더 붙으면(agent의 추가 push, 충돌 해결) 그 커밋의 diff를 다시 읽는다.
- 사람이 답할 질문은 "자동 검사가 무엇을 못 보나"다. 답을 쓸 수 없으면 검증 절의 증거가 부족한 것이므로 머지하지 않고 검증을 더 만든다.

## 리뷰 대응

사람 리뷰어와 새 컨텍스트 리뷰의 지적에 답하지 않은 채 머지하지 않는다.

- 지적마다 둘 중 하나. 고치고 커밋을 링크하거나, 고치지 않는 이유를 한 줄 적고 resolve한다. "확인했습니다"는 답이 아니다.
- `기존`(이 PR이 만들지 않은 문제)은 이 PR에서 고치지 않아도 된다. 고칠 가치가 있으면 Discussion(Ideas)에 남긴다.
- 같은 부류의 지적이 여러 곳이면 지적된 곳만 고치지 않고 저장소에서 같은 부류를 전부 찾아 고친다.
- 리뷰·수정이 3라운드를 넘으면 지적을 또 고치지 않는다. 접근이 틀렸을 가능성이 크므로 사용자에게 보고하고 방향을 다시 잡는다.
- 재리뷰를 요청할 때는 마지막 리뷰 이후 커밋의 diff만 보게 한다.
- 리뷰가 놓친 문제가 머지 뒤 드러나면 "어느 단계가 잡았어야 했나"를 묻는다. 답이 검사면 `scripts/`에 조건 하나, 답이 리뷰나 작성 지침이면 그 `SKILL.md`나 이 파일에 한 줄. 두 곳 중 한 곳에만 둔다.

## Pull Request 작성 규칙

- push 전에 PR 브랜치의 커밋을 변경 종류(feat·refactor·docs 등)별로 rebase해 묶는다.
- 올리기 전에 `scripts/check_pr_body.py`로 본문을 검사한다. `Validate PR` CI가 같은 검사를 돌린다.
- PR 설명은 한국어로 쓴다. PR body는 리뷰어가 diff를 옆에 두고 1분 안에 읽는 브리핑이고, squash 커밋 본문이 된다. 40줄 이내.
- `.github/pull_request_template.md`의 H1 구조(`# 구현`, `# 검증`, `# 리스크`)를 따른다. 구조 그림(mermaid)은 넣지 않는다. PR body는 `.claude/rules/markdown.md`의 헤더 규칙 대상이 아니다.
- 개조식으로 쓰고 문장은 명사 또는 `-음`, `-함`으로 끝낸다.
- `구현`, `검증`은 항상 남긴다. `리스크`는 등급이 낮음이고 못 보는 것이 없을 때만 헤더째 삭제한다. `어려웠던 점` 헤더는 쓰지 않는다.
- `구현` 첫 줄은 사용자(또는 이 코드를 쓰는 동료)에게 무엇이 달라지는지 한 줄. 근거는 `이유:` 한 줄, 버린 대안이 있으면 `버린 대안:` 한 줄, Discussion에서 넘어왔으면 그 링크, 그 아래 바뀐 skill·파일마다 무엇인지 한 줄씩. 이름을 바꾸거나 옮겼으면 전후 이름 모두.
- `검증`은 `| 대상 | 방법 | 결과 |` 표 하나. 실제로 돌린 것마다 한 줄이고 대상은 이 작업의 완료 조건 하나 또는 돌린 명령·skill 이름, 방법은 입력과 명령, 결과는 출력에서 옮긴 사실. 수치는 전 → 후와 단위. 새 컨텍스트 리뷰도 한 줄. 돌리지 않은 것은 결과에 "검증하지 않음"과 이유. "통과"만 쓰지 않는다.
- `리스크` 첫 줄은 `등급: 낮음|중간|높음`(리스크 등급 표). 둘째 줄은 자동 검사가 못 보는 것과 사람이 그것을 어떻게 확인하는지. 누가 언제 영향을 받는지가 있으면 같이 쓴다.
- 되돌리기 어려운 결정은 `knowledges/decisions/`에 두고 PR에는 링크만 남긴다.
- 각 섹션은 요약 한 줄과 필요한 경우 근거 목록 하나까지만 사용한다. 40줄 제한에서 코드블록 안은 세지 않는다.
- 쓰지 않는 것: 커밋 SHA 나열, 파일별 체크리스트, 로그·메트릭 표 붙여넣기, "완벽"·"문제없음" 같은 판정어, Summary·Test plan 보일러플레이트. diff와 실제로 돌린 결과에서만 쓰고 기억이나 계획으로 쓰지 않는다.

## 세션 중 원칙

### 용어 충돌 확인

사용자 표현이 해당 skill `SKILL.md`의 용어와 충돌하면 즉시 지적한다. 질문하지 말고 충돌 내용을 명확히 적고, repo 기준의 권장 용어를 제시한다.

예:

```text
용어 정리에서는 cancellation을 주문 전체 취소로 정의한다. 현재 설명은 주문 항목 취소에 가깝다. 권장 용어는 order item cancellation이다.
```

### 모호한 용어 정리

사용자가 모호하거나 여러 의미로 쓰이는 단어를 사용하면 표준 용어를 제안한다. 확정 가능한 경우 해당 skill의 `SKILL.md`(용어 절이 없으면 새 절)에 바로 반영한다.

예:

```text
account는 의미가 모호하다. 결제 주체는 Customer, 로그인 주체는 User로 구분한다.
```

### 구체적 시나리오로 검증

도메인 관계, 경계, 예외 처리가 모호하면 구체적 시나리오로 검증한다. 결과는 질문이 아니라 권장 해석과 가정으로 정리한다.

예:

```text
시나리오: 주문은 생성됐지만 결제 승인에 실패했다. 이 경우 주문 실패가 아니라 결제 실패 상태의 주문으로 보는 것이 자연스럽다.
```

### 코드와 교차 확인

사용자가 동작 방식을 설명하면 코드, 설정, 문서가 같은지 확인한다. 충돌하면 바로 말하고 repo 기준의 권장 해석을 제시한다.

예:

```text
코드는 주문 전체 취소만 지원한다. 부분 취소 가능하다는 설명과 충돌한다. 현재 기준은 주문 전체 취소로 본다.
```

### 질문 최소화

질문보다 repo 근거, 코드 확인, 가정 명시를 우선한다.

질문하지 않는 경우:

- repo에서 확인 가능
- 코드 기준으로 판단 가능
- 안전한 가정을 명시하고 진행 가능
- 용어 정리만 필요한 경우
- MCP·스크립팅 API·렌더 결과·스크린샷으로 직접 관찰할 수 있는 앱 상태

앱을 다룰 때는 그 앱의 MCP·스크립팅 API를 먼저 쓰고, 화면 조작(computer use)은 API로 안 되는 UI 작업에만 쓴다. 사용자가 거절한 권한은 같은 목적으로 다시 요청하지 않는다.

질문하는 경우:

- 작업 진행이 불가능함
- 선택에 따라 결과가 크게 달라짐
- repo와 사용자 요구가 충돌하고 임의 선택이 위험함

## 결정 기록 규칙

되돌리기 어려운 결정은 `knowledges/decisions/NNNN-slug.md` 한 곳에만 둔다(원본이고 미러가 없다). 번호는 기존 최대값 +1이고, `knowledges/decisions/index.md`에 한 줄, `knowledges/log.md` 줄에 그 링크를 남긴다. 결정을 뒤집으면 옛 문서에 `status: deprecated`와 `superseded_by`를 단다.

결정 기록은 아래 3개가 모두 참일 때만 만든다.

1. 되돌리기 어렵다.
2. 맥락 없이는 이상해 보인다.
3. 실제 트레이드오프가 있었다.

하나라도 아니면 만들지 않는다. 형식:

```md
---
type: Architecture Decision Record
title: "NNNN {English title}"
description: "{English one-line summary}"
tags: [decision]
generated: { by: <actor>, at: <ISO 8601> }
---

# {결정 제목}

Scope: {plugin / skill, 저장소 전체면 repo}

## Decision

{결정을 간결하게}

## Reason

{이유와 실제 trade-off. 버린 대안·트레이드오프도 여기에}
```

## 완료 전 확인

- 모호한 용어를 그대로 넘기지 않았는가?
- 코드와 사용자 설명의 충돌을 확인했는가?
- 바뀐 동작이 `SKILL.md`에 있고, `references/`와 충돌하지 않는가?
- 바뀐 것에 해당하는 검사(검증 표)를 돌리고 출력을 PR 검증 절에 옮겼는가?
- 새 컨텍스트 리뷰를 돌리고 지적마다 고치거나 이유를 적었는가?
- 리스크 등급이 바뀐 경로와 맞고, 검사가 못 보는 것을 적었는가?
- plugin manifest 세 파일의 버전을 올렸고 `README.md` 표를 갱신했는가?
- 결정 기록은 세 조건을 모두 만족할 때만 만들었는가?
- PR을 머지했다면 연결된 Discussion을 닫았는가?
