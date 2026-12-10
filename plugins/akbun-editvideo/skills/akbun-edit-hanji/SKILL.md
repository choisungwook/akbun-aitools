---
name: akbun-edit-hanji
description: 대본의 모션 장면을 종이 콜라주 모션그래픽으로 만든다. 화면 체계는 둘 중 하나를 고른다. hanji(기본)는 구겨진 회색 종이 위 흑백 망점 오림, 금색·코발트 강조, 명조 제목과 코딩체 캡션이고, collage는 오프화이트 종이 위에 장면마다 구도를 바꿔 망점 사진 조각과 아이콘 스티커, 검은 테이프 글자, 주황 화살표·동그라미, 큰 망점 글자다. 장면마다 의도 한 문장을 먼저 쓰고, 4프레임 스케치로 의도를 확인받은 뒤, 소재 프롬프트를 내고, 받은 소재로 장면 mp4(1920x1080, 30fps)를 렌더한다. "이 장면 hanji로 만들어줘", "종이 콜라주 모션 만들어줘", "collage 스타일로", "4프레임 스케치부터 보여줘" 요청에 사용한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-edit-hanji

hanji의 목표는 의도가 담긴 애니메이션이다. 장면마다 의도를 먼저 정하고, 네 장의 정지 화면으로 그 의도가 보이는지 확인한 뒤에야 영상을 만든다. 화면 체계(종이, 오림, 글꼴, 색, 움직임)는 영상 하나 안에서 고정이고, 장면마다 바뀌는 것은 의도와 소재, 그리고 collage의 구도다.

## 무엇을 정할 때 어느 파일

| 정할 것 | 파일 |
|---|---|
| 왜 이렇게 만드는지, 원칙과 검사의 짝(구도·표시 규칙 포함) | [references/philosophy.md](references/philosophy.md) |
| 색, 글꼴, 종이 질감, 오림 처리, 움직임 길이, 효과음, 검사 기준값(collage 값은 `collage` 키) | [references/style.json](references/style.json) |
| hanji 장면 JSON의 키와 레이어 종류 | [references/spec.md](references/spec.md) |
| collage 장면 파일(`scene.py`)에 쓰는 호출 | [references/collage.md](references/collage.md) |
| 오림·사진·배경 소재 프롬프트 | [references/prompts.md](references/prompts.md) |
| collage 아이콘(DB, 서버, 프로세스 등)의 뜻·프롬프트·파일 | [references/icons.jsonl](references/icons.jsonl), [assets/icons/](assets/icons/) |
| hanji 스케치, 검사, 렌더 | [scripts/hanji.py](scripts/hanji.py) |
| collage 검사, 스케치, 렌더 | [scripts/collage.py](scripts/collage.py) |
| 완성된 장면 예시 | [examples/sendmessage/](examples/sendmessage/)(hanji), [examples/collage-handle/](examples/collage-handle/)(collage) |

스크립트는 아래처럼 실행한다. 처음 실행할 때 SIL OFL 글꼴을 `~/.cache/akbun-hanji/fonts`에 받는다.

```bash
uv run --python 3.12 --with pillow --with numpy python -I scripts/hanji.py <check|times|sketch|render|sound|frame|export|pull|selftest> ...
uv run --python 3.12 --with pillow --with numpy python -I scripts/collage.py <times|check|sketch|still|render|vary|selftest> <scene.py ...> [출력 파일] [still 시각 ...]
```

## 순서

입력은 장면 하나다. 대본 문장과, 있으면 그 장면에서 전하려는 것·대상·표시·전환을 받는다. 여러 장면이면 장면마다 아래를 반복하고, 장면 파일은 `<작업 폴더>/hanji/<장면 id>/scene.json`(hanji) 또는 `scene.py`(collage)에 둔다. 작업 폴더는 사용자가 준 영상 작업 폴더이고, 없으면 지금 폴더다. 화면 체계는 사용자가 collage를 말했을 때만 collage로 하고, 한 영상 안에서 섞지 않는다.

1. **의도**: 철학 1·2를 따라 `intent` 한 문장과, 무엇이 무엇으로 바뀌는지를 정한다. 대본에 없는 사실이나 수치, 대본이 말하지 않은 관계(화살표·≠로 잇는 것)는 넣지 않는다.
2. **네 장**: 철학 3과 8을 따라 `frames` 네 개를 먼저 쓰고(collage는 장면이 하는 일에 맞춰 `layout`을 `style.json`의 `use`에서 고른다), 그 네 장을 만드는 레이어와 시간을 hanji는 `spec.md`, collage는 `collage.md` 형식으로 쓴다. 등장 시각은 `times`로 본 말의 시각에 맞춘다(collage는 어절마다 찍는다). 오림 소재는 아직 없으니 hanji는 `src`를 비우고 `label`과 `aspect`로, collage는 아직 없는 파일 경로(`../assets/<id>.png`)를 적어 자리표시로 자리를 잡는다. collage의 서버·DB·프로세스처럼 물건으로 바꾸기 어려운 IT 대상은 `icons.jsonl`의 아이콘을 쓰고, 없으면 이 단계에서 skill의 `icons.jsonl`에 같은 문체로 행을 하나 더해 그 `id`로 자리표시를 그리고(저장소를 고칠 수 없으면 그 행을 결과와 함께 사용자에게 준다), 그림은 4단계에서 만든다.
3. **검사와 검수**: `check`가 100%가 될 때까지 장면을 고친다. hanji는 그다음 `export <작업 폴더>/hanji <장면 순서대로 scene.json ...>`로 `hanji/storyboard.json`과 `hanji/sketches/cut_NN.png`(장면마다 2x2 시트)를 만들고, `akbun-storyboard project_import path=<절대 경로>/hanji/storyboard.json`으로 바로 올린다. 사용자에게 프로젝트 이름을 알리고, 장면마다 의도·대본·길이·4프레임(beats)을 고치거나, 스케치를 눌러 그 자리에 댓글을 달거나, 상태를 `approved`(그대로 둠)·`changes`(다시)로 정해 달라고 한 뒤 멈춘다. 사용자가 다 봤다고 하면 `project_export id=<p> path=<절대 경로>/hanji/storyboard.json`으로 받아 `pull <그 storyboard.json> <scene.json ...>`으로 고친 값을 되돌리고, `comment_list project_id=<p> open_only=true`의 댓글을 그 장면의 수정 요청으로 읽어 레이어를 고친 뒤 `check`부터 다시 한다. 댓글의 `scene_id`는 `project_get`에서 그 장면의 part 키(= 장면 id)로 바꿔 짝짓는다. 상태가 `approved`인 장면은 손대지 않는다. 댓글에 `x`, `y`가 있으면 2x2 시트 위의 비율이므로 0.5보다 큰지로 프레임(왼쪽 위 1, 오른쪽 위 2, 왼쪽 아래 3, 오른쪽 아래 4)을 정하고, 그 칸 안 위치에 놓인 레이어를 고친다. 고친 장면은 새 스케치를 `media_add`로 올려 `scene_update id=<s> media_id=<m>`로 바꾸고, 댓글은 `comment_update id=<c> resolved=1` 뒤 고친 내용을 `comment_add author=claude`로 답한다. 뜻이 모호한 댓글은 풀지 않고 질문으로 답한다. `akbun-storyboard` 명령이 없거나 collage 장면이면 `sketch`로 만든 2x2 시트를 주고 멈춘다. collage 장면이 둘 이상이면 그 전에 `vary <장면 순서대로 scene.py ...>`가 100%여야 한다.
4. **소재**: 승인된 장면의 오림·사진과 `backdrop` 배경 사진(hanji만)마다 `prompts.md`의 프롬프트를, 새 아이콘은 `icons.jsonl`의 `prompt`를 사용자에게 준다. 사용자가 만든 그림을 `assets/<id>.png`(아이콘은 skill의 `assets/icons/<id>.png`)로 받아 적는다. 다른 장면에서 이미 만든 같은 대상은 그 파일을 다시 쓴다. 실제 그림은 자리표시와 가로세로 비율이 달라 커지거나 화면 밖으로 나가고 글자를 덮으므로, 소재를 넣은 뒤 `check`를 다시 100%로 맞추고 스케치를 다시 본다. 비율 때문에 큰 그림 규칙을 못 지키면(가늘고 긴 물체) 크기를 억지로 키우지 말고 더 넓은 물체로 소재를 다시 만든다.
5. **렌더와 소리**: hanji는 `render scene.json scene.mp4`와 `sound scene.json scene.wav`로 효과음 트랙을 따로 만들고, collage는 `render scene.py scene.mp4`가 효과음을 넣은 mp4 하나를 만든다. 효과음은 시선을 받는 그림의 등장(낮은 휙 + 종이 소리), 표시가 그어질 때(마커·똑딱), 태그(딸깍), 카메라 이동(휙), 전환(찢김·밀림·셔터)에만 달고 글자에는 달지 않는다. 파일은 `<작업 폴더>/hanji/sounds/sfx/<이름>[-번호].*`에서 찾고, 이름과 음량은 `style.json`의 `sound`를 따른다. 없는 이름은 사용자 음원 라이브러리에서 찾아 그 이름으로 둔다. 배경음악은 장면에 넣지 않고 편집 타임라인에 -20dB 안팎으로 깔아 목소리 아래로 낮춘다. 렌더 뒤 `sketch`를 다시 만들어 소재가 들어간 네 장을 한 번 보고, 오림 가장자리에 초록이 남았거나 물체가 잘렸으면 그 소재만 다시 만든다.

결과로 장면마다 장면 파일(`scene.json` 또는 `scene.py`), 스케치, `scene.mp4`(hanji는 `scene.wav`도)와 소재 프롬프트 목록을 낸다.
