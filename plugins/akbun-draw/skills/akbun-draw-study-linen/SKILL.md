---
name: akbun-draw-study-linen
description: 공부한 내용을 사용자가 쓴 대본에 맞춰 설명 영상 화면으로 만드는 모션그래픽 스타일 linen. 따뜻한 크림색 종이 위 얇은 검정 선 아이콘·문서 카드·막대그래프·타임라인을 그리고, 지금 말하는 대상 하나만 보라로 칠하며, 지난 내용은 지우지 않고 회색으로 낮춘다. 요소는 매끄럽게 나타나고 선이 그려지고 도형이 커지거나 옮겨 간다. 목소리는 사용자가 나중에 녹음하고, 모델은 장면 SVG와 시간 속성만 쓰며 akbun-draw-motion-doodle의 render_doodle.py가 MP4를, check_linen.py가 숫자 검사를 맡는다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-draw-study-linen

## 목적과 경계

사용자가 공부한 자료와 직접 쓴 대본을 받아, 그 대본을 읽을 때 뒤에 깔 화면을 만든다. 결과물은 소리 없는 MP4(또는 투명 MOV)와 장면 표다. 목소리는 사용자가 나중에 녹음하고, 녹음 뒤 시각을 다시 맞춘다.

- 대본은 사용자가 쓴다. 대본이 없으면 대신 쓰지 않고 장면 표만 만들어 장면마다 "말할 것" 메모 한 줄을 둔다.
- 화면을 어떻게 짤지(무엇을 몇 개, 어디에)는 정하지 않는다. 장면마다 대본에 맞춰 정하고, 아래 스타일만 지킨다. 화면 설계 원칙은 [references/philosophy.md](references/philosophy.md).
- 발표 덱(.pptx)은 [akbun-presentation](../../../akbun-presentation/skills/akbun-presentation/SKILL.md)의 범위다. 다른 skill이 이 스타일의 영상 장면이 필요하면 이 문서를 링크한다.
- 사람 얼굴·손·실사 인물, 실제 제품 로고는 그리지 않는다.

## 문서 지도

| 정할 것 | 볼 곳 |
|---|---|
| 색 값, 선 굵기, 점선, 글자 크기 범위, 모션 길이, 자막 자리, 화면 쓰기 | [references/style.json](references/style.json). 검사 스크립트도 이 파일을 읽는다 |
| 장면을 나누고 무엇을 보여 줄지 | [references/philosophy.md](references/philosophy.md) |
| 녹음 전후 시각 계산 | [code-window-lilac의 "녹음 전후 시각 맞추기"](../akbun-draw-code-window-lilac/SKILL.md#녹음-전후-시각-맞추기)를 그대로 따른다 |
| 렌더러와 시간 속성 | [akbun-draw-motion-doodle](../akbun-draw-motion-doodle/SKILL.md)의 `scripts/render_doodle.py` 머리 주석 |
| 예시 | [references/example/](references/example/) — 스타일 확인용. 좌표·문구를 그대로 쓰지 않는다 |

## 스타일

캔버스는 1920×1080 고정이다(`style.json`의 `canvas`). 좌표·크기 숫자는 모두 이 캔버스의 px다.

### 색의 쓰임

hex 값은 `style.json`의 `colors`에 있다. 그 밖의 색은 쓰지 않는다.

| 이름 | 쓰임 |
|---|---|
| PAPER | 배경. spec `background`와 `grain`으로만 넣고 SVG에 배경 사각형을 그리지 않는다 |
| CARD | 문서 카드·아이콘 안쪽 채움 |
| INK | 선, 본문 글자, 비교 대상 막대 |
| SUB | 보조 라벨, 단위, 출처 줄 |
| GHOST | 지난 내용·비활성 요소, 문서 속 글줄 막대, 표의 안쪽 선 |
| TAUPE | 사물 아이콘의 한 면 채움. 아이콘 하나에 한 면만 |
| VIOLET | 지금 말하는 대상: 핵심 숫자, 초점 선·테두리·글자 |
| VIOLET_TINT | 초점 영역 채움(원·범위·막대 뒤) |
| VIOLET_BAND | 글자 뒤 밑칠(문서 카드에서 짚는 구절) |
| LIME | 인용 문서 속 원문 형광펜. 문서 카드 안에서만 |
| WHITE | 사물 아이콘의 밝은 면 |

- 그라데이션, 그림자, 흐림, 테두리 광, 사진, 3D를 쓰지 않는다. 면은 평면 단색이다.
- 보라 계열(VIOLET·VIOLET_TINT·VIOLET_BAND)은 한 포즈에서 대상 하나에만 쓴다(철학 4). 그 대상의 라벨·숫자와 그 대상을 가리키는 화살표는 같은 대상으로 센다.
- GHOST는 말이 끝나 다시 쓰지 않을 내용이다. 앞으로도 기대어 설명할 틀(축, 표, 격자, 앞 단계 상자)은 INK로 둔다.

### 선과 모양

- 선 굵기는 `stroke_widths`(2, 2.5, 3, 4px) 중에서 고른다. 기본 윤곽 2.5, 표 안쪽 선·작은 아이콘 2, 체크·엑스 3, 초점 막대 축 4.
- 선 끝과 꺾임은 둥글게(`stroke-linecap="round"`, `stroke-linejoin="round"`). 선은 자로 그은 직선이고 흔들지 않는다.
- 사각형 모서리는 0~8px. 문서 카드는 0px.
- 점선은 `6 6`(자리표시·가정·아직 모르는 것), `2 8`(보조 연결선) 둘만 쓴다. `stroke-dasharray`는 그 `<path>`에 직접 둔다.

| 부품 | 모양 |
|---|---|
| 선 아이콘 | 원·둥근 사각형·직선 몇 개로 끝낸다. INK 2.5 윤곽, 안은 CARD나 비움, 한 면만 TAUPE 허용 |
| 사람 | 원 머리 + 아래가 열린 둥근 U자 어깨. 얼굴·손·옷 세부 없음 |
| 상자 | 키·항목·단계처럼 이름 붙은 것. CARD 채움, INK 2.5 테두리(초점이면 VIOLET), 모서리 6px, 안 글자는 라벨 크기 |
| 문서 카드 | CARD 채움, INK 2px 테두리, 모서리 0. 글줄은 높이 8px 둥근 끝 GHOST 막대, 실제 인용은 SUB 20~22px 글자. 짚는 구절은 VIOLET_BAND 밑칠, 원문 형광펜은 LIME. 출처는 카드 아래 SUB 18px 한 줄 |
| 숫자 | 초점이면 VIOLET, 아니면 INK. 굵기 700, 48~96px. 단위는 바로 뒤 `<tspan>`으로 SUB 굵기 500, 숫자 크기 × 0.45를 반올림한 정수 px(22~43px) |
| 막대그래프 | 가로·세로 모두 된다. 막대 두께 24~32px, 모서리 0. 초점 VIOLET, 비교 INK, 나머지 GHOST. 기준선 INK 2px. 값 라벨은 막대 끝 바로 뒤 |
| 꺾은선 | 축 INK 2px, 선 VIOLET 3px, 점 반지름 6px |
| 타임라인 | 축 INK 2px, 눈금 12px, 점 반지름 6px INK. 초점 시점만 VIOLET 점과 VIOLET 라벨 |
| 집합·범위 | 원이나 둥근 사각형 INK 2.5 윤곽. 초점이면 VIOLET_TINT 채움 + VIOLET 윤곽 |
| 자리표시 | 점선 `6 6` GHOST 윤곽, 가운데 VIOLET 물음표 |
| 번호 태그 | 40×40 사각형, CARD 채움, VIOLET 2.5 테두리, 가운데 VIOLET 숫자 24px 굵기 600 |
| 화살표 | 선 INK 2.5(초점 흐름이면 VIOLET), 머리는 날개 길이 14px, 몸통과 30°인 열린 V. 몸통과 머리를 한 `<path>`로 이어 쓴다(몸통 → 끝점 → 날개 하나, 다시 `M` 날개 다른 하나 → 끝점). 채운 삼각형 머리는 쓰지 않는다 |
| 체크·엑스 | 24px, 3px. 맞음 INK 체크, 틀림·막힘 INK 엑스 |
| 격자·표 | 바깥 INK 2px, 안쪽 GHOST 2px |

### 글자

- 모든 `<text>`는 `font-family="'Pretendard', sans-serif"`(SIL OFL). 루트 `<svg>`에 한 번 두면 된다. 렌더 전에 `render_doodle.py --fonts "Pretendard"`가 `ok`인지 본다. `missing`이면 렌더하지 말고 사용자에게 설치를 묻는다(공식 배포처 github.com/orioncactus/pretendard 릴리스).
- 크기는 `font_sizes` 범위 안: 큰 문장 56~72px 굵기 700 INK, 숫자 48~96px, 숫자 단위 22~43px, 라벨 26~34px 굵기 500~600 INK(초점이면 VIOLET, 지난 것은 GHOST), 작은 글자 18~22px SUB. `font-size`에는 숫자만 쓴다(`px` 없이).
- 큰 문장은 없어도 된다. 쓰면 장면당 하나다. 라벨은 12자, 큰 문장은 20자 이내(공백 포함 글자 수).
- 대본에 나오는 용어(예: 긴 영어 상태 이름) 하나는 글자 수 제한을 넘어도 된다.
- 1,000개처럼 많은 수는 줄인 견본(예: 20개)으로 그리고, 라벨에 실제 수를 쓴다.
- "가정" 표시(철학 2)는 대본·자료에 없는 수치에 붙인다. 칸 번호·항목 이름처럼 설명용 이름에는 붙이지 않는다. 대본에서 계산해 낸 값(예: "두 배씩"에서 나온 80)도 화면에 그리면 "가정"이다.
- 그림·글자 전체는 y 900 위에 둔다. y 900 아래는 녹음 뒤 넣을 자막 자리다.
- 장면의 마지막 포즈에서 그림 묶음(배경색이 아닌 픽셀 전체의 경계 상자)은 화면을 넉넉히 쓴다: 중심이 x 640~1280, y 250~650 안이고, 폭 960px 이상이거나 높이 480px 이상. 장면 첫 포즈처럼 쌓는 중인 포즈는 작아도 된다. 무엇을 어디에 둘지는 정하지 않는다.

### 모션

spec은 `style.json`의 `canvas`(30fps, `drawings_per_second` 30)를 쓴다. 매끄러운 움직임이다.

| 움직임 | 방식 | 길이 |
|---|---|---|
| 요소 등장(기본) | `data-fade`. 아이콘·라벨처럼 함께 나오는 것은 한 `<g data-fade>`로 감싼다 | 0.25초(0.2~0.35) |
| 선·화살표·축·곡선 | `data-draw`. `<path>`에만 건다(`<line>`·`<rect>`·`<g>`는 렌더러가 못 그린다). 흐름의 시작에서 끝으로 그려진다 | path 전체 길이(px, 하위 경로 합) ÷ 1200초, 0.3초 미만이면 0.3초. 소수 둘째 자리 반올림, 검사 허용 ±0.05초 |
| 커지기·옮기기 | `data-move` | 0.6초(0.5~0.9) |
| 복제해 옮기기 | 같은 요소를 하나 더 두고 `data-show`(t0) + `data-move` | 0.6초 |
| 초점 켜기·낮추기·엑스 표시 | 포즈 교체(즉시), 또는 바뀐 색의 사본을 위에 `data-fade` | 즉시 또는 0.2초 |
| 사라짐 | 그 요소가 없는 포즈로 교체 | 즉시 |

- 시간 속성이 없는 요소는 그 포즈가 시작될 때부터 보인다. 장면 첫 포즈의 고정 요소(축, 틀)는 그렇게 두거나 0초부터 `data-draw`·`data-fade`로 그려도 된다.
- 요소·포즈 교체 시각은 신호 단어 시작 0.1초 전이다(첫 포즈는 0). 포즈를 바꿀 때 이미 끝난 빌드 요소는 같은 시간 속성을 그대로 다시 적는다. 시각이 장면 기준이라 끝난 모습으로 보인다.
- **빌드**는 시간이 걸리는 등장(`data-fade`, `data-draw`, `data-move`)이다. 빌드 그룹 안의 빌드(그룹 안의 `data-draw` 포함)는 그룹 하나로 센다. 동시에 진행 중인 빌드는 둘까지다. 셋이 겹치면 늦게 나와도 되는 쪽을 앞 빌드가 끝난 뒤로 민다.
- 마지막 빌드는 장면 끝 1.0초 전까지 끝낸다. 녹음 맞춤 뒤 신호 단어 때문에 밀리면 0.5초까지 허용한다(검사에 `--after-recording`).
- 카메라(확대·이동)는 쓰지 않는다. 화면은 고정이다. 장면 전환은 하드 컷, 장면 하나는 25초 이하다.
- 숫자가 올라가는 카운터, 튀는 탄성 움직임, 글자가 한 글자씩 써지는 효과(`data-write`)는 쓰지 않는다.

## 작업 흐름

`<skill>`은 이 디렉터리, `<doodle>`은 [akbun-draw-motion-doodle](../akbun-draw-motion-doodle/SKILL.md) 디렉터리. 스크립트는 `uv run --python 3.12`로 실행한다. 출력 폴더는 사용자가 정한 곳, 없으면 `linen-output/<작업명>/`이고 렌더 전에 미리 만든다(없으면 인코더가 `BrokenPipeError`로 끝난다).

1. **장면 표.** 장면은 대본의 문장 경계에서 나눈다. 장면마다 id, 주장 한 문장, 보여 줄 것(부품), 요소별 신호 단어·녹음 전 시각·녹음 후 시각, 길이를 적는다. 시각은 위 "문서 지도"의 녹음 전후 규칙으로 계산한다. 사용자에게 먼저 보여 주고, 고칠 곳이 없다고 하면 다음으로 간다.
2. **SVG 포즈.** `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" font-family="'Pretendard', sans-serif">`로 시작한다. `width`·`height`·배경 사각형·`filter`·`<image>`는 넣지 않는다. 포즈가 여러 장이거나 장면끼리 그림을 이어 쓰면 공통 부분을 한 번만 정의하는 작은 생성 스크립트를 출력 폴더에 두고, 바뀌지 않는 좌표는 포즈 사이에 똑같게 한다.
3. **spec.json.** `size`·`fps`·`drawings_per_second`·`background`·`grain`은 `style.json`의 `canvas` 값을 그대로 쓴다. `fps`는 놓을 Resolve 타임라인 fps와 같아야 하며, 다르면 그 fps로 바꾸고 `drawings_per_second`도 같게 한다.
4. **렌더.** MP4가 기본, 다른 영상 위에 겹칠 때만 사용자에게 물어 MOV로 렌더한다.

    ```bash
    uv run --python 3.12 <doodle>/scripts/render_doodle.py linen-output/<작업명>/spec.json linen-output/<작업명>/out.mp4 --stills linen-output/<작업명>/stills
    ```

5. **검사.** 숫자 검사가 `ok`를 낼 때까지 고친다. 색·선 굵기·점선·모서리·글꼴·글자 크기·`data-draw` 길이와 대상·`data-write` 없음·빌드 길이·동시 빌드·끝 여유·카메라 없음·배경 사각형 없음·자막 자리 비움·마지막 포즈의 화면 쓰기를 본다.

    ```bash
    uv run --python 3.12 <skill>/scripts/check_linen.py linen-output/<작업명>/spec.json --stills linen-output/<작업명>/stills
    ```

    그다음 스틸을 한 장으로 붙여 한 번만 본다(`tile`은 [code-window-lilac 검수 표](../akbun-draw-code-window-lilac/SKILL.md#5-검수)대로 스틸 수에 맞춘다). 숫자로 못 보는 것만 확인한다: 보라가 대상 하나에만 있는가, 글자가 잘리거나 겹치지 않는가, 로고·얼굴이 없는가.

6. **녹음 뒤.** 사용자가 녹음 파일이나 단어 시각을 주면 신호 단어 시각으로 시작 시각만 옮기고(빌드 길이는 그대로), 다시 렌더하고 `check_linen.py --after-recording`으로 검사한다. Resolve에 놓아 달라고 하면 [motion-doodle의 Resolve 배치](../akbun-draw-motion-doodle/SKILL.md#resolve-배치)를 따른다. 자막은 [akbun-davinciresolve-make-caption](../../../akbun-editvideo/skills/akbun-davinciresolve-make-caption/SKILL.md)으로 넣는다.
7. **완료 보고.** 출력 경로, 장면 표, 렌더 프레임 수(장면 길이 합 × fps), `check_linen.py` 출력, 시트에서 본 것을 적는다. 확인하지 않은 항목은 "확인하지 않음"으로 적는다.

## 하지 말 것

- 사용자 대본을 고쳐 쓰거나 화면에 문장째 옮기지 않는다.
- 자료에 없는 수치·사건을 사실처럼 그리지 않는다.
- 렌더 스크립트를 거치지 않고 정지 그림을 이어 붙이지 않는다.
