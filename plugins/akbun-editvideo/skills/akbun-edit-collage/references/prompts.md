# 기존 장면 전용 · hanji 소재 프롬프트

소재는 사용자가 쓰는 이미지 생성 도구에 아래 프롬프트 전문을 그대로 넣어 만든다. 흑백 처리, 망점, 흰 테두리, 그림자는 렌더 스크립트가 입히므로 프롬프트에 쓰지 않는다. 프롬프트는 영어로 쓰고 `[ ]`만 바꾼다.

## 오림 소재(cutout)

장면이 설명하는 대상 하나를 사진처럼 찍은 그림이다. 렌더가 배경색을 지우므로 배경은 단색 초록으로 둔다. 서버, 큐, 문서처럼 눈에 보이지 않는 IT 개념은 손에 잡히는 물건으로 바꿔 쓴다(예: 요청 → 봉투, 큐 → 우편함 줄, 권한 → 자물쇠, 명세 → 서식 문서).

아래는 오림 소재 프롬프트다.

```text
Studio photograph of [ONE OBJECT, whole object visible from edge to edge], shot straight on with soft even daylight and rich contrast so its shape reads clearly in black and white. A single object only, isolated on a flat solid pure green background (#00b140). No other objects, no hands, no people, no shadow on the background, no text, no letters, no numbers, no logos.
```

글자가 있어야 뜻이 통하는 물건(서식 문서, 표지판)도 글자는 그리지 않는다. 화면 글자는 렌더가 캡션과 제목으로 얹는다.

## 컬러 사진 띠(photo)

한 장면에 하나까지 쓰는 컬러 사진이다. 실제 장소나 분위기를 보여 줄 때만 쓴다.

아래는 컬러 사진 띠 프롬프트다.

```text
Photograph shot on grainy color film: [SCENE], [LIGHT AND MOOD], muted natural colors, visible film grain, fills the frame edge to edge. No text, no letters, no logos, no people's faces.
```

## 배경 사진(backdrop)

종이 아래 흐리게 비치는 장면 주제의 사진이다. 렌더가 흑백·저대비·흐림으로 바꾸므로 색과 대비는 신경 쓰지 않는다. 여러 장면이 같은 사진을 나눠 쓴다.

아래는 배경 사진 프롬프트다.

```text
Wide photograph of [PLACE OR SURFACE TIED TO THE TOPIC], even soft light, calm composition with no single strong subject, fills the frame edge to edge. No text, no letters, no logos, no people.
```

## 아이콘 스티커(icon, collage)

collage의 서버·DB·프로세스 같은 IT 대상은 `icons.jsonl`의 행 하나가 아이콘 하나다. `prompt` 전문을 그대로 쓰고, 결과를 skill의 `assets/icons/<file>`로 둔다. 새 아이콘이 필요하면 `subject`만 새로 쓰고 나머지 문장(굵은 검은 외곽선, 평면 회색 채움, 주황·노랑 작은 강조, 초록 바탕, 글자 없음)은 기존 행과 똑같이 붙여 행을 더한다. 그래야 아이콘끼리 한 벌로 보인다. 사용자가 참고 그림을 주면 굵기·채움·비율 같은 느낌만 따르고, 모양과 배치는 베끼지 않는다.

## 고르기

- 생성한 그림은 한 장씩 본다. 물체가 잘렸거나, 물체가 둘 이상이거나, 글자가 생겼거나, 배경이 단색이 아니면 같은 프롬프트로 다시 만든다.
- 같은 대상이 여러 장면에 나오면 처음 만든 파일을 다시 쓴다. 장면마다 새로 만들지 않는다.
- 사람이 꼭 필요하면 얼굴이 보이지 않는 손이나 뒷모습으로 바꾼다. 실존 인물은 만들지 않는다.
