# 아이콘 시트 프롬프트

새 아이콘은 여섯 개씩 한 장의 3×2 시트로 그린다. 한 장에 같이 그려야 선 굵기와 크기가 맞는다. 아래 공통 블록을 그대로 두고, 칸 설명 여섯 줄만 바꾼다. 칸 설명은 무엇을 그릴지(부품과 모양)만 쓰고, 그 대상의 상표·로고·실제 제품 모양을 쓰지 않는다.

공통 블록과 칸 설명을 이어 붙인 프롬프트 전문이다.

```text
A 3 by 2 grid of six simple flat line icons on a pure white background, for technical explainer videos. One icon per cell, all cells the same size, icons centered in their cells with wide white margins, cells separated only by white space (no grid lines, no borders, no frames).

Style for every icon: black line art only, one uniform medium-thick stroke width everywhere, rounded stroke ends and rounded joins, no fills except small solid black dots, no shading, no gradients, no shadows, no 3D, no perspective, front view, geometric and minimal, readable when shown small. Exactly the same stroke weight and visual size in every cell.

Top row, left to right:
1. <이름>: <부품과 모양 한 문장>
2. <이름>: <부품과 모양 한 문장>
3. <이름>: <부품과 모양 한 문장>

Bottom row, left to right:
4. <이름>: <부품과 모양 한 문장>
5. <이름>: <부품과 모양 한 문장>
6. <이름>: <부품과 모양 한 문장>

No text, no letters, no numbers, no logos anywhere in the image.
```

- 시트는 가로 3:2로 받는다. 칸이 여섯 개보다 적으면 남는 칸 설명을 지우고 `3 by 2`·`six`를 개수에 맞춘 격자(예: `2 by 1`, `two`)로 바꾼다.
- 기존 아이콘과 나란히 쓸 아이콘은 같은 공통 블록으로 그려야 굵기가 맞는다. 공통 블록을 고치면 기존 아이콘도 다시 그린다.
