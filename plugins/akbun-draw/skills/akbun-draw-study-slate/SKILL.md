---
name: akbun-draw-study-slate
description: akbun-presentation의 다크 발표 디자인을 설명 영상으로 넓힌 화면 스타일 slate. 사용자가 공부한 자료와 직접 쓴 대본을 받아 akbun-persona-akbun의 생각 방식(왜 먼저, 조건 붙은 숫자, 확인과 짐작 구분)으로 장면을 고르고, #252525 배경 위 흰 선 다이어그램·노랑 핵심 하나·빨강 문제 경로를 발표의 단계별 연속 슬라이드처럼 한 단계씩 빌드한다. 목소리는 사용자가 나중에 녹음하고, 모델은 장면 SVG와 시간 속성만 쓰며 akbun-draw-motion-doodle의 render_doodle.py가 소리 없는 MP4를, check_slate.py가 숫자 검사를 맡는다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-draw-study-slate

## 목적과 경계

사용자가 공부한 자료와 직접 쓴 대본을 받아, 그 대본을 읽을 때 뒤에 깔 화면을 만든다. 결과물은 소리 없는 MP4(다른 영상 위에 겹칠 때만 투명 MOV)와 장면 표다. 목소리는 사용자가 나중에 녹음하고, 녹음 뒤 시각을 다시 맞춘다.

- 대본은 사용자가 쓴다. 대본이 없으면 대신 쓰지 않고 장면 표만 만들어 장면마다 "말할 것" 메모 한 줄을 둔다.
- 이 skill은 두 skill을 넓힌다. 화면 디자인은 [akbun-presentation](../../../akbun-presentation/skills/akbun-presentation/SKILL.md), 장면을 고르는 생각은 akbun-persona-akbun이다. 이 문서는 발표를 영상으로 바꿀 때 달라지는 것만 정한다.
- 발표 덱(.pptx)과 발표 대본은 akbun-presentation의 범위다. 다른 skill이 이 스타일의 영상 장면이 필요하면 이 문서를 링크한다.
- 사람 얼굴·손·실사 인물은 그리지 않는다. 기술 로고는 akbun-presentation의 로고 규칙을 따른다.

## 문서 지도

| 정할 것 | 볼 곳 |
|---|---|
| 색, 글자 크기, 다이어그램 부품, 다이어그램 영역, 단계별 연속, 화면 글자 말투 | akbun-presentation `SKILL.md`의 "색상", "폰트와 글자 크기", "고정 위치", "다이어그램", "단계별 연속 슬라이드", "말투" 절. 아래 "영상에서 바뀌는 것"만 다르다 |
| 장면을 나누고 질문·숫자·짐작을 다루는 법 | [references/philosophy.md](references/philosophy.md). akbun-persona-akbun이 설치돼 있으면 그 생각 방식이 먼저다 |
| 검사 기준값(색, 선, 점선, 글자 크기, 노랑 개수, 모션 길이, 자막 자리) | [references/style.json](references/style.json). akbun-presentation 값을 옮겨 둔 것이고 `check_slate.py`가 읽는다 |
| 녹음 전후 시각 계산 | [code-window-lilac의 "녹음 전후 시각 맞추기"](../akbun-draw-code-window-lilac/SKILL.md#녹음-전후-시각-맞추기)를 그대로 따른다 |
| 렌더러와 시간 속성 | [akbun-draw-motion-doodle](../akbun-draw-motion-doodle/SKILL.md)의 `scripts/render_doodle.py` 머리 주석 |
| 예시 | [references/example/](references/example/) — 스타일 확인용. 좌표·문구를 그대로 쓰지 않는다 |

## 영상에서 바뀌는 것

### 화면

- 슬라이드는 장면, 단계별 연속 슬라이드의 한 단계는 포즈다. 장면 종류는 표지, 질문·전환, 내용, 결론이다.
- 화면 글자는 핵심어만 둔다. 내용 장면에 발표의 헤더·메시지 한 줄을 기본으로 두지 않는다. 설명은 목소리와 자막이 맡고, 화면에는 라벨·숫자·용어만 남긴다. 질문·전환 장면의 질문 문장과 결론 장면의 결론 한 줄만 문장으로 쓴다. 그림은 발표의 다이어그램 영역보다 넓은 y 120~940 안에 둔다.
- 캔버스는 1920×1080 고정이고 좌표·글자·선 두께는 모두 px 그대로 쓴다. 발표의 pt 환산은 하지 않는다.
- 글꼴은 발표의 대체 글꼴인 Pretendard가 기본이다(SIL OFL. SVG를 렌더하는 결과물은 저작권 없는 글꼴을 쓴다). 루트 `<svg>`에 `font-family="'Pretendard', sans-serif"`를 둔다. 굵기는 500, 라벨·강조 700. 글자 크기는 발표 글자 크기 표의 기준 px를 그대로 쓴다(검사는 24~40, 56, 72, 104px 범위만 본다). 발표 표의 y는 글자 상자 윗변이므로 SVG `<text>`의 `y`(기준선)는 표의 y + 글자 크기다(예: 질문 문장 72px을 y 500에 두면 기준선 572). 출력·문서 카드 안의 코드·명령 글자만 `font-family="'D2Coding', monospace"`(SIL OFL)를 쓴다. 렌더 전에 `render_doodle.py --fonts "Pretendard,D2Coding"`이 모두 `ok`인지 보고, `missing`이면 렌더하지 말고 사용자에게 설치를 묻는다(공식 배포처 github.com/orioncactus/pretendard 릴리스, github.com/naver/d2codingfont 릴리스).
- 라벨·목록·카드 글자에 `•` 같은 글머리 기호를 쓰지 않는다(`check_slate.py`가 `•◦▪`를 잡는다). 파트 라벨의 가운뎃점 `·`은 쓴다.
- 발표의 각주 영역(y 960~990)은 쓰지 않는다. y 950 아래는 녹음 뒤 넣을 자막 자리라 비운다. 출처는 장면 표에 남긴다.
- 점선은 `stroke-dasharray="10 8"`(논리 경계, 문제 흐름)과 칸 격자의 상한·초과 칸 테두리 `"4 4"` 둘이다. 그 `<path>`·`<rect>`에 직접 둔다.
- 선 굵기는 발표대로 박스·경계·괄호 2, 흐름 3이다. 문제 표시 ✕는 글리프가 대체 글꼴로 가늘게 렌더되므로 글자로 쓰지 않고, 한 변 48px 두 대각선을 한 `<path>`로 굵기 6, 둥근 끝(`stroke-linecap="round"`)으로 그린다. 굵기 6은 ✕에만 쓴다.
- 사각형은 직각(`rx` 0)이다. 노랑 채움은 포즈마다 맨 바깥 요소 하나에만 둔다(노랑으로 칠한 아이콘·칸 격자 한 줄·강조 셀이 각각 하나다. 단계 마커 원과 노랑 글자는 세지 않는다).
- 빨강은 문제·실패·막힘에만 쓴다. 기다림·비용처럼 정상 동작의 대가는 대본이 문제라고 말할 때만 빨강이고, 아니면 흰 글자나 노랑 강조다.
- 파트 라벨은 자료가 파트로 나뉠 때만 쓴다. 결론 장면은 대본에 결론 문장이 있을 때만 만든다.
- 이전 강조는 다음 포즈에서 흰색으로 돌리고, 해결된 문제의 빨간 경로·✕·캡션은 다음 포즈에서 지운다.
- `font-size`·`stroke-width`에는 숫자만 쓴다(`px` 없이). 굵은 막대 `<path>`의 `stroke-width`는 막대 두께로 24, 26, 28, 30, 32 중 하나다.

### 부품

발표의 상자·화살표·경계·단계 마커·범위 괄호·표는 그대로 쓰고, 아래 넷을 더한다.

| 부품 | 모양 |
|---|---|
| 아이콘 | client·cache·DB처럼 이름 있는 대상은 컴포넌트 상자 대신 [akbun-draw-icon-line](../akbun-draw-icon-line/SKILL.md) 아이콘을 `icon_vector.py use`로 붙인다. 한 변 140~200px, 흰색(주인공이면 노랑, 문제면 빨강), 아래 16px에 라벨 28px 굵기 700 흰색. 라이브러리에 없는 대상만 컴포넌트 상자를 쓰거나 그 skill 절차로 아이콘을 만든다 |
| 칸 격자 | 숫자·횟수·시간을 눈으로 세게 한다. 한 칸 = 한 단위, 칸 30×30px, 간격 8px, 흰 채움, 줄 간격 84px. 지금 말하는 줄만 노랑. 줄 왼쪽 끝 24px 앞에 라벨 34px 굵기 700(오른쪽 맞춤). 한 칸의 뜻을 범례 한 줄(칸 하나 + `= <단위>` 30px)로 둔다. 상한·초과분은 칸 테두리만 흰 2px `stroke-dasharray="4 4"` |
| 막대 | 비율·크기 비교. 두께 24·26·28·30·32px 중 하나, 직각, 기본 흰색, 초점 노랑, 문제 빨강. 자라는 막대는 굵은 `<path>`(`stroke-width` = 두께, `stroke-linecap="butt"`)에 `data-draw`를 건다. 값 라벨은 막대 끝 뒤 16px |
| 출력·문서 카드 | 실제 명령 출력·설정 파일·로그를 보인다. 직각 사각형 흰 2px 테두리, 채움 없음, 안쪽 여백 40px. 첫 줄 `$ <명령>`은 D2Coding 28px 본문색, 나머지 줄 D2Coding 28px. 짚는 곳은 노랑 3px 테두리 상자. 지어낸 출력이면 카드 아래 "예시 출력" 24px |

### 모션

spec은 `style.json`의 `canvas`(30fps, `drawings_per_second` 30, 배경 `#252525`, 결 0)를 쓴다.

| 움직임 | 방식 | 길이 |
|---|---|---|
| 요소 등장(기본) | `data-fade`. 박스와 그 라벨처럼 함께 나오는 것은 맨 바깥 `<g data-fade>` 하나로 감싼다 | 0.25초(0.2~0.35) |
| 흐름·경계·괄호 선 | `data-draw`. `<path>`에만 건다(`<line>`·`<rect>`·`<g>`는 렌더러가 못 그린다). 요청에서 응답으로, 흐름의 시작에서 끝으로 그려진다 | path 전체 길이(px, 하위 경로 합) ÷ 1200초, 0.3초 미만이면 0.3초. 소수 둘째 자리 반올림, 검사 허용 ±0.05초 |
| 삼각 화살촉 | 별도 `<path>`·`<polygon>`에 `data-show`, 시각은 몸통 `data-draw`가 끝나는 시각 | 즉시 |
| 단계 마커, ✕와 캡션 | `data-fade`(✕와 캡션은 한 `<g>`) | 0.25초 |
| 커지기·옮기기 | `data-move` | 0.6초(0.5~0.9) |
| 장면 잇기 | 같은 주제가 이어지면 하드 컷 대신 다음 포즈에서 앞 그림을 `data-move`로 작게(배율 0.45~0.6) 옆·위로 옮기고, 비운 자리에 새 그림을 빌드한다. 옮긴 그림은 흰색으로 돌린다 | 0.6초(0.5~0.9) |
| 카드 들어오기 | 카드를 최종 자리보다 140px 아래에 두고 `data-move`로 올린다 | 0.6초 |
| 강조 옮기기, 문제 표식 지우기 | 포즈 교체 | 즉시 |

- 시간 속성이 없는 요소는 그 포즈가 시작될 때부터 보인다. 앞 포즈에서 이어지는 그림처럼 장면 내내 있는 것에 쓴다.
- 요소·포즈 교체 시각은 신호 단어 시작 0.1초 전이다(첫 포즈는 0). 포즈를 바꿀 때 이미 끝난 빌드 요소는 같은 시간 속성을 그대로 다시 적는다. 시각이 장면 기준이라 끝난 모습으로 보인다.
- **빌드**는 시간이 걸리는 등장(`data-fade`, `data-draw`, `data-move`)이다. 시간 속성(`data-show` 포함)은 SVG 맨 바깥 요소에만 둔다. 함께 나오는 것은 그 바깥 `<g>` 하나에 걸고, 그 안에는 시간 속성을 두지 않는다(Resolve 짝 skill이 맨 바깥 요소를 단위로 옮긴다). 동시에 진행 중인 빌드는 둘까지다. 셋이 겹치면 늦게 나와도 되는 쪽을 앞 빌드가 끝난 뒤로 민다.
- 마지막 빌드는 장면 끝 1.0초 전까지 끝낸다. 녹음 맞춤 뒤 신호 단어 때문에 밀리면 0.5초까지 허용한다(검사에 `--after-recording`).
- 카메라(확대·이동), 글자가 한 글자씩 써지는 효과(`data-write`), 숫자 카운터, 튀는 탄성 움직임은 쓰지 않는다. 주제가 바뀔 때만 하드 컷이고, 장면 하나는 25초 이하다.

## 작업 흐름

`<skill>`은 이 디렉터리, `<doodle>`은 [akbun-draw-motion-doodle](../akbun-draw-motion-doodle/SKILL.md) 디렉터리다. 스크립트는 `uv run --python 3.12`로 실행한다. 출력 폴더는 사용자가 정한 곳, 없으면 `slate-output/<작업명>/`이고 렌더 전에 미리 만든다(없으면 인코더가 `BrokenPipeError`로 끝난다).

1. **장면 표.** akbun-presentation SKILL.md와 philosophy.md(persona가 있으면 그 `references/philosophy.md` 하나)를 읽고, 대본의 문장 경계에서 장면을 나눈다. 장면마다 id, 종류, 주장 한 문장, 화면 요소, 요소별 신호 단어·녹음 전 시각·녹음 후 시각, 길이, 숫자의 조건과 "가정"·"확인 필요" 표시를 적는다. 사용자에게 먼저 보여 주고, 고칠 곳이 없다고 하면 다음으로 간다.
2. **SVG 포즈.** `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" font-family="'Pretendard', sans-serif">`로 시작한다. `width`·`height`·배경 사각형·`filter`·`<image>`는 넣지 않는다. 포즈가 여러 장이면 공통 부분을 한 번만 정의하는 작은 생성 스크립트를 출력 폴더에 두고, 발표 규칙대로 기존 도형의 자리·크기는 포즈 사이에 똑같게 한다.
3. **spec.json.** `size`·`fps`·`drawings_per_second`·`background`·`grain`은 `style.json`의 `canvas` 값이다. 놓을 Resolve 타임라인 fps가 다르면 `fps`와 `drawings_per_second`를 그 값으로 같이 바꾼다.
4. **렌더.**

    ```bash
    uv run --python 3.12 <doodle>/scripts/render_doodle.py slate-output/<작업명>/spec.json slate-output/<작업명>/out.mp4 --stills slate-output/<작업명>/stills
    ```

5. **검사.** 숫자 검사가 `ok`를 낼 때까지 고친다. 색·선 굵기·점선·직각·노랑 채움 개수(맨 바깥 요소 기준이라 포즈 전체를 `<g>` 하나로 감싸지 않는다)·글꼴·글자 크기·글머리 기호·`data-draw` 길이와 대상·`data-write` 없음·빌드 길이·동시 빌드·끝 여유·카메라 없음·배경 사각형 없음·자막 자리 비움을 본다.

    ```bash
    uv run --python 3.12 <skill>/scripts/check_slate.py slate-output/<작업명>/spec.json --stills slate-output/<작업명>/stills
    ```

    그다음 스틸을 한 장으로 붙여 한 번만 본다(`tile`은 [code-window-lilac 검수 표](../akbun-draw-code-window-lilac/SKILL.md#5-검수)대로). 숫자로 못 보는 것만 확인한다: 발표의 "완료 전 확인" 중 화면 항목(다이어그램 영역, 화살표가 라벨·박스를 가로지르지 않음, 이전 강조가 남지 않음), 글자 잘림·겹침, 얼굴이 없음.
6. **녹음 뒤.** 사용자가 녹음 파일이나 단어 시각을 주면 신호 단어 시각으로 시작 시각만 옮기고(빌드 길이는 그대로), 다시 렌더하고 `check_slate.py --after-recording`으로 검사한다. Resolve에 MP4로 놓아 달라고 하면 [motion-doodle의 Resolve 배치](../akbun-draw-motion-doodle/SKILL.md#resolve-배치)를 따르고, Resolve 안에서 글자·등장 시점을 고치고 싶어 하면 [akbun-davinciresolve-explainer-slate](../../../akbun-editvideo/skills/akbun-davinciresolve-explainer-slate/SKILL.md)로 옮긴다. 자막은 [akbun-davinciresolve-make-caption](../../../akbun-editvideo/skills/akbun-davinciresolve-make-caption/SKILL.md)으로 넣는다.
7. **완료 보고.** 출력 경로, 장면 표, 렌더 프레임 수(장면 길이 합 × fps), `check_slate.py` 출력, 시트에서 본 것을 적는다. 확인하지 않은 항목은 "확인하지 않음"으로 적는다.

## 하지 말 것

- 사용자 대본을 고쳐 쓰거나 화면에 문장째 옮기지 않는다.
- 자료에 없는 수치·장애·인과를 사실처럼 그리지 않는다.
- akbun-persona-akbun의 내용(경험, 사적인 이야기)을 화면·장면 표·저장소에 옮기지 않는다.
- 발표 팔레트 밖의 색, 그라데이션, 그림자, 반투명, 둥근 카드, 이모지, akbun-draw-icon-line 밖의 아이콘을 쓰지 않는다.
- 렌더 스크립트를 거치지 않고 정지 그림을 이어 붙이지 않는다.
