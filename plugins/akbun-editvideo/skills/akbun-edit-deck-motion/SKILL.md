---
name: akbun-edit-deck-motion
description: 디자인 원천(akbun-presentation 등)이 export한 렌더 폴더에 움직임과 타이밍만 입혀 설명 영상의 편집본을 만든다. 단계 사이에서 같은 id 요소의 위치·크기를 보간하고, 나타나거나 모양이 바뀌는 요소는 교차 페이드, 슬라이드가 바뀌면 배경을 거쳐 넘어간다. 결과는 edit.json(시간표)·SRT 자막·video.html(시각 t의 프레임)·확인용 콘택트 시트이고, 프레임 렌더·MP4·DaVinci Resolve 내보내기는 영상 내보내기 앱이 이 폴더를 읽어 한다. 디자인 값은 갖지 않는다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-edit-deck-motion

## 목적

발표 덱처럼 단계로 나뉜 장면을 영상으로 움직인다. 이 skill이 맡는 것은 **움직임과 타이밍**뿐이다.

| 맡는 곳 | 무엇 |
|---|---|
| 디자인 원천(예: [akbun-presentation](../../../akbun-presentation/skills/akbun-presentation/SKILL.md)) | 색·글꼴·배치·그리기. 렌더 폴더(`render.html`, `deck.json`, `tokens.json`)를 export한다 |
| 이 skill | 페이지 순서, 머무는 시간, 전환 길이·이징, 보간 규칙(`scripts/motion.js`), 자막 시간 |
| 영상 내보내기 앱 | 프레임 렌더, MP4, Resolve 내보내기, 웹 리뷰(시각·영역 댓글) |

움직임 규칙은 `scripts/motion.js` 하나에만 있고, 타이밍 계산은 `scripts/motion.py` 하나에만 있다. 영상 앱도 `build` 결과 폴더의 `motion.js`를 그대로 쓴다. 디자인을 바꾸려면 디자인 원천을 고치고 렌더 폴더를 다시 export한다. 이 skill에 색·크기를 넣지 않는다.

## 입력

디자인 원천이 export한 렌더 폴더 하나. 형식은 akbun-presentation의 [deck-spec.md](../../../akbun-presentation/skills/akbun-presentation/references/deck-spec.md) `## 렌더 폴더 계약`이다. 다른 디자인 원천도 같은 계약(`stateAt`·`drawState`·`pageCount`, 단계 사이에 유지되는 요소 `id`, 단계별 `caption`)을 지키면 그대로 쓸 수 있다.

## 작업 흐름

`<skill>`은 이 `SKILL.md`가 있는 디렉터리다. 명령은 모두 같은 접두어로 실행한다.

`motion.py`를 실행하는 공통 접두어다.

```bash
uv run --no-project --python 3.12 --with pillow python -I <skill>/scripts/motion.py
```

1. `plan <렌더 폴더> -o edit.json`으로 시간표 초안을 만든다. 페이지는 deck 순서 그대로이고, 머무는 시간(`hold`)은 자막 글자 수(공백 제외) ÷ 초당 7자 + 1초, 최소 2초다. 전환(`in`)은 같은 슬라이드의 다음 단계 0.8초, 다른 슬라이드 0.5초, 첫 페이지 0초다.
2. 필요하면 edit.json을 고친다. 고칠 수 있는 값은 페이지마다 `hold`(초), `in`(초), `ease`(`inOut` 기본, `out`, `linear`)와 페이지 순서·반복이다. 강조 순간을 길게 보여 주려면 그 페이지의 `hold`를 늘린다.
3. `check <렌더 폴더> edit.json`으로 페이지가 deck에 있는지, 시간이 맞는지 본다. 자막을 읽을 시간보다 `hold`가 짧으면 경고한다.
4. `sheet <렌더 폴더> edit.json -o sheet.png`로 전환 30% 지점과 머무는 구간 시작 프레임을 모은 콘택트 시트를 만들고 한 번에 본다. 전환이 끊기지 않는지, 새 요소가 한 번에 하나씩 나타나는지, 자막이 장면과 맞는지 본다.
5. `srt <렌더 폴더> edit.json -o 자막.srt`로 자막 파일을 쓴다. 자막은 전환이 끝난 뒤 시작해 그 페이지 끝까지 보이고, 이어지는 페이지가 같은 자막이면 한 줄로 합쳐 전환 중에도 꺼지지 않는다.
6. `build <렌더 폴더> edit.json -o <편집 폴더>`로 영상 앱에 넘길 폴더를 만든다. 렌더 폴더 전체에 `edit.json`(시작·끝 시각 확정), `edit.js`, `motion.js`, `video.html`이 더해진다.

`video.html`은 `?t=초`로 그 시각 한 프레임, `?play=1`로 실시간 재생, `?probe=초`로 그 시각에 보간된 요소 좌표(JSON)를 보여 준다. 프레임에는 자막을 굽지 않는다(자막은 SRT·`captions`로 따로 넘긴다). 확인용으로 `&caption=1`을 붙이면 디자인 원천 토큰의 글꼴·색으로 자막을 얹는다. 영상 내보내기 앱은 video.html을 진입점으로 열고 `window.akbunScene`(`duration`, `captions: [{start, end, text}]`, `ready`, `seek(t)`)만 부른다. 앱은 보간을 따로 구현하지 않는다.

## 움직임 규칙

- 같은 슬라이드의 다음 단계: 두 단계에 모두 있는 같은 `id` 요소는 위치·크기(`x`·`y`·`w`·`h`, 화살표 `points`, 마커 `cx`·`cy`)를 이징으로 옮긴다. 새로 나타나는 요소, 사라지는 요소, 모양(`role`)이나 글자가 바뀌는 요소는 두 장면을 교차 페이드한다. 그래서 디자인 원천의 단계별 연속 슬라이드 규칙(위치 고정, 필요한 요소만 추가, 강조 이동)이 그대로 자연스러운 움직임이 된다.
- 다른 슬라이드: 앞 장면이 배경색으로 사라진 뒤 다음 장면이 나타난다. 두 장면 글자가 겹쳐 보이지 않게 하기 위해서다.
- 장면을 움직이고 싶으면(카메라 이동, 확대) 디자인 원천에 단계를 더해 요소 좌표를 바꾼다. 이 skill에 따로 좌표를 쓰지 않는다.

## 검증

`scripts/motion.py --selftest <렌더 폴더>`는 시간표 계산(자동 hold·in, 시작·끝 연결, 자막 이어받기, SRT 시각, 잘못된 페이지·짧은 hold 검출)을 시험하고, 렌더 폴더를 주면 같은 `id` 상자가 x 100 → 300으로 옮겨 갈 때 전환 25% 지점에서 x가 112.5(inOut 이징)인지 `probe`로 보고, 실제로 그린 전환 중간 프레임이 앞뒤 정지 프레임과 다른지 픽셀로 비교한 뒤 시트까지 만든다. motion.js·motion.py를 고치면 실행한다.

## 예시

[examples/vllm-batching/](examples/vllm-batching/)은 akbun-presentation 예시 덱(질문 1장 + 3단계 본문)에 `plan` 기본값을 입힌 결과다. `edit.json`(약 29초), `edit.srt`, `sheet.png`가 있다.

## 결과 보고

편집 폴더 경로, 총 길이(초)와 페이지 수, `check` 경고, 콘택트 시트 경로, SRT 경로를 적는다. 프레임 렌더·MP4·Resolve 내보내기는 이 skill이 하지 않았음을 밝힌다.
