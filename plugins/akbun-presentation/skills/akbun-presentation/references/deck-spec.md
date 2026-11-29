# deck.json 형식

덱 한 개를 JSON 하나로 쓴다. 좌표·크기는 모두 1920×1080 기준 px이고, 색·굵기·선은 쓰지 않는다. 모양은 `role`이 정하고 값은 [tokens.json](tokens.json)에서 온다. 형식 예시는 [examples/vllm-batching/deck.json](../examples/vllm-batching/deck.json)이다.

## 슬라이드

| 키 | 값 |
|---|---|
| `id` | 슬라이드 이름(영어 소문자·하이픈) |
| `type` | `cover`, `question`, `content` |
| `title`, `subtitle` | `cover`일 때 |
| `part`, `question` | `question`일 때. 화면 가운데에 묶여 놓인다 |
| `header` | `content` 헤더 한 줄 |
| `messages` | `content` 메시지 1~2줄. 대본을 줄인 것이 아니라 이 장의 결론이다 |
| `footnote` | 출처 짧은 표시명 |
| `caption` | 단계가 없을 때의 대본 한 줄(pptx 노트, 영상 자막) |
| `elements` | 그릴 요소 목록. 배열 순서대로 그린다 |
| `steps` | 단계별 연속 슬라이드. 없으면 한 장 |

## 요소

모든 요소는 덱 안에서 겹치지 않는 `id`를 가진다. 영상 도구는 단계 사이에서 같은 `id`를 보간하므로, 같은 대상은 단계가 바뀌어도 같은 `id`를 쓴다. 처음에 숨길 요소는 `"hidden": true`.

| `type` | 키 |
|---|---|
| `box` | `x`, `y`, `w`, `h`, `role`, `label`(문자열 또는 줄 배열), `sub`(아래 작은 줄), `size`(`label`·`sub`·px), `labelPos`(`center` 기본, `above` 경계 기본, `top-left`, `top-right`. `sub`는 `center`일 때만 그린다), `bold`, `cell`(격자·대기열 칸이면 true), `legend`(범례 견본이면 true) |
| `text` | `x`, `y`(글자 상자 위쪽), `text`, `size`, `color`(`line`·`body`·`accent`·`problem`·`inactive`), `align`(`left`·`center`·`right`, center·right면 x가 가운데·오른쪽 끝), `bold` |
| `arrow` | `points`(꺾이는 점 목록, 마지막이 머리), `role`(`flow`·`problemFlow`·`thin`), `head`(기본 true), `label`, `labelX`, `labelY` |
| `marker` | `cx`, `cy`, `n`, `role`(`markerOk`·`markerProblem`) |
| `cross` | `cx`, `cy`, `size` |

`box`의 `role`은 tokens.json `roles`에서 고른다: `component`(흰 선), `hero`(노랑 채움), `solid`(흰 채움), `boundary`(흰 점선, 라벨은 위), `focus`(노랑 선), `problem`(빨강 선), `inactive`(회색, 아직 일어나지 않은 것), `tag`(노랑 채움 꼬리표).

## 단계

`steps`의 각 항목은 앞 단계 위에 누적된다. 각 단계는 pptx 한 장이자 영상의 키프레임이다.

| 키 | 값 |
|---|---|
| `show` | 이 단계에서 나타나는 요소 `id` 목록 |
| `hide` | 사라지는 요소 `id` 목록 |
| `set` | `{id: {바꿀 키: 값}}`. 강조 이동(`role`), 라벨·색 변경 |
| `caption` | 이 단계의 대본 한 줄 |

강조를 옮길 때는 새 대상의 `role`을 바꾸고 이전 대상은 기본 `role`로 되돌린다.

## 렌더 폴더 계약

`deck.py export`가 만드는 폴더가 발표와 영상 도구 사이의 유일한 계약이다. 영상 도구는 이 폴더 밖의 파일을 읽지 않는다.

| 파일 | 내용 |
|---|---|
| `render.html` | 렌더러. `?slide=N&step=K`로 한 장, `?check=1`로 검사 |
| `deck.json`, `deck.js` | 덱(`window.DECK`) |
| `tokens.json`, `tokens.js` | 디자인 토큰(`window.TOKENS`) |

render.html은 세 함수를 연다. 움직임 도구(akbun-edit-deck-motion)는 두 단계의 상태를 얻어 같은 `id` 요소의 좌표·크기를 보간하고, 나타나거나 모양이 바뀌는 요소는 두 장면을 따로 그려 섞는다. 렌더러는 투명도를 다루지 않는다.

```javascript
window.stateAt(slideIndex, stepIndex)  // {slide, step, meta, caption, elements}
window.drawState(state)                // 1920x1080 캔버스에 그리고 글자 상자 목록을 돌려준다
window.pageCount(slideIndex)           // 슬라이드의 단계 수(최소 1)
```

움직임 도구가 기대는 나머지 약속이다. 바꾸면 움직임 도구도 함께 고친다.

| 약속 | 내용 |
|---|---|
| 캔버스 | `<canvas id="c" width="1920" height="1080">` 하나에 그린다 |
| 준비 신호 | 글꼴을 다 받고 첫 장을 그리면 `document.title`이 `ready`가 된다 |
| 보고 자리 | `<pre id="report">`가 있다(검사·probe 결과 JSON) |
| 끝 태그 | `</body>`가 있다(움직임 도구가 그 앞에 script를 붙인다) |
| 배경색 | `window.TOKENS.colors.BG` |
