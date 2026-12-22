---
name: akbun-edit-docflip
description: 공식문서 여러 개를 근거로 설명하는 대본 구간을, 책상 위에 겹친 문서 인쇄물을 모서리부터 한 장씩 넘기며 빨간 손그림 표시와 이유 한마디로 해당 문장을 가리키는 다큐멘터리식 장면 mp4(1920x1080, 30fps, 초당 8장 끊김)로 만든다. 문서 URL을 캡처하고, 장면마다 의도 한 문장과 표시 위치를 정해 검사와 4장 스케치로 확인받은 뒤 렌더한다. "공식문서 넘기는 장면 만들어줘", "문서 여러 개 근거 보여주는 모션", "docflip으로 만들어줘" 요청에 사용한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-edit-docflip

시청자가 "정말 공식문서에 그렇게 써 있나?"를 의심하지 않게, 문서 원본을 화면에 놓고 그 문장을 직접 가리킨다. 문서는 책상 위 인쇄물처럼 겹쳐 있고, 대본이 다음 문서로 넘어가는 말에 맞춰 모서리부터 젖혀진다. 초당 8장으로 끊어 손으로 움직인 느낌을 낸다.

## 무엇을 정할 때 어느 파일

| 정할 것 | 파일 |
|---|---|
| 왜 이렇게 만드는지, 원칙과 검사의 짝 | [references/philosophy.md](references/philosophy.md) |
| 배경색, 페이지 크기·기울기, 넘김 길이·접힘, 끊김 fps, 표시 색·굵기, 검사 기준값 | [references/style.json](references/style.json) |
| 장면 JSON의 키 | [references/spec.md](references/spec.md) |
| 캡처, 좌표 격자, 검사, 스케치, 렌더 | [scripts/docflip.py](scripts/docflip.py) |

스크립트는 아래처럼 실행한다. 이유 글을 처음 쓸 때 상업적으로 써도 되는 SIL OFL 손글씨 글꼴 하나를 `~/.cache/akbun-docflip/fonts`에 받는다.

```bash
uv run --no-project --python 3.12 --with pillow --with numpy python -I scripts/docflip.py <capture|grid|check|times|sketch|render|selftest> ...
```

## 순서

입력은 대본 구간 하나와 그 구간이 근거로 드는 공식문서 URL 목록이다. 장면 파일은 `<작업 폴더>/docflip/<장면 id>/scene.json`에 두고, 캡처는 같은 폴더에 둔다. 작업 폴더는 사용자가 준 영상 작업 폴더이고, 없으면 지금 폴더다.

1. **의도**: 이 장면이 끝날 때 시청자가 알게 되는 것을 한 문장으로 쓴다. 문서마다 대본이 인용하는 문장 하나를 고른다. 대본에 없는 문서나 문장은 넣지 않는다.
2. **캡처**: 문서마다 `capture <url> <장면 폴더>/<이름>.png`로 폭 1280px 페이지를 찍는다. 쿠키 배너가 문장을 가리거나 로그인이 필요하면 사용자에게 그 문서의 전체 페이지 캡처를 받는다. 그다음 `grid`로 좌표 격자를 덧그린 그림을 만들어 한 장씩만 보고, 인용 문장의 상자 `[x0, y0, x1, y1]`(캡처 픽셀)과 페이지에 보일 세로 위치 `y`를 정한다. 화살표처럼 표시만으로 이유가 안 보이면 `note`에 대본 낱말로 한마디를 적는다.
3. **spec과 검사**: `spec.md` 형식으로 장면을 쓴다. 넘김과 표시의 시각은 `times`가 보여 주는 말의 시각에 맞춘다. `check scene.json`이 100%가 될 때까지 고친다.
4. **스케치**: `sketch scene.json sketch.png`로 네 순간(첫 표시가 그어진 뒤, 첫 넘김 중간, 마지막 표시가 그어진 뒤, 끝)을 2x2로 만들어 사용자에게 보이고 답을 기다린다. 표시가 문장을 비켜 갔으면 상자 좌표만 고친다.
5. **렌더**: 승인되면 `render scene.json scene.mp4`. 페이지 넘김 소리와 배경음악은 장면에 넣지 않고 편집 타임라인에서 넘김 시각(`turn`)에 맞춰 깐다.

결과로 장면마다 `scene.json`, 캡처 PNG, `sketch.png`, `scene.mp4`를 낸다. 캡처는 문서 원본 그대로 쓰고, 문장을 고치거나 지우지 않는다.
