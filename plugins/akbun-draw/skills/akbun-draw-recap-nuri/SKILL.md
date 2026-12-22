---
name: akbun-draw-recap-nuri
disable-model-invocation: true
description: >
  글·스크린샷·표·숫자 자료를 거부감 없이 끝까지 읽히는 밝은 요약 카드 이미지로 만드는 프롬프트를 쓴다.
  번호 구역을 쌓고 글자 크기 단계와 고른 여백으로 훑어 읽게 하며, 흰 바탕 위 옅은 면으로만 강조한다.
  색 가족 4개와 모양 세트 3개에서 카드마다 하나씩 골라 변주한다. 글자는 폰트 없이 이미지 모델이 직접 쓴다.
  Trigger on: "nuri 요약 카드로", "이 글 요약 카드 이미지로", "recap card", or a request to turn a post,
  screenshot, or table into a light summary-card image in this style.
---

# akbun-draw-recap-nuri

자료 하나(글·스크린샷·표·수치)를 **정리 잘된 문서 한 장처럼 편하게 읽히는 요약 카드**로 바꾼다. 크게 외치는 포스터가 아니다. 읽기 편하게 하는 레이아웃(크기·간격·정렬)과 강조 방식은 모든 카드에서 같고, 색과 부품 모양은 카드마다 선택지에서 고른다. 구역의 주제·순서·부품 종류는 입력 내용이 정한다.

## 출력

- 카드 한 장마다 영어 프롬프트 `text` 코드 블록 하나. 그림 속 글자는 번역하지 않고 한국어로 줄여 쓰며, 인용문·수치·고유명사는 원문 그대로 둔다.
- 사용자가 이미지를 요청했으면 사용자가 쓰는 이미지 생성 도구에 프롬프트 전문을 그대로 넣어 만들고, 사용자가 정한 곳, 없으면 작업 디렉터리 아래 `recap-output/<작업명>/01.png`부터 저장한다. 프롬프트만 요청했으면 코드 블록까지만 낸다.
- 비율은 사용자가 정한 값을 쓰고, 없으면 그림 속 글자 합(공백·구역 번호·표 머리·따옴표까지 CONTENT의 표시 글자 전부)으로 정한다. 250자 이상이면 세로 5:7, 150자 이상 250자 미만이면 4:5, 150자 미만이면 1:1이다. 450자를 넘거나 구역이 4개를 넘으면 장을 나누고(450자·4개까지 한 장), 모든 장에 같은 색 가족·모양 세트와 READABILITY·STYLE·LETTERING 문장을 쓰되 없는 부품의 말은 장마다 뺀다.

## 내용 고르기

1. 카드마다 구역을 2~4개 둔다. 구역 하나는 번호 머리줄 하나와 부품 하나(문장, 불릿, 표, 말풍선, 팁 상자, 사진 조각)이다. 말풍선은 자기 머리줄 아래에 두고 이어지는 문장 하나를 붙일 수 있다. 머리줄 없이 둘 수 있는 것은 맨 끝의 팁 상자와, 다른 짧은 구역 옆의 사진 조각이다. 불릿 하나뿐인 구역은 만들지 않고 이웃 구역에 합친다.
2. 부품은 내용이 정하고, 모든 카드에 다 쓰지 않는다. 기본은 문장과 불릿이다. 표는 항목 3개 이상의 값을 행끼리 견주거나 찾아 읽어야 할 때만 쓰고, 불릿으로 풀어도 똑같이 읽히면 쓰지 않는다. 누가 실제로 한 말이면 말풍선(글쓴이의 요약·목표는 아님), 서술이면 불릿, 글이 낸 결론이면 팁 상자. 아이콘과 그림은 뜻을 더 빨리 알게 할 때만 쓰고 자리를 채우려고 만들지 않는다. 그림이 하나도 없는 카드도 된다. 내용에 없는 부품은 만들지 않고, 문제나 원인처럼 글을 이해하는 데 필요한 사실을 빼지 않는다. 자료에 없는 값·출처도 만들지 않는다.
3. 한 구역은 한 가지 질문에만 답하고, 머리줄은 12자(공백 포함) 이내 명사구로 쓴다. 머리줄만 읽어도 흐름이 통해야 한다.
4. 길이(공백·문장부호 포함): 제목 12자, 부제 24자, 불릿 하나 60자·두 줄, 표 한 행의 칸 글자 합 34자(행 이름에 다른 열 값을 되풀이하지 않고, 단위나 열 뜻이 다른 값은 그 표에 넣지 않음), 말풍선 30자·두 줄, 팁 상자 60자·두 줄 이내. 불릿은 구역당 2~5개, 표는 머리 행 제외 8행·4열 이내, 한 행 합을 넘으면 열을 줄인다. 줄이더라도 불릿과 팁 상자는 앞뒤 사정(누가·왜·얼마나)이 남은 완결된 문장으로 쓴다. 토막 낱말은 읽는 사람이 다시 짜 맞춰야 해서 오히려 읽기 어렵다. 제목은 주제가 드러나는 말로 쓴다.
5. 원본 스크린샷을 넣을 때는 사용자가 준 이미지를 편집 입력으로 함께 넣고 "그대로 붙인 사진 조각"으로 지시한다. 사람 얼굴이 보이면 넣지 않는다.

## 읽기 편하게 하는 레이아웃

비율의 단위 S는 카드의 짧은 변 길이다(세로 카드는 너비, 가로 카드는 높이). 글자 높이는 한 줄에서 잉크가 있는 맨 위부터 맨 아래까지다.

| 요소 | 글자 높이 | 굵기 |
|---|---|---|
| 제목 | 5.5% S, 한 줄, 카드 너비의 65% 이하 | 아주 굵게 |
| 구역 머리줄 | 3% S | 굵게 |
| 말풍선·팁 상자·표 강조 행 | 2.7% S | 굵게 |
| 본문(문장·불릿·표 칸)·부제 | 2.2% S | 보통 |
| 각주 | 1.8% S | 보통 |

- **본문은 작고 가늘게**: 굵은 글자는 위 표의 굵게 칸과 표 머리 행뿐이다. 빈자리가 남으면 글자를 키우지 않고 구역 간격과 상자 안쪽 여백을 고르게 넓혀, 마지막 부품(각주가 있으면 각주)의 아래 끝이 카드 아래 변에서 4% S 이상 7% S 이하가 되게 한다.
- **한 줄기로 읽기**: 세로·정사각 카드는 구역을 위에서 아래로 한 열로 쌓는다. 짧은 구역 둘(사진 조각·말풍선·불릿 3개 이하)은 같은 높이로 한 행에 나란히 둘 수 있다. 가로 카드는 한 열에 들어가면 한 열, 아니면 같은 너비 두 열까지만 나눠 두 열의 끝 높이를 맞추고 팁 상자는 맨 아래 전체 너비로 둔다.
- **같은 선에 맞추기**: 머리줄·문장·불릿·표·팁 상자의 양 끝을 같은 두 선(두 열이면 열마다 두 선)에 맞춘다. 바깥 여백은 네 변 모두 4% S 이상, 상자 안쪽 여백은 3% S 이상. 말풍선만 글자 길이에 맞는 너비로 줄이고 시작 선에 맞춘다.
- **간격으로 묶기**: 머리줄과 자기 부품 사이 1.5% S, 구역 사이 3% S. 머리줄 높이 5% S, 표 행 높이 4.2% S, 줄 간격은 글자 높이의 1.5배, 불릿과 불릿 사이는 글자 높이의 1.8배. 이 항목의 값은 모두 최소값이다.
- **겹치지 않기**: 부품끼리 겹치거나 상자 안에 다른 상자를 넣지 않는다. 말풍선 꼬리도 다른 부품에 닿지 않는다.
- **표 정렬**: 글자 열은 왼쪽, 숫자 열은 오른쪽 정렬하되 칸 끝에 붙이지 않는다. 합계·최종 행의 이름과 아이콘도 다른 행과 같은 세로선에 맞춘다.

## 변주 고르기

카드마다 색 가족 하나와 모양 세트 하나를 고른다. 사용자가 정하면 그것을 쓴다. 한 자료를 여러 장으로 나누면 모든 장이 같은 조합이다.

색 가족은 자료 주제로 고른다.

| 색 가족 | 주제 | 옅은 면 | 중간 면 | 진한 글자·번호 | 메모 면 | 점 |
|---|---|---|---|---|---|---|
| 민트 | 돈·생활·건강 | `#DDF0E8` | `#BFE3D3` | `#12463B` | `#FFF1D6` | `#2F9E7E` |
| 라일락 | 기술·업무 | `#E8E4F7` | `#D3CCF0` | `#352B63` | `#FDEFE3` | `#7A66D0` |
| 살구 | 사람·감정·음식 | `#FCE6DA` | `#F8D0BB` | `#5A2A22` | `#EAF3F0` | `#E07A4F` |
| 청록 | 여행·학습·그 밖 | `#DCEFF2` | `#BEE0E6` | `#143F4C` | `#F7EBDD` | `#2C8FA3` |

모양 세트는 제목의 글자 수(공백 제외, 한글·영문·숫자·문장부호를 각각 한 글자로)를 3으로 나눈 나머지로 고른다. 여러 장이면 첫 장의 제목으로 센다. 눈대중으로 틀리기 쉬우니 공백을 지운 제목을 먼저 쓰고 그 글자마다 번호를 붙여 세고(예: `첫 달 예산, 끝 → 첫달예산,끝 → 첫1 달2 예3 산4 ,5 끝6 → 나머지 0 → 밑줄`), 이 줄과 색 가족을 코드 블록 밖에 적는다(이미지 생성 도구에는 넣지 않음). 아래 영어 구절은 옮기거나 줄이지 않고 고른 세트 행의 것을 그대로 틀에 붙인다.

| 나머지 | 세트 | header | tip | bullet | table |
|---|---|---|---|---|---|
| 0 | 밑줄 | `a large bare deep-ink number followed by the header text, placed directly on white with no fill and no box behind them; under them one thin mid-fill line across the full column width, thicker only under the number` | `a note-fill rectangle with one thick accent bar along its starting edge, no folded corner, no outline` | `a small solid square` | `thin horizontal lines only, no vertical lines, no outer border` |
| 1 | 꼬리표 | `a short pale-fill tab that ends right after the header text and leaves the rest of the row white, holding a rounded deep-ink square with a white number; under the tab one separate thin line across the full column width` | `a note-fill paper note with one top corner folded over, no accent bar, no outline` | `a small check mark` | `a rounded outer border, no vertical lines, very pale stripes on every other row` |
| 2 | 칸 | `a pale-fill band across the full column width with slightly rounded corners; one deep-ink square cell as tall as the band, at the band's starting edge only, holds a white number, and the header text follows it` | `a white box with a dotted accent outline, no fill, no accent bar, no folded corner` | `a short horizontal dash` | `an outer border and thin cell lines` |

팁 상자에 작은 그림이 뜻을 더하면 세트에 맞는 하나만 tip 문구 끝에 붙인다: 밑줄 `, with a small flag`, 꼬리표 `, with a small pin`, 칸 `, with a small magnifier`.

## 공통 스타일

- 바탕은 흰색 `#FFFFFF`(카드 면적 55% 이상). 본문 글자는 `#1A1A1A`, 굵은 글자는 색 가족의 진한 글자색, 모양 세트가 색을 정하지 않은 선과 외곽선은 `#C3C8CC`, 두께 약 0.1% S.
- 강조는 옅은 면으로 하고, 강조하려고 다른 색 글자를 쓰지 않는다. 채도 높은 색은 점 색(불릿·막대·점선·아이콘)뿐이다. 아이콘은 점 색과 진한 글자색 두 색의 플랫, 본문 글자 높이의 1.4배 이하.
- 표 머리 행은 중간 면. 항목을 더한 값의 행은 옅은 면, 독자가 가져갈 마지막 값의 행은 메모 면에 굵은 글자. 표마다 많아야 한 행씩이고 그런 값이 없으면 쓰지 않는다. 행 앞 아이콘은 행마다 뜻이 다른 그림이 바로 떠오를 때만 모든 행에 하나씩 두고, 같은 아이콘을 되풀이하게 되면 모두 뺀다.
- 제목과 부제는 시작 선에 왼쪽 정렬. 부제는 면 없이 보통 굵기 한 줄, 제목 아래. 제목 끝의 플랫 아이콘은 선택이고 하나만(높이는 제목의 1.3배 이하, 로고·브랜드 금지). 그 밖의 장식은 쓰지 않는다.
- 말풍선은 메모 면 둥근 사각형(반지름은 짧은 변의 약 15%)과 바깥 아래쪽 작은 삼각 꼬리 하나, 큰따옴표 포함. 문장과 불릿은 상자 없이 흰 바탕에 바로 쓰고 넘어간 줄은 앞줄 글자 시작에 맞춘다. 팁 상자 글자는 왼쪽 정렬.
- 사진 조각은 모서리를 둥글게(짧은 변의 약 7%) 자른 원본 이미지, 테두리·그림자 없음. 각주는 오른쪽 아래 한 줄이고 계산 기준 같은 단서가 없으면 쓰지 않는다.
- 평면 디지털. 그라데이션·그림자·종이 질감 없음.
- 글자는 폰트 이름 없이 이미지 모델이 직접 쓴다. 획 굵기가 고른 산세리프 획, 끝은 각을 살짝만 죽이고 자간은 보통. 통통하고 둥근 획은 쓰지 않는다.

## 프롬프트 틀

`[...]`는 입력 내용과 고른 변주의 값으로 채우고 쓰지 않는 부품 줄은 지운다. STYLE에서는 CONTENT에 있는 부품의 줄만 남기고, READABILITY에서도 없는 부품의 이름을 뺀다. 없는 부품의 말이 남으면 이미지 모델이 그 부품을 억지로 그린다. 나머지 문장은 그대로 둔다. `short side`는 카드의 짧은 변이다.

```text
Create a clean, calm, flat digital summary card that reads like a well-organized document page, aspect ratio [ratio], pure white background.

CONTENT (render exactly these strings, spelled exactly as given, and no other text)
- Title: "[title]"; subtitle: "[subtitle]"[optional: ; small flat icon after the title: [object]]
- Section: number "[n]", header "[header]"
  [keep exactly one of the next lines; a speech bubble may keep one plain sentence after it]
  - plain sentences "[...]"
  - bullets "[...]" / "[...]"
  - table with columns "[col1]" | "[col2]" and rows [optional icon + label | value]; [if used: total row ...; final row ...]
  - speech bubble "“[quote]”"
  - tip box "[...]"
  - the attached image as an unchanged rounded photo fragment
- [only if used without a header: closing tip box "[...]"]
- Footnote at bottom right: "[note]"

ARRANGEMENT
[Order and placement of the sections for this content.]

READABILITY
A quiet reading document, not a poster. Never enlarge text to fill the card; spread spare room evenly over section gaps and padding so the last element ends 4-7% of the short side above the bottom edge. Letter heights as a share of the card's short side: title 5.5% on one line and at most 65% of the card width, section headers 3%, speech bubble, tip box and highlighted table rows 2.7%, subtitle, plain sentences, bullets and other table cells 2.2%, footnote 1.8%. Only the title, section headers, bubble, tip box, table header and highlighted table rows are bold; everything else is regular weight, clearly lighter. Headers, tables, plain sentences, bullet text blocks and tip boxes (not the speech bubble) share the same left edge and the same right edge within each column; parts placed side by side have equal height. At least 4% clear margin on all four sides and 3% padding inside boxes. Header height at least 5%; at least 1.5% gap from a header to its own part and 3% between sections. Table rows at least 4.2% tall; line pitch 1.5 times letter height, 1.8 times between bullets. Nothing overlaps and no box sits inside another box.

STYLE
Palette: pale fill [pale], mid fill [mid], deep ink [deep], note fill [note], accent [accent], hairlines #C3C8CC, body text #1A1A1A. Emphasis comes from pale fills, not colored text.
Title and regular-weight subtitle left-aligned, no shape behind them.
Section headers: [header phrase of the chosen set]; each CONTENT entry is drawn exactly once, and equal values in different entries are all kept.
Plain sentences: regular weight, directly on white, no box.
Bullets: [bullet phrase of the chosen set] in accent, text directly on white with no panel, wrapped lines aligned with the first line's text.
Table: [table phrase of the chosen set], mid-fill header row, left-aligned labels, right-aligned numbers kept away from the cell edge. [if used: total row in pale fill, final row in note fill, labels aligned with the rows above] [if used: one small flat two-tone (accent and deep ink) icon before each row label on one vertical line]
Speech bubble: note-fill rounded rectangle only as wide as its text needs, starting at the left edge, one small triangular tail pointing outside below.
Tip box: [tip phrase of the chosen set], left-aligned text.
Photo fragment: the attached image unchanged, corners rounded by about 7% of its short side, no border, no shadow.

LETTERING
Letters are drawn as part of the image: plain, even-width upright sans strokes with only slightly softened ends and normal spacing, like clear printed notes; not chubby, not rounded-bubbly. Deep ink for bold text, near-black for regular text.

DO NOT
No extra text, no misspelled or invented characters, no oversized lettering, no logos or brand icons, no people's faces, no icons or illustrations beyond those described above, no gradients, no shadows, no paper texture, no dark background.
```

## 완료 전 확인

프롬프트를 쓴 뒤:

- 그림 속 글자가 정확한 문자열로 모두 있고 길이 한도를 지켰는가? 글자 수 합에 맞는 비율인가?
- 불릿과 팁 상자가 그것만 읽어도 뜻이 통하는 문장인가?
- 구역마다 번호 머리줄 하나와 부품 하나인가? 내용에 없는 부품·값이 없는가? 표와 아이콘을 하나씩 빼 보고 똑같이 읽히면 뺐는가?
- 색 가족을 주제로, 모양 세트를 제목 글자 수로 골랐는가? STYLE의 세트 구절이 표와 한 글자도 다르지 않은가? CONTENT에 없는 부품의 말이 STYLE·READABILITY에 남지 않았는가?
- 폰트 이름, 로고, 사람 얼굴이 없는가? 알려진 서비스 화면과 닮지 않았는가?

이미지를 만든 뒤 원본 크기로 열어 본다. 하나라도 어긋나면 같은 프롬프트로 다시 생성하되 처음을 포함해 최대 3번까지 하고, 한글이 두 번 연속 틀리면 그 문구를 줄인다. 그래도 남은 문제는 보고한다.

- 본문이 제목 높이의 절반보다 작고, 본문과 굵은 글자가 한눈에 구분되는가?
- 머리줄과 팁 상자가 고른 세트의 모양인가?
- 머리줄·표·상자의 양 끝이 맞고, 겹치거나 카드 밖으로 잘린 것이 없는가?
- 한글·숫자가 프롬프트와 한 글자도 다르지 않고, 같은 글자나 프롬프트에 없는 부품이 더 그려지지 않았는가?
