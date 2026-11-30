---
name: akbun-draw-recap-nuri
disable-model-invocation: true
description: >
  글·스크린샷·표·숫자 자료를 흰 바탕 위 하늘색 둥근 띠 머리줄, 남색 번호 원, 미색 노랑 말풍선·팁 상자,
  옅은 칸 줄무늬 표와 작은 플랫 아이콘으로 정리하는 밝은 요약 카드 그림체의 이미지 생성 프롬프트를 만든다.
  글자는 폰트 없이 이미지 모델이 굵은 둥근 고딕 획으로 직접 쓴다. 무엇을 몇 개 어디에 둘지는 내용이 정한다.
  Trigger on: "nuri 요약 카드로", "이 글 요약 카드 이미지로", "recap card", or a request to turn a post,
  screenshot, or table into a light summary-card image in this style.
---

# akbun-draw-recap-nuri

자료 하나(글·스크린샷·표·수치)를 **한 장에서 훑어 읽는 요약 카드**로 바꾸는 그림체다. 이 skill은 색·글자 획·부품 모양·질감만 고정한다. 카드 비율, 부품 종류와 개수, 순서, 배치는 입력 내용이 정한다.

## 출력

- 기본 결과물은 영어 프롬프트 한 장당 `text` 코드 블록 하나다. 그림 속 글자는 한국어 원문 그대로 프롬프트에 넣는다.
- 이미지는 사용자가 쓰는 이미지 생성 도구에 프롬프트 전문을 그대로 넣어 만든다.
- 내용이 한 장에 안 들어가면 주제 단위로 나눠 장마다 프롬프트를 따로 쓰고, 모든 장에 같은 스타일 블록을 쓴다.

## 내용 고르기

1. 자료에서 독자가 가져가야 할 사실을 뽑는다. 수치·항목이 3개 이상 나란히 있으면 표, 인용·원문 문구는 말풍선, 서술은 짧은 불릿, 결론은 팁 상자 후보다.
2. 부품은 내용에 있는 것만 쓴다. 표가 없는 자료에 표를 만들지 않고, 결론이 없으면 팁 상자를 쓰지 않는다.
3. 원본 스크린샷을 카드에 넣을 때는 사용자가 준 이미지를 편집 입력으로 함께 넣고 "그대로 붙인 사진 조각"으로 지시한다. 사람 얼굴이 보이면 넣지 않는다.

## 스타일 표

색은 참고 자료 픽셀을 뽑아 정한 값이다. 면적 비율은 카드 전체 픽셀 대비이며 눈대중 범위다.

| 역할 | 값 | 쓰는 곳 |
|---|---|---|
| 바탕 | `#FFFFFF` | 카드 전체. 면적 55% 이상 |
| 진한 글자 | `#0C1B2F` (남색에 가까운 검정) | 제목·머리줄 글자·표의 강조 행 |
| 본문 글자 | `#1A1A1A` | 불릿·표 칸 |
| 번호 원 | `#1E3B62` 채움 + 흰 숫자 | 머리줄 앞 순번 |
| 머리줄 띠 | `#D8E5F4` | 구역 제목 띠 |
| 표 머리 행 | `#BCD7F3` | 표 첫 행 |
| 표 선 | `#B4BBC6` 1px | 표 칸 선, 카드 외곽선 |
| 표 합계 행 | `#E3F2DE` (옅은 초록) | 합계·소계 행 하나 |
| 표 최종 행 | `#D4EBFD` (옅은 하늘) | 최종 결과 행 하나 |
| 부제 알약 | `#C4E3FB` | 제목 아래 한 줄 부제 바탕 |
| 말풍선·팁 상자 | `#FDF2CF` (미색 노랑) | 인용 말풍선, 결론 상자 |
| 불릿 점 | `#3A81DB` | 동그란 불릿 |
| 아이콘 강조 | `#F2B632` 노랑, `#3A81DB` 파랑, `#E8742A` 주황, `#54A236` 초록, `#8A8F99` 회색 | 표 행 앞 작은 아이콘 |

- 강조는 면 색(옅은 바탕)으로 하고 글자 색을 바꾸지 않는다. 채도 높은 색은 아이콘과 번호 원, 불릿 점에만 쓴다.
- 합계·최종 행 색은 표 하나에 각각 한 번만 쓴다.

## 부품 모양

- **머리줄 띠**: 모서리 반지름이 띠 높이의 약 50%인 알약 모양 하늘색 띠. 앞에 남색 꽉 찬 원과 흰 숫자, 이어서 굵은 남색 제목, 필요하면 같은 줄에 가는 괄호 보충 설명.
- **말풍선**: 미색 노랑 둥근 사각형(반지름은 짧은 변의 약 15%)에 아래쪽 작은 삼각 꼬리 하나. 안의 글자는 굵고 큰 가운데 정렬, 앞뒤 큰따옴표 포함.
- **표**: 외곽 모서리만 살짝 둥근 사각형, 칸 선은 가는 회색 실선. 머리 행은 하늘색 바탕 굵은 글자 가운데 정렬. 숫자 열은 오른쪽 정렬. 행 앞에는 그 항목 뜻을 나타내는 단색 플랫 아이콘 하나씩. 행마다 아이콘 색을 아이콘 강조 색에서 돌려 쓴다.
- **불릿 목록**: 흰 둥근 사각 판 위, 파란 꽉 찬 원 점 + 한두 줄 문장. 줄이 넘어가면 두 번째 줄은 글자 시작에 맞춘다.
- **팁 상자**: 미색 노랑 둥근 사각형 왼쪽에 노란 전구 아이콘과 짧은 세로 구분선, 오른쪽에 굵은 결론 1~2줄.
- **사진 조각**: 둥근 모서리(반지름 약 16px 상당)로 자른 원본 이미지, 테두리·그림자 없음.
- **제목 장식**: 제목 끝에 노란 짧은 획 3개로 된 반짝임 표시는 선택. 그 밖의 장식 아이콘은 쓰지 않는다.
- **각주**: 카드 오른쪽 아래 작은 회색 글자 한 줄(출처·계산 기준 같은 단서). 단서가 없으면 쓰지 않는다.

## 글자 획

폰트 이름을 쓰지 않는다. 글자는 이미지 모델이 그림의 일부로 직접 쓴다.

- 제목: 아주 굵고 획 굵기가 고른 산세리프 획, 획 끝이 둥글다. 자간은 좁게, 진한 남색.
- 머리줄·표 머리·강조 행: 굵은 같은 계열 획.
- 본문·불릿: 보통 굵기 같은 계열 획, 획 끝이 둥글다.
- 프롬프트에는 늘 "주어진 글자를 철자 그대로, 다른 글자 없이"를 넣는다. 한 덩어리 글자는 한국어 30자 이내로 줄인다. 한글이 틀리면 같은 프롬프트로 다시 생성하고, 계속 틀리면 문구를 줄인다.

## 질감

평면 디지털 인포그래픽. 그라데이션·종이 질감·노이즈 없음. 그림자는 띠·상자 아래 아주 옅은 것만 허용하고, 없어도 된다.

## 프롬프트 틀

`[...]` 자리는 입력 내용으로 채우고, 쓰지 않는 부품 줄은 지운다. 배치 문장은 내용에 맞게 새로 쓴다.

```text
Create a clean, flat digital summary-card infographic, aspect ratio [ratio], on a pure white background.

CONTENT (render exactly these strings, spelled exactly as given, and no other text)
- Title: "[title]"
- Subtitle in a pale blue pill: "[subtitle]"
- Numbered section header [n]: "[header]" [optional thin bracket note: "(...)"]
- Quote speech bubble: "“[quote]”"
- Table with columns "[col1]" | "[col2]" | ... and rows: [row label + values, ...]; total row: [...]; final row: [...]
- Bullet list: "[bullet 1]", "[bullet 2]", ...
- Tip box conclusion: "[one or two lines]"
- Footnote at bottom right: "[note]"
- Photo fragment: the attached image, cropped with rounded corners, unchanged

ARRANGEMENT
[Describe the order and placement that fits this content.]

STYLE
White card. Section headers sit on pill-shaped pale blue (#D8E5F4) bands, each led by a solid navy
(#1E3B62) circle with a white number, followed by a bold navy-black (#0C1B2F) heading. Quote bubbles
and the tip box are soft cream-yellow (#FDF2CF) rounded rectangles; the bubble has one small
triangular tail, the tip box has a yellow light-bulb icon and a short thin vertical divider before
the text. Tables have thin gray (#B4BBC6) grid lines, a pale blue (#BCD7F3) header row with bold
centered labels, right-aligned numbers, one small flat single-color icon before each row label
(yellow #F2B632, blue #3A81DB, orange #E8742A, green #54A236, gray #8A8F99), a pale green (#E3F2DE)
total row and a pale sky (#D4EBFD) final row, both in bold. Bullets are solid blue (#3A81DB) dots on a
white rounded panel with a thin gray outline. Emphasis comes from pale fill colors, not from colored
text. Flat vector look, no gradients, no texture, at most a very faint soft shadow under bands and boxes.

LETTERING
All lettering is drawn as part of the image, not typeset: very bold, even-width sans strokes with
rounded stroke ends and tight spacing for the title; the same stroke family in bold for headers and
table headers, regular weight for body text. Navy-black for headings, near-black (#1A1A1A) for body.

DO NOT
No extra text, no misspelled or invented characters, no logos or brand icons, no people's faces,
no decorative illustrations, no gradients, no paper texture, no dark background.
```

## 완료 전 확인

- 그림 속 글자가 프롬프트에 정확한 문자열로 모두 있고, "다른 글자 없이"가 들어 있는가?
- 내용에 없는 부품(빈 표, 근거 없는 결론 상자)을 만들지 않았는가?
- 배치 문장을 이 문서의 예시가 아니라 이번 내용에 맞춰 썼는가?
- 합계·최종 행 색을 표마다 한 번씩만 썼고, 강조를 글자 색이 아닌 면 색으로 했는가?
- 폰트 이름, 로고·브랜드 아이콘, 사람 얼굴이 프롬프트에 없는가?
- 알려진 서비스·캐릭터의 화면과 닮지 않았는가?
