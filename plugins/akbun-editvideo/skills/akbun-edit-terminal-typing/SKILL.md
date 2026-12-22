---
name: akbun-edit-terminal-typing
description: 설치·사용 명령을 숯색 배경 위 검은 터미널 창에 한 글자씩 타이핑하는 장면 mp4(1920x1080, 30fps)를 만든다. 금색 프롬프트와 커서, 회색 출력·주석, D2Coding(SIL OFL) 글꼴이다. 명령은 실제로 실행하지 않고 그림으로만 보여 주며, 내레이션은 만들지 않는다. "터미널에 명령 타이핑하는 장면 만들어줘", "README 사용법을 터미널 애니메이션으로", "terminal-typing로 만들어줘" 요청에 사용한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-edit-terminal-typing

영상에서 "이렇게 설치하고, 이렇게 쓴다"를 말하는 구간에 넣는 터미널 화면이다. 실제 화면 녹화 없이 명령과 출력을 JSON으로 적으면 타이핑 장면이 나온다.

## 언제 쓰나

- 도구·라이브러리의 설치와 기본 사용법을 보여 줄 때 쓴다.
- 실제 터미널·AI 도구 화면 녹화가 있으면 [akbun-draw-code-nari](../../../akbun-draw/skills/akbun-draw-code-nari/SKILL.md)를 쓴다.
- 코드 파일 내용을 문법 색으로 짚으며 설명하려면 [akbun-draw-code-window-lilac](../../../akbun-draw/skills/akbun-draw-code-window-lilac/SKILL.md)을 쓴다. 이 skill은 셸 명령과 그 출력만 다룬다.
- 내레이션·자막·배경음악은 만들지 않는다. 결과 mp4를 편집 타임라인에 올려 내레이션에 맞춘다.

## 스타일

값의 원천은 [references/style.json](references/style.json) 하나다. 여기 적힌 값을 SKILL.md나 spec에 다시 쓰지 않는다.

- 숯색 배경 위 둥근 검은 창 하나와 왼쪽 위 회색 점 3개, 창 위 가운데 회색 제목이다.
- 금색은 프롬프트(`$`)와 커서 하나에만 쓴다. 명령은 흰색, 출력·주석은 회색이다.
- 화면 아래 15%는 자막 자리라 창을 그 위에 둔다. 창에 다 안 들어가면 위 줄부터 밀려 올라간다.
- 긴 명령은 창 폭에서 접히고 이어지는 줄은 프롬프트 폭만큼 들여 쓴다. 한글은 2칸으로 센다.
- 타이핑 중에는 커서가 켜져 있고, 기다리는 동안(타이핑 전후, `pause`, 마지막 화면)에는 깜빡인다.

## 작업 순서

1. 보여 줄 명령과 출력을 모은다. 출처(README, 공식 문서)에 적힌 명령과 출력만 옮긴다. 출력이 출처에 없으면 출력 줄 없이 명령만 둔다. 명령을 직접 실행해 출력을 만들지 않는다.
2. spec.json을 쓴다(아래 형식).
3. 검사한다. 오류가 있으면 이유를 보고 spec을 고친다.

   ```bash
   uv run --no-project --python 3.12 --with pillow python scripts/terminal.py check spec.json
   ```

4. 마지막 화면 한 장을 만들어 사용자에게 보여 주고 줄 접힘·잘림을 확인받는다.

   ```bash
   uv run --no-project --python 3.12 --with pillow python scripts/terminal.py still spec.json out/still.png
   ```

5. mp4를 만든다. 마지막 줄에 길이(초)가 나온다. 내레이션 구간보다 짧으면 `hold`나 `pause`를, 길면 `cps`를 고친다.

   ```bash
   uv run --no-project --python 3.12 --with pillow python scripts/terminal.py render spec.json out/terminal.mp4
   ```

처음 실행할 때 D2Coding을 공식 배포처(naver/d2codingfont)에서 받아 `~/.cache/akbun-terminal-typing/fonts`에 둔다. 이미 받은 ttf가 있으면 `TERMINAL_FONT=<경로>`로 지정한다.

## spec 형식

`lines`의 각 줄은 key 하나만 갖는다. 위에서 아래로 차례대로 나온다.

```json
{
  "title": "owner/repo",
  "cps": 28,
  "hold": 2.5,
  "lines": [
    {"note": "# 설치"},
    {"cmd": "pip install foo"},
    {"out": "Successfully installed foo-1.0"},
    {"pause": 1.0},
    {"cmd": "foo init --name demo"}
  ]
}
```

| key | 뜻 | 기본값·범위 |
|---|---|---|
| `title` | 창 위 회색 제목. 없으면 비운다 | 없음 |
| `cps` | 초당 타이핑 글자 수 | style.json `timing.cps`, 5~80 |
| `hold` | 마지막 빈 프롬프트를 붙잡는 초 | style.json `timing.hold` |
| `cmd` | 프롬프트 뒤에 한 글자씩 타이핑하는 명령 한 줄. 여러 명령은 줄을 나눈다 | 빈 줄·줄바꿈 불가 |
| `out` | 출력. 회색으로 줄마다 바로 뜬다. `\n`으로 여러 줄 | |
| `note` | 주석. `out`과 같게 그리며 한국어를 써도 된다 | |
| `pause` | 그 자리에서 멈추는 초. 커서가 깜빡인다 | 0 초과 10 이하 |

## 지키는 것

- 명령을 실행해 본 것처럼 보이게 출력을 지어내지 않는다.
- 토큰·비밀번호·개인 경로(`/Users/<이름>/...`)는 spec에 넣지 않는다. 필요하면 `<TOKEN>`, `~/project`처럼 바꾼다.
- 글꼴을 바꾸면 SIL OFL 같은 저작권 없는 고정폭 글꼴만 쓴다. macOS 기본 고정폭 글꼴(Menlo, SF Mono)은 쓰지 않는다.
