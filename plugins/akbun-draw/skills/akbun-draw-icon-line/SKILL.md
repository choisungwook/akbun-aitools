---
name: akbun-draw-icon-line
description: 설명 영상·발표에서 상자 대신 쓰는 단색 선 아이콘 라이브러리 line. client·server·database·cache·load-balancer·message-queue·container·node·user·document·lock·clock을 굵기가 고른 둥근 선 그림 SVG(viewBox 100, 채움 하나)로 두고, 장면 SVG에는 팔레트 색으로 바꿔 붙인다. 없는 아이콘은 Claude가 시트 프롬프트를 쓰고 사용자가 지정한 이미지 생성 도구로 그린 뒤 icon_vector.py로 잘라 SVG로 바꿔 추가한다. 다른 akbun-draw·발표 skill이 아이콘을 쓸 때 참조한다.
---

# akbun-draw-icon-line

## 목적

설명 화면에서 대상(클라이언트, 캐시, DB …)을 글자 상자 대신 한눈에 알아보는 아이콘으로 그린다. 아이콘은 벡터라 크기를 바꿔도 깨지지 않고 한 개가 2~4KB다. 색이 없는 선 그림이라 쓰는 skill의 팔레트 색 하나로 칠한다.

## 문서 지도

| 정할 것 | 볼 곳 |
|---|---|
| 있는 아이콘과 뜻 | [references/icons.jsonl](references/icons.jsonl). `name`이 `icons/<name>.svg` 파일 이름이다 |
| 새 아이콘 시트 프롬프트 | [references/prompt.md](references/prompt.md) |
| 시트 → SVG, 장면에 붙이기, 목록 대조 | [scripts/icon_vector.py](scripts/icon_vector.py) |

## 장면에 붙이기

`<skill>`은 이 디렉터리다. 스크립트는 `uv run --python 3.12`로 실행한다.

캐시 아이콘을 (820, 300)에 한 변 160px, 노랑으로 붙이는 `<g>` 조각을 출력하는 명령이다.

```bash
uv run --python 3.12 <skill>/scripts/icon_vector.py use cache 820 300 160 "#FFC000"
```

- 출력은 `<g transform="translate(x y) scale(k)"><path fill="<색>" …/></g>` 하나다. 장면 SVG에 그대로 넣고, 시간 속성은 이 `<g>`에 건다.
- 크기는 한 변 px다. 아이콘 그림은 정사각형 칸 안에 여백 8%를 두고 들어 있으므로 실제 선 그림은 크기의 84%다.
- 아이콘 아래에 쓰는 skill의 라벨 글자로 이름을 붙인다. 아이콘만으로 뜻을 맡기지 않는다.
- 아이콘 안 선을 따로 칠하거나 일부만 강조하지 않는다. 강조는 아이콘 전체 색을 바꾼다.

## 새 아이콘 만들기

`icons.jsonl`에 맞는 아이콘이 없을 때만 만든다. 비슷한 아이콘이 있으면 그것을 쓰고 라벨로 구분한다.

1. 필요한 아이콘을 여섯 개까지 모아 [references/prompt.md](references/prompt.md)의 공통 블록에 칸 설명을 붙인 프롬프트 파일(`<작업 폴더>/sheet.txt`)을 만든다.
2. 사용자가 지정한 이미지 생성 도구에 그 파일의 전문을 그대로 넣어 가로 3:2 PNG 한 장을 받는다. 도구를 지정받지 못했으면 묻는다.
3. 시트를 칸마다 잘라 SVG로 바꾼다. 이름 순서는 위 줄 왼쪽부터다.

    ```bash
    uv run --python 3.12 <skill>/scripts/icon_vector.py trace <작업 폴더>/sheet.png 3x2 name1,name2,name3,name4,name5,name6 <skill>/icons/
    ```

4. `icons.jsonl`에 한 줄씩 더하고(`name`, `means`, `keywords`), `icon_vector.py check`가 `ok`인지 본다.
5. 새 아이콘을 흰·어두운 배경에 64px·200px로 렌더한 시트를 한 번 본다(`icon_vector.py preview name1,name2,... <작업 폴더>/preview.png`). 선이 끊기거나 칸 경계에 잘리거나 다른 아이콘과 굵기가 다르면 같은 프롬프트로 다시 그린다.

## 하지 말 것

- 상표·로고·실제 제품 모양을 아이콘으로 만들지 않는다.
- 글자·숫자가 들어간 아이콘을 쓰지 않는다. 글자는 쓰는 skill이 라벨로 단다.
- PNG를 장면에 `<image>`로 넣지 않는다. SVG 경로로만 쓴다.
