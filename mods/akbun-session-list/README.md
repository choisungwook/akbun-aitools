# akbun-session-list

Claude Code CLI에서 이 프로젝트의 세션 목록을 pane으로 표시하고, 세션을 오른쪽 클릭해 관리하는 mod입니다. herdr나 tmux 안에서는 세션을 새 패널에서 열거나 현재 패널을 새 탭으로 분리합니다. skill이 아니라 Claude Code 화면을 바꾸는 hooks module이라 Claude Code에서만 동작합니다.

## 표시하는 값

`Sessions` pane(세션 시작 시 자동으로 열림):

- 현재 프로젝트 폴더의 세션을 최근에 쓴 순서로 30개까지 표시합니다. 15초마다 갱신합니다.
- 한 줄에 현재 세션 표시(`●`), 마지막 사용 시각(`방금`, `5분`, `3시간`, `2일`), 제목을 표시합니다.
- 제목은 이 mod에서 붙인 이름, `/rename` 이름, 자동 제목, 마지막 프롬프트, 세션 ID 앞 8자 순서로 처음 있는 값을 씁니다. 제목은 대화 기록 파일의 마지막 64 KiB에서만 읽습니다.

## 메뉴

터미널에서는 세션 줄을 오른쪽 클릭하면 메뉴가 열립니다. 왼쪽 클릭은 선택만 합니다. 마우스 없이 쓸 때는 pane에 포커스를 두고(`ctrl+x tab`) `j`·`k`로 고른 뒤 `m`을 누릅니다. 데스크톱 앱에서는 세션 줄을 누르면 메뉴가 열립니다. 메뉴는 목록 위에 표시됩니다.

| 메뉴 | 단축키 | 동작 |
|---|---|---|
| 이 창에서 열기 | `o` | 지금 창의 대화를 그 세션으로 바꿉니다(`/resume`과 같음) |
| 오른쪽 패널에서 열기 | `s` | 패널을 좌우로 나누고 새 패널에서 `claude --resume <세션 ID>`를 실행합니다 |
| 아래 패널에서 열기 | `v` | 패널을 위아래로 나누고 같은 명령을 실행합니다 |
| 이 패널을 새 탭으로 분리 | `t` | 현재 세션 메뉴에만 있습니다. 현재 패널을 떼어 새 탭(tmux는 새 window)으로 옮깁니다 |
| 이름 변경 | `e` | 목록에 표시할 이름을 입력해 저장합니다. 비워서 저장하면 원래 제목으로 돌아갑니다 |
| 실행 명령 복사 | `c` | `claude --resume <세션 ID>`를 클립보드에 복사합니다 |
| 삭제 | `x` | `삭제 확정`(`y`)을 누르면 그 세션의 대화 기록 파일을 지웁니다. 되돌릴 수 없습니다 |
| 닫기 | `q` | 메뉴를 닫습니다 |

pane 위쪽의 `새 세션 패널`(`n`)은 오른쪽에 패널을 나누고 새 `claude` 세션을 시작합니다.

## 패널 나누기 조건

| 실행 환경 | 판별 | 나누기 | 분리 |
|---|---|---|---|
| herdr | `HERDR_ENV=1`, `HERDR_PANE_ID` | `herdr pane split` 뒤 `herdr pane run` | `herdr pane move --new-tab` |
| tmux | `TMUX` | `tmux split-window` | `tmux break-pane` |
| 그 밖의 터미널 | - | 나누지 않고 실행 명령을 클립보드에 복사합니다 | 메뉴에 없습니다 |

## 제한

- 현재 세션은 이 창에서 열기, 패널에서 열기, 삭제 대상이 아닙니다.
- 최근 2분 안에 기록된 세션은 다른 패널에서 실행 중일 수 있어 이 창에서 열기와 삭제를 하지 않습니다. 2분 넘게 멈춰 있는 실행 중 세션은 가려내지 못하므로, 다른 패널에 열어 둔 세션은 삭제하지 않습니다.
- 터미널에서 메뉴 단축키와 이름 입력이 실제로 어떻게 동작하는지는 테스트 도구로만 확인했고, 실제 터미널 화면에서는 확인하지 않았습니다.
- 이름 변경은 이 mod의 저장소에만 남습니다. `/resume` 목록과 데스크톱 앱에는 반영되지 않습니다.
- 삭제는 `<세션 ID>.jsonl` 파일만 지웁니다. 같은 이름의 하위 폴더(subagent 기록 등)는 남습니다.
- herdr 명령은 herdr 0.9.5 CLI 문서 기준으로 작성했고, 실제 herdr에서 실행해 확인하지 않았습니다. tmux 명령은 tmux에서 실행해 확인했습니다.

## 설치

설치, 업데이트, 설치 해제 명령은 [akbun-session-meter README](../akbun-session-meter/README.md)와 같고, 이름만 `akbun-session-list`로 바꿉니다. marketplace로 설치하는 Claude Code 입력창 명령입니다.

```bash
/plugin marketplace add choisungwook/akbun-aitools
/plugin install akbun-session-list@akbun-aitools
/reload-plugins
```

폴더를 직접 지정해 실행하는 명령입니다.

```bash
claude --plugin-dir ~/tools/akbun-aitools/mods/akbun-session-list
```

## 사용

- 세션이 시작되면 `Sessions` pane이 자동으로 열립니다. 터미널 너비가 좁아 열리지 않으면 `/session-list`로 엽니다.
- `/session-list`: 목록을 새로 읽고 `Sessions` pane을 엽니다.
- `r` 또는 `새로고침`: 목록을 바로 갱신합니다.

## 개발

| 파일 | 내용 |
|---|---|
| `hooks/register.tsx` | hook 본체. 목록 갱신, 메뉴 동작, pane 그리기 |
| `hooks/rows.tsx` | 터미널 목록을 그리고 클릭·키를 받는 surface module |
| `hooks/sessions.ts` | 세션 파일 목록과 제목 읽기 |
| `hooks/mux.ts` | herdr·tmux 판별과 패널 나누기·분리 명령 |
| `types/index.d.ts` | `$.state`에 저장하는 값의 타입 |
| `tests/register.test.tsx` | 목록, 오른쪽 클릭 메뉴, 열기·나누기·이름 변경·삭제 테스트 |
| `tests/sessions.test.ts` | 제목 파싱과 표시 형식 테스트 |

검사와 테스트를 실행하는 명령입니다.

```bash
claude plugin validate mods/akbun-session-list
claude plugin test mods/akbun-session-list
```
