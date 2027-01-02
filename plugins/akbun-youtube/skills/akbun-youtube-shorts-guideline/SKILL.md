---
name: akbun-youtube-shorts-guideline
description: 세로 YouTube 쇼츠를 만들거나 검사할 때 따르는 레이아웃과 구성 기준. 휴대폰 화면에서 가려지는 자리를 피한 위아래 검은 띠, 그림과 자막 자리, 본편 없이도 이해되는 장면 순서, 관련 동영상 링크를 가리키는 마무리를 JSON과 JSONL로 관리한다. "쇼츠 만들어줘", "쇼츠 레이아웃 잡아줘", "이 쇼츠 가려지는 곳 있는지 봐줘", "쇼츠 기준 바꿔줘" 요청에 사용한다.
---

# akbun-youtube-shorts-guideline

쇼츠의 화면 자리와 구성 기준을 정한다. 값과 규칙은 아래 두 파일에만 있고, 이 문서에는 옮겨 적지 않는다.

| 정할 것 | 파일 |
|---|---|
| 캔버스, 검은 띠, 그림과 자막 자리, 휴대폰에서 가려지는 자리 | [references/layout.json](references/layout.json) |
| 화면, 자막, 이야기, 마무리, 게시 규칙 | [references/rules.jsonl](references/rules.jsonl) 한 줄에 규칙 하나 |

DaVinci Resolve에서 자르고 렌더하는 방법은 `akbun-editvideo`의 `davinciresolve-youtube-shorts`, 쇼츠 후보와 대본의 초 단위 구조는 `akbun-contentcreator`의 `akbun-contentcreator-publish-kit`, 제목과 설명 입력은 [`akbun-youtube-set-video-metadata`](../akbun-youtube-set-video-metadata/SKILL.md)가 맡는다.

## 만들 때

1. 두 파일을 모두 읽는다. 사용자가 이번 쇼츠에만 다른 값을 말하면 그 값을 쓰고 파일은 고치지 않는다.
2. 장면 목록을 먼저 쓴다. 장면마다 본편 시각, 보여 줄 한 가지, 자막을 적고 `story` 규칙으로 순서를 정한다.
3. `layout.json`의 좌표를 코드에서 읽어 배치한다. 숫자를 새로 정하지 않는다.
4. 아래 검사를 통과한 뒤 결과를 전달한다. 업로드는 사용자가 요청할 때만 한다.

## 검사할 때

1. 장면마다 프레임을 하나 이상 뽑고, `overlays`는 반투명 상자로, `content`와 `related_video_link`는 테두리로 겹쳐 한 장으로 본다. ffmpeg라면 범위마다 `drawbox=x=<x0>:y=<y0>:w=<x1-x0>:h=<y1-y0>:color=red@0.4:t=fill`을 만든다.
2. `black_bars`가 검은색인지는 눈으로 보지 않고 움직임이 있는 프레임까지 픽셀 값으로 확인한다. 영상 압축 흔적이 남으므로 경계에서 2px은 빼고, 채널 값 16까지는 검은색으로 본다.
3. `rules.jsonl`을 한 줄씩 `check`로 판정하고 `pass`, `fail`, `unverified` 중 하나로 적는다. `must`가 `fail`이면 고치고 다시 검사한다. 올리기 전이면 `publish`는 `unverified`다.

## 기준을 바꿀 때

- 좌표는 `layout.json`, 나머지는 `rules.jsonl`을 고친다. 같은 내용을 두 파일에 적지 않는다.
- 뜻이 같은 규칙이 있으면 새 줄을 더하지 않고 그 줄을 고친다. `id`는 바꾸지 않는다.
- 규칙의 키는 `id`, `topic`, `level`(`must`, `should`), `rule`, `why`, `check`, `source`다. `source`는 `owner`(채널 주인이 정함), `measured`(화면에서 잼), `practice`(만들며 정함), 공식 문서 주소 중 하나다.
- 휴대폰 화면 캡처를 새로 받으면 `overlays`와 `related_video_link`를 다시 재고 `sources`의 `how`와 `date`를 함께 고친다. `content`와 `overlays`가 겹치면 `content`를 줄인다. 캡처 이미지, 채널 이름, 영상 주소는 저장소에 남기지 않는다.
