---
name: akbun-edit-hanji
description: 대본의 모션 장면을 구겨진 회색 종이 위 흑백 망점 사진 오림, 금색·코발트 강조, 명조 제목과 코딩체 캡션으로 움직이는 신문 콜라주 모션그래픽 hanji로 만든다. 장면마다 의도 한 문장을 먼저 쓰고, 4프레임 스케치로 의도를 확인받은 뒤, 오림 소재 프롬프트를 내고, 받은 소재로 장면 mp4(1920x1080, 30fps)를 렌더한다. "이 장면 hanji로 만들어줘", "종이 콜라주 모션 만들어줘", "4프레임 스케치부터 보여줘" 요청에 사용한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-edit-hanji

hanji의 목표는 의도가 담긴 애니메이션이다. 장면마다 의도를 먼저 정하고, 네 장의 정지 화면으로 그 의도가 보이는지 확인한 뒤에야 영상을 만든다. 화면 체계(종이, 오림, 글꼴, 색, 움직임)는 고정이고, 장면마다 바뀌는 것은 의도와 소재뿐이다.

## 무엇을 정할 때 어느 파일

| 정할 것 | 파일 |
|---|---|
| 왜 이렇게 만드는지, 원칙과 검사의 짝(구도 규칙 포함) | [references/philosophy.md](references/philosophy.md) |
| 색, 글꼴, 종이 질감, 오림 처리, 움직임 길이, 효과음 규칙, 구도·검사 기준값 | [references/style.json](references/style.json) |
| 장면 JSON의 키와 레이어 종류 | [references/spec.md](references/spec.md) |
| 오림·사진 소재 프롬프트 | [references/prompts.md](references/prompts.md) |
| 스케치, 검사, 렌더 | [scripts/hanji.py](scripts/hanji.py) |
| 완성된 장면 예시 | [examples/sendmessage/](examples/sendmessage/) |

스크립트는 아래처럼 실행한다. 처음 실행할 때 SIL OFL 글꼴 세 개를 `~/.cache/akbun-hanji/fonts`에 받는다.

```bash
uv run --python 3.12 --with pillow --with numpy python -I scripts/hanji.py <check|times|sketch|render|sound|frame|export|pull|selftest> ...
```

## 순서

입력은 장면 하나다. 대본 문장과, 있으면 그 장면에서 전하려는 것·대상·표시·전환을 받는다. 여러 장면이면 장면마다 아래를 반복하고, 장면 파일은 `<작업 폴더>/hanji/<장면 id>/scene.json`에 둔다. 작업 폴더는 사용자가 준 영상 작업 폴더이고, 없으면 지금 폴더다.

1. **의도**: 철학 1·2를 따라 `intent` 한 문장과, 무엇이 무엇으로 바뀌는지를 정한다. 대본에 없는 사실이나 수치는 넣지 않는다.
2. **네 장**: 철학 3과 8을 따라 `frames` 네 개를 먼저 쓰고, 그 네 장을 만드는 레이어와 시간을 `spec.md` 형식으로 쓴다. 등장 시각은 `times`로 본 말의 시각에 맞춘다. 오림 소재는 아직 없으니 `src`를 비우고 `label`과 `aspect`로 자리를 잡는다.
3. **검사와 스케치**: `check scene.json`이 100%가 될 때까지 spec을 고친다. 그다음 `export <작업 폴더>/hanji <장면 순서대로 scene.json ...>`로 `hanji/storyboard.json`과 `hanji/sketches/cut_NN.png`(장면마다 2x2 시트)를 만든다. 사용자는 이것을 akbun-storyboard로 가져와 장면마다 의도, 대본, 길이, 4프레임의 시각과 설명(beats)을 고친다. 여기서 멈추고 답을 기다린다. 사용자가 고친 storyboard.json을 다시 내보냈다고 하면 `pull <그 storyboard.json> <scene.json ...>`으로 고친 값을 되돌리고, 레이어를 거기에 맞춘 뒤 `check`부터 다시 한다. 장면과 컷은 storyboard의 part 키(= 장면 id)로 짝짓는다.
4. **소재**: 승인된 장면의 `cutout`·`photo` 레이어와 `backdrop` 배경 사진마다 `prompts.md`의 프롬프트를 채워 사용자에게 준다. 사용자가 만든 그림을 `assets/<id>.png`로 받아 `src`에 적는다. 다른 장면에서 이미 만든 같은 대상은 그 파일을 다시 쓴다. 실제 그림은 자리표시와 가로세로 비율이 달라 커지거나 화면 밖으로 나가고 캡션을 덮으므로, `src`를 적은 뒤 `check`를 다시 100%로 맞추고 스케치를 다시 본다. 비율 때문에 큰 그림 규칙을 못 지키면(가늘고 긴 물체) 크기를 억지로 키우지 말고 더 넓은 물체로 소재를 다시 만든다.
5. **렌더와 소리**: `render scene.json scene.mp4`, 그리고 `sound scene.json scene.wav`로 효과음 트랙을 만든다. 효과음은 시선을 받는 그림의 등장(낮은 휙 + 종이 소리), 표시가 그어질 때(마커·똑딱), 태그(딸깍), 카메라 이동(휙), 전환(찢김·밀림·셔터)에만 달고 글자에는 달지 않는다. 파일은 `<작업 폴더>/hanji/sounds/sfx/<이름>[-번호].*`에서 찾고, 이름과 음량은 `style.json`의 `sound`를 따른다. 없는 이름은 사용자 음원 라이브러리에서 찾아 그 이름으로 둔다. 배경음악은 장면에 넣지 않고 편집 타임라인에 -20dB 안팎으로 깔아 목소리 아래로 낮춘다. 렌더 뒤 `sketch`를 다시 만들어 소재가 들어간 네 장을 한 번 보고, 오림 가장자리에 초록이 남았거나 물체가 잘렸으면 그 소재만 다시 만든다.

결과로 장면마다 `scene.json`, `sketch.png`, `scene.mp4`, `scene.wav`와 소재 프롬프트 목록을 낸다.
