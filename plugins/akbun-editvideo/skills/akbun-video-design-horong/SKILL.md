---
name: akbun-video-design-horong
description: "akbun 설명 영상의 디자인 시스템 호롱(Horong). 어둡지만 눈부시지 않은 바탕, 종이색 대상, 금색·청록·산호 세 가지 뜻 색, 손으로 그은 선과 글자, 등장 움직임을 토큰(JSON)과 규칙(JSONL)으로 정한다. 설명 영상이나 쇼츠의 화면을 새로 그리거나, 호롱 디자인·호롱 팔레트로 만들어 달라고 하거나, 만든 화면이 이 디자인에 맞는지 검사하거나, 호롱 장면을 Resolve 타임라인에 놓고 사용자의 녹음에 맞출 때 쓴다. 사용자가 직접 호출할 때만 실행한다."
disable-model-invocation: true
---

# akbun-video-design-horong

호롱은 호롱불 하나로 밝힌 방에서 따온 이름이다. 값과 규칙은 아래 파일에만 있고, 이 문서에는 옮겨 적지 않는다.

| 파일 | 정하는 것 |
|---|---|
| [references/tokens.json](references/tokens.json) | 색과 쓰임, 대비 기준, 글꼴과 크기, 선, 움직임, 3D 빛 |
| [references/rules.jsonl](references/rules.jsonl) | 한 줄에 규칙 하나: `id`, `level`, `rule`, `why`, `check` |
| [scripts/parts.js](scripts/parts.js) | 그리기 부품: 선, 사각형, 글자, 화살표, 카드, 입체 상자, 등장 |
| [references/example.js](references/example.js) | 부품으로 그린 예시 장면 |

세로 영상에서 글자를 둘 자리는 `akbun-youtube`의 `akbun-youtube-shorts-guideline`이 정한다. Resolve 타임라인에 놓고 녹음에 맞추는 순서는 [references/timeline.md](references/timeline.md)에 있다. 발표 덱은 `akbun-presentation`의 디자인을 쓴다.

## 만들 때

1. tokens.json과 rules.jsonl을 읽는다. 장면마다 말할 요점 하나와 GOLD, TEAL, CORAL이 가리킬 대상을 먼저 적는다.
2. 장면을 `film(t)` 하나로 쓴다. `t`는 초이고, 색은 `C.PAPER`처럼 이름으로만 쓴다.
3. HTML로 만들어 연다. 주소 끝에 `?t=2.5`를 붙이면 그 순간에 멈춘다. 영상으로 뽑을 때는 `?t=0`으로 열어 자동 재생을 끄고, 프레임마다 `show(프레임 / fps)`를 기다린 뒤 화면을 찍는다. 창 크기는 가로 1920x1080, 세로 1080x1920으로 맞춘다. 토큰에 없는 색이나 작은 글자가 있으면 그림 대신 오류 문장이 나온다.

장면을 HTML로 만드는 명령이다. 세로는 끝에 `--tall`을 붙인다.

```bash
uv run --no-project --python 3.12 scripts/horong.py build scene.js out.html
```

다른 도구(Resolve Fusion, Blender, SVG)로 그릴 때는 부품 대신 tokens.json의 값을 읽어 쓴다. 필요한 글꼴은 Gaegu와 Pretendard(둘 다 SIL OFL)다. 없으면 다른 글꼴로 바뀌어 보이므로 먼저 설치됐는지 확인한다.

## 검사할 때

장면마다 등장이 끝난 순간을 멈춰 보고 rules.jsonl의 `check`를 하나씩 판정한다. `must`를 어기면 고치고, `should`를 어기면 이유를 남긴다. 강조와 짝 장면은 앞뒤 장면을 함께 본다. 결과는 `id`, `pass`·`fail`·`unverified`, 시각으로 보고하고, 판정할 자료가 없으면 `unverified`로 둔다.

## 값을 바꿀 때

tokens.json이나 rules.jsonl만 고치고 아래 검사를 돌린다. 대비가 모자라거나, 너무 밝아 눈이 부시거나, 색약에서 뜻 색이 섞이면 실패한다.

```bash
uv run --no-project --python 3.12 scripts/horong.py check
```
