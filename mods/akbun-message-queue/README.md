# akbun-message-queue

Claude가 일하는 동안 보낸 메시지를 입력창 위 대기열에 두는 Claude Code mod입니다. Claude Desktop처럼 대기 중인 메시지를 마우스로 즉시 보내거나, 고치거나, 취소할 수 있습니다.

## 화면

메시지가 대기 중이면 입력창 위에 아래처럼 표시됩니다. 버튼 사이를 3칸씩 띄워 마우스로 누르기 쉽게 했습니다.

```text
Queued messages (2)
first message                         [ Send now ]   [ Edit ]   [ Cancel ]
second message                        [ Send now ]   [ Edit ]   [ Cancel ]
```

| 버튼 | 하는 일 |
|---|---|
| `Send now` | 지금 도는 turn을 멈추고 그 메시지를 바로 보냅니다 |
| `Edit` | 메시지를 대기열에서 빼고 입력창에 다시 넣습니다. 입력창에 쓰던 글이 있으면 그 아래 줄에 붙습니다 |
| `Cancel` | 메시지를 대기열에서 지웁니다 |

## 동작

- Claude가 일하는 중에 입력창에서 Enter로 보낸 텍스트 메시지만 대기열에 넣습니다. 그때 `Queued. Use Send now, Edit or Cancel above the prompt.` 안내가 표시되고 입력창은 비워집니다.
- turn이 답변으로 끝나면 대기열의 첫 메시지를 사용자가 쓴 말 그대로 자동으로 보냅니다. 메시지가 여러 개면 turn마다 하나씩 보냅니다.
- Esc로 멈추거나 오류·거절로 끝난 turn 뒤에는 자동으로 보내지 않습니다. 버튼으로 보내거나, 다음 turn이 답변으로 끝나면 다시 하나씩 자동으로 보냅니다.
- 다른 hook이 전송을 막으면 메시지를 대기열 맨 앞에 되돌립니다.
- 슬래시 명령, 이미지를 첨부한 메시지, 다른 세션·알림·plugin이 보낸 메시지는 대기열에 넣지 않고 원래대로 보냅니다.
- Claude Code의 기본 동작은 turn 중에 보낸 메시지를 도구 호출 사이에 끼워 넣는 것입니다. 이 mod를 켜면 그 대신 turn이 끝난 뒤에 보냅니다.

## 마우스 클릭

- 터미널에서는 fullscreen 화면에서만 클릭이 전달됩니다. 일반 화면에서는 `ctrl+x tab`으로 band에 포커스를 옮기고 방향키와 Enter로 누릅니다.
- 데스크톱 앱·VS Code에서는 버튼을 바로 클릭할 수 있습니다.

## 설치

marketplace에서 설치하는 Claude Code 입력창 명령입니다.

```bash
/plugin marketplace add choisungwook/akbun-aitools
/plugin install akbun-message-queue@akbun-aitools
/reload-plugins
```

저장소를 받아 폴더를 직접 지정하는 명령입니다.

```bash
claude --plugin-dir ~/tools/akbun-aitools/mods/akbun-message-queue
```

업데이트·설치 해제는 [루트 README의 mod 절](../../README.md#mod)에서 이름만 `akbun-message-queue`로 바꿔 실행합니다.

## 개발

검증과 테스트를 실행하는 명령입니다.

```bash
claude plugin validate mods/akbun-message-queue
claude plugin test mods/akbun-message-queue
```
