---
name: akbun-draw-crumb
description: 부스러지는 크레용 외곽선, 마른 색연필 칠, 약 2등신 몸, 흰자 없는 눈과 입력에 맞춰 고르는 표정, 흰 배경으로 사람·동물의 한 순간을 그리는 이미지 생성 프롬프트 스타일 crumb. 글이나 사용자가 준 사진을 받아 모델은 spec(JSON)만 쓰고, 스크립트가 references의 스타일·팔레트·캔버스 라이브러리로 영어 프롬프트를 조립하고 채점한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-draw-crumb

## 목적

아무 소재를 crumb 그림체로 그리는 영어 이미지 생성 프롬프트를 만든다. 이 skill이 고정하는 것은 선·몸 비율·눈 그리는 법·칠·바닥·흰 배경이고, 무엇을 그릴지(소재·행동·표정·소품)와 구도는 입력에 맞춰 정한다.

모델은 프롬프트 문장을 직접 쓰지 않는다. spec만 쓰고, 스타일 문장은 스크립트가 라이브러리에서 가져온다. 그래서 몇 장을 만들어도 같은 그림체가 나온다.

## 무엇을 정할 때 어느 파일

| 정할 것 | 파일 | 고르는 법 |
|---|---|---|
| 그림체(선·몸·얼굴·칠·바닥·배경·효과) | [references/style.jsonl](references/style.jsonl) | 고르지 않는다. 스크립트가 전부 넣는다. 읽고 spec이 이 규칙과 어긋나지 않게만 한다 |
| 색 | [references/palettes.jsonl](references/palettes.jsonl) | 고르지 않는다. 스크립트가 넣는다 |
| 캐릭터마다 표정(눈·눈썹·입) | [references/expressions.jsonl](references/expressions.jsonl) | 사용자가 말한 감정과 `use`가 맞는 `id`. 말하지 않았으면 그 캐릭터가 이 순간에 느낄 감정으로 고른다. `deadpan`은 무심함이 뜻일 때만 쓴다. 캐릭터가 여럿이면 감정이 같다고 적혀 있지 않은 한 서로 다른 `id`, 여러 장이면 같은 `id`를 연달아 쓰지 않는다(사용자가 같은 표정을 원하면 예외) |
| 캔버스 | [references/canvases.jsonl](references/canvases.jsonl) | 사용자가 비율이나 쓰임을 말하면 그 `id`, 아무 말이 없으면 `square` |
| spec 형식 예시 | [references/example/](references/example/) | 형식만 본다. 소재를 그대로 쓰지 않는다 |

라이브러리에 없는 캔버스·표정이 필요하면 spec에 지어내지 말고, jsonl에 한 줄을 더하는 변경으로 사용자에게 제안한다.

## 작업 흐름

### 1. spec 쓰기

입력에서 한 순간을 정한다(여러 장이면 장마다).

사용자가 사진을 줬으면 사진에서 옷·머리 모양·종·무늬·자세·손에 든 것만 글로 옮긴다. 이목구비처럼 그 사람을 알아보게 하는 특징, 상표·글자, 배경은 옮기지 않고, 사진 자체를 이미지 생성 도구에 넣지 않는다.

출력 폴더는 사용자가 정한 곳, 없으면 작업 디렉터리 아래 `crumb-output/<작업명>/`이고 build 전에 만든다. 파일 이름은 `01_<id>.json`(`<id>`는 영어 소문자·하이픈).

| 키 | 값 |
|---|---|
| `canvas` | canvases.jsonl의 `id` |
| `moment` | 어떤 순간인지 영어 6~30단어(공백으로 나눈 수, 경계 포함). 행동만 쓰고 장소·시간대·날씨는 쓰지 않는다(쓰면 풍경이 그려진다). 장소가 중요하면 그것을 알려 주는 소품 하나로 바꾼다 |
| `characters` | 1~3명(경계 포함). `[{"what": 누구인지 영어 2단어 이상, "doing": 무엇을 하는지 영어 2단어 이상, "expression": expressions.jsonl의 `id`, "look_at": 선택. 바라보는 것 영어 1~6단어(경계 포함)}]`. `look_at`은 그림에 있는 캐릭터·소품만, expressions.jsonl의 `look`이 `true`인 표정에만 쓴다. 사람·동물 모두 되고 동물도 옷을 입을 수 있다. 머리·털 색은 `what`에 적는다(없으면 팔레트 색 아무거나로 칠해진다). 표정과 감정 부사(cheerfully 등), 입 모양 행동(with its mouth open)은 `moment`·`what`·`doing`에 쓰지 않고 `expression`으로만 정한다 |
| `props` | 선택. 소품 영어 구절 0~3개(경계 포함), 중복·빈 값 없이. 장면을 알아보는 데 필요한 것만 고르고, 글씨·표시가 있어야 뜻이 통하는 사물(시험지·간판·점수판)은 고르지 않으며, `moment`·`doing`에 나온 사물도 여기 적은 것만 쓴다 |
| `caption` | 선택. 그림에 쓸 글자 0~12자(공백 포함, 경계 포함), 줄바꿈·큰따옴표·중괄호 없이. 사용자가 글자를 원할 때만 |
| `camera` | 선택. 사용자가 샷을 말했을 때만 [akbun-draw-camera](../akbun-draw-camera/SKILL.md)의 값 중 `medium`·`close`·`extreme-close`·`tilt`. 나머지는 지평선을 그리게 해 흰 배경과 부딪히므로 빼고 결과 보고에 적는다 |

### 2. 프롬프트 조립

spec을 채점하고 프롬프트 파일을 쓰는 명령이다. `<skill>`은 이 `SKILL.md`가 있는 디렉터리다. 100점이 아니면 프롬프트를 쓰지 않고 FAIL 항목을 보여 준다. 고쳐서 다시 돌린다.

```bash
uv run --no-project --python 3.12 python -I <skill>/scripts/crumb_prompt.py build crumb-output/<작업명>/01_<id>.json -o crumb-output/<작업명>/01_<id>.txt
```

채점표만 보려면 `build` 대신 `check`를 쓴다(`-o` 없이). 채점은 위 표의 수치 외에 이것도 본다: 표에 없는 키가 없음, `caption` 밖의 글은 영어(ASCII)만, 금지 낱말(3d·photo·photograph·photorealistic·realistic·anime·gradient·neon·glossy·watercolor·vector·font·typeface·smile·grin·laugh·cry·blush·tear·sparkle·sweat과 스크립트 `BANNED`에 적힌 활용형) 없음, 글 전체에 풍경·시간대·날씨를 부르는 낱말(스크립트 `SCENERY`: sunrise·evening·sky·sea·street·room·rain 등) 없음. 낱말은 대소문자를 가리지 않고 단어 경계로 센다.

스크립트나 jsonl을 고쳤으면 예시 txt를 `build`로 다시 쓰고, 자체 검사가 `selftest ok`를 내는지 본다.

```bash
uv run --no-project --python 3.12 python -I <skill>/scripts/crumb_prompt.py --selftest
```

### 3. 이미지 생성과 확인

사용자가 이미지까지 요청했을 때만, 사용자가 쓰는 이미지 생성 도구에 프롬프트 파일 전문을 그대로 넣고 비율은 캔버스대로(`square` 1:1, `portrait` 4:5, `wide` 16:9) 만든다. 결과는 프롬프트 파일 옆에 같은 이름의 `.png`로 저장한다.

결과를 열어 아래를 확인한다. 여러 장이면 한 장으로 붙여 먼저 보고, 선 결·글자·눈처럼 그 크기에서 판정할 수 없는 항목은 그 장을 원본 크기로 열어 본다. 어긋난 장은 같은 프롬프트로 다시 생성하되 장마다 처음을 포함해 최대 3번까지 한다. 같은 항목이 두 번 연속 어긋나면 spec에서 원인이 되는 말을 고쳐 build부터 하고, 그래도 남은 문제는 결과 보고에 적는다.

- 외곽선이 부스러진 크레용 결이고 순검정이 아니다.
- 눈에 흰자가 없고, 캐릭터마다 눈·눈썹·입이 고른 `expression`대로이며 다른 표정끼리 한눈에 구분된다. `look_at`이 있으면 그쪽을 본다.
- 볼이 칠해지지 않았고, 놀람선·땀·반짝이 같은 만화 기호가 없다.
- 칠 사이로 종이 점이 보이고 그라데이션·광택이 없다.
- 배경이 화면 끝까지 흰색이고(미색·분홍·회색 기운이 아님), 바닥에는 지그재그 낙서 한 줄만 있다.
- `caption`이 있으면 철자가 그대로이고 다른 글자·기호(화면 속 아이콘 포함)가 없다. 계속 틀리면 문구를 줄인다.
- 알려진 캐릭터나 실제 인물과 닮지 않았다. 닮았으면 `characters`의 생김새를 바꿔 build부터 다시 한다.

## 결과 보고

장마다 spec 파일, 프롬프트 파일, 채점 점수, 고른 캔버스와 캐릭터별 표정(왜 그 표정인지 한 줄)을 적는다. 이미지를 만들었으면 경로와 위 확인 결과를, 만들지 않았으면 "이미지 생성하지 않음"을 적는다.

## 하지 말 것

- 프롬프트 문장을 손으로 고치거나 라이브러리 밖 스타일 문구를 덧붙이는 것. 바꿀 것이 있으면 jsonl을 고친다.
- `expression` 밖의 말로 표정을 쓰거나 볼터치·만화 기호로 감정을 더하는 것.
- 사진 속 사람을 알아볼 수 있게 그리는 것, 알려진 캐릭터를 따라 하는 것.
