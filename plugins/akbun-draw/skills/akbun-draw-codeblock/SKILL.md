---
name: akbun-draw-codeblock
description: 어두운 코드블럭(신호등 점 제목줄, 문법 색) 사진을 정적 SVG 한 장으로 만든다. 핵심 코드 줄 강조(주황 막대), 옆 미색 종이 패널의 갈색 연필 스케치 아키텍처 그림(상자·item·점선 묶음), 강조 줄에서 노드로 가는 주황 곡선 화살표는 각각 옵션이고, 패널을 끄면 여백·제목 크기를 코드 창에 맞춰 줄인다. 모델은 spec.json(코드 파일, 강조 줄, 노드·묶음·연결선 좌표)만 쓰고, codeblock_svg.py가 좌표 계산·검사·SVG(선택 PNG)를 만든다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-draw-codeblock

## 언제 쓰나

코드블럭을 사진처럼 보여 주거나, 설정·코드 몇 줄이 시스템 구조에서 어디에 해당하는지 한 장으로 보여 줄 때 쓴다. 결과는 블로그·슬라이드·SNS용 정적 SVG다.

| 상황 | 그림 |
|---|---|
| 코드블럭만 보여 준다 | 코드 창만(`diagram`·`focus` 없음) |
| 코드 몇 줄을 짚되 구조 그림은 필요 없다 | 코드 창 + 강조 블록(`focus`에 `lines`만) |
| 설정 한 블록이 구조의 한 요소를 만든다(Service, Route, Queue 등) | 강조 블록 1개 → 그 요소 노드 |
| 설정 두 곳이 서로 다른 요소에 대응한다 | 강조 블록 2개 → 노드 2개(최대) |
| 값(가중치·레이블·포트)이 흐름을 나눈다 | 강조 블록 → 갈라지는 지점의 노드, 연결선 라벨에 값 |

- 코드를 타이핑하며 짚는 영상은 [akbun-draw-code-window-lilac](../akbun-draw-code-window-lilac/SKILL.md), 실제 터미널 녹화는 [akbun-draw-code-nari](../akbun-draw-code-nari/SKILL.md)다.
- 코드는 사용자가 준 코드나 실제 저장소의 코드를 쓴다. 없으면 짧고 동작하는 예시를 직접 쓰고 "예시 코드"라고 알린다.

## 스타일

색·글꼴·모양은 `scripts/codeblock_svg.py`의 `STYLE`과 `code_svg.py`의 `night` 테마가 원천이다. SVG를 손으로 고쳐 색을 더하지 않는다.

| 부분 | 모양 |
|---|---|
| 캔버스 | 거의 검정 `#0E1013`. 크기는 내용에 맞춰 스크립트가 정한다. 가장자리 여백은 패널이 있으면 56px, 코드 창만이면 40px이고 사방이 같다 |
| 제목(선택) | 왼쪽 위 Pretendard Bold, `#F2F2EE`. 패널이 있으면 56px, 코드 창만이면 44px. 한국어 20글자 이하 |
| 코드 창 | `#17191D` 바탕, 모서리 16px, 56px 제목줄 `#1F2227`에 신호등 점 3개와 파일 이름. 폭 = max(최소 폭, 가장 긴 줄 + 88px, 파일 이름 끝 + 44px). 최소 폭은 패널이 있으면 640px, 코드 창만이면 360px. 코드 창만일 때 제목이 더 넓으면 창을 제목 폭까지 늘려 오른쪽 끝을 맞춘다 |
| 코드 글자 | D2Coding 28px, 줄 간격 1.6. 문법 색은 `code_svg.py --theme night`(키 연두, 값 하늘색) |
| 강조 블록 | 회청색 `#252A32` 바탕(모서리 10px) + 왼쪽 끝 4px 주황 `#E9A23B` 막대. 강조 줄 글자 왼쪽 18px ~ 가장 긴 줄 끝 26px |
| 아키텍처 패널(선택) | 코드 창 오른쪽 48px, 미색 종이 `#F6F1E6`, 모서리 14px, 테두리 없음. 세로는 코드 창과 가운데 정렬 |
| 노드 | 선은 모두 갈색 연필 `#3B3328`을 두 겹(2.2px + 옅은 1.4px) 살짝 흔들어 긋는다(흔들림 3px, id로 시드를 정해 다시 그려도 같다). `box`(옅은 물감 채움, 가운데 Pretendard 600 22px), `item`(진한 물감 채움 사각형, 아래 선택 라벨 17px), `group`(`#8C7B63` 점선 연필 묶음, 안쪽 왼쪽 위에 이름 17px), `text`(`#6E6253` 글자 20px) |
| 노드 색 | `blue` `teal` `violet` `rose` `sand` `gray` 물감 톤 중에서. 같은 역할은 같은 색, 선택되지 않은 것은 `gray` |
| 연결선 | 갈색 연필 2px 선(살짝 휨) + 열린 꺾쇠 머리, 라벨은 Pretendard 17px `#6E6253` |
| 포인터 화살표 | 주황 3.5px 곡선 + 열린 꺾쇠 머리. 대상 노드는 바깥 6px에 주황 연필 테두리가 붙는다. 강조 블록의 `from_line` 글자 끝에서 대상 노드의 왼쪽 변 가운데로 들어간다. 코드 창 위를 지나가도 된다 |

- 강조색은 주황 하나다(강조 막대, 포인터, 대상 테두리). 노드 색은 역할 구분용이고 강조로 쓰지 않는다. 그림자·그라데이션·네온·filter·입체 도형을 쓰지 않는다.
- 실제 제품 로고·아이콘을 그리지 않는다. 제품은 이름 글자와 상자·item으로 나타낸다.

## spec.json

`spec.json`과 코드 파일을 같은 폴더에 둔다. 다이어그램 좌표는 패널 왼쪽 위가 (0, 0)인 px다.

예시 spec이다. Service selector 줄을 강조하고 선택된 Pod 묶음을 가리킨다.

```json
{
  "title": "Service selector가 Pod를 고르는 법",
  "code": {"file": "service.yaml", "lang": "yaml", "filename": "service.yaml", "size": 28},
  "focus": [{"lines": [7, 9], "from_line": 8, "to": "front"}],
  "diagram": {
    "width": 560, "height": 540,
    "nodes": [
      {"id": "web", "kind": "box", "label": "Service web", "fill": "blue", "x": 170, "y": 130, "w": 220, "h": 64},
      {"id": "front", "kind": "group", "label": "app=web", "fill": "teal", "x": 40, "y": 300, "w": 230, "h": 160},
      {"id": "p1", "kind": "item", "label": "pod", "fill": "teal", "x": 76, "y": 352, "w": 56}
    ],
    "edges": [{"from": "web", "to": "front", "label": "match"}]
  }
}
```

| 키 | 뜻 |
|---|---|
| `title` | 선택. 빈 문자열이면 제목 없음 |
| `code.file`, `code.lang` | 코드 파일(spec 기준 상대 경로), pygments 언어 이름(`yaml`, `python`, `go`, `hcl` 등) |
| `code.filename` | 제목줄 글자. 선택 |
| `code.size` | 코드 글자 px. 빼면 스크립트가 정한다(빈 줄 포함 18줄 이하 28, 넘으면 24) |
| `focus[]` | 선택, 0~2개. `to`가 있는 것끼리 대상 노드는 서로 달라야 한다. `lines`: [시작, 끝] 줄 번호(1부터, 양 끝 포함, 한 줄이면 [8, 8]). 떨어진 줄이 같은 노드를 가리키면 둘을 덮는 범위 하나로 합친다. `from_line`: 화살표가 나가는 줄(기본 시작 줄, 빈 줄 불가). `to`: 대상 노드 id. `to`를 빼면 강조 블록만 그리고 화살표는 없다. `diagram`이 없으면 `to`를 쓸 수 없다 |
| `diagram` | 선택. 빼면 패널·연결선·화살표 없이 코드 창만 그린다 |
| `diagram.width`, `height` | 안쪽 패널 크기. `height`를 빼면 가장 아래 노드 끝 + 40px. 코드 창 높이(56 + 36 + 줄 수 × 글자 × 1.6 + 20px, 스크립트가 출력)의 ±20%를 벗어나면 "확인 필요"가 출력된다 |
| `nodes[]` | `id`, `kind`(`box`·`item`·`group`·`text`), `label`, `fill`, `x`, `y`, `w`, `h`(`item`은 `h` 없음, 높이 = `w`, 라벨이 있으면 아래로 28px 더 차지). 글자 폭 추정은 Pretendard 기준 한글 0.92em·영문 0.52em·공백 0.25em. box 글자는 폭 − 24px 이하, item 라벨은 폭 + 24px 이하 |
| `edges[]` | `from`, `to`, 선택 `label`(값 하나, 영어 2단어 이하) |

- 노드는 3~9개(`item`·`box`·`group` 기준, `text`는 세지 않음)로 줄인다. 묶음 안 item은 1~3개.
- 묶음(`group`)을 먼저, 그 안 item을 뒤에 적는다. item은 묶음 좌우·아래 24px 이상, 위는 이름 글자 밑 52px 이상 들인다.
- 흐름은 위 → 아래가 기본이다. 패널 안 세로 간격은 위 노드 아래 끝과 아래 노드(묶음이면 묶음 테두리) 위 끝 사이 60px 이상.
- 포인터 대상은 패널 왼쪽 절반에 두면 곡선이 다른 노드를 덜 지난다.

## 작업 흐름

`<skill>`은 이 `SKILL.md`가 있는 디렉터리다. 출력 폴더는 사용자가 정한 곳, 없으면 `codeblock-output/<작업명>/`.

1. **핵심 고르기.** 사용자가 아키텍처 그림·화살표를 원하는지 정한다. 말이 없으면 코드가 만드는 구조 요소가 있을 때만 패널을 넣는다. 설명할 줄 블록 0~2개와 그것이 만드는 구조 요소를 정한다. 코드 파일을 출력 폴더에 저장한다.
2. **spec 작성.** 위 형식으로 `spec.json`을 쓴다. 포인터 대상은 강조한 코드가 직접 만들거나 고르는 요소다.
3. **렌더와 검사.** spec을 SVG와 PNG로 만드는 명령이다. spec 오류(팔레트 밖 색, 패널 밖 노드, 상자·item보다 긴 글자, 겹치는 노드, 없는 id, 줄 범위, 같은 노드를 가리키는 focus 두 개)는 목록으로 출력되고 SVG를 쓰지 않는다. SVG는 쓰되 고쳐야 할 것은 `확인 필요:` 줄로 나온다(포인터가 다른 노드를 지남, 패널 위·아래 빈 띠가 높이의 25% 초과, 패널 높이가 코드 창의 ±20% 밖). 둘 다 없을 때까지 spec을 고쳐 다시 돌린다.

```bash
uv run --python 3.12 <skill>/scripts/codeblock_svg.py codeblock-output/<작업명>/spec.json codeblock-output/<작업명>/out.svg --png codeblock-output/<작업명>/out.png
```

- 패널이 있는 spec을 코드 창만으로 다시 뽑을 때는 spec을 고치지 않고 `--code-only`를 붙인다(`diagram`과 `focus`의 `to`·`from_line`을 빼고 강조 블록은 남김).

- 글꼴: 렌더 PC에 D2Coding·Pretendard(둘 다 SIL OFL)가 없으면 다른 고정폭 글꼴로 바뀌어 강조 블록과 글자가 어긋난다. `fc-list | grep -i -E "d2coding|pretendard"`로 확인하고, 없으면 사용자에게 설치를 묻는다(공식 배포처: github.com/naver/d2codingfont, github.com/orioncactus/pretendard).
- PNG는 chromium이 있을 때만 만든다. 없으면 SVG를 브라우저로 연다.

4. **검수.** PNG를 한 번 보고 스크립트가 못 보는 것만 확인한다.
   - 연결선 라벨이 다른 선·화살표와 겹치지 않는가. 겹치면 노드 위치를 옮긴다.
   - 강조 블록이 정확히 `lines` 줄만 덮는가.
5. **완료 보고.** 출력 경로, 강조 줄과 포인터 대상, 글꼴 확인 결과, 예시 코드인지 여부를 적는다.

예시: [references/example/](references/example/)(`spec.json`, `service.yaml`, `service.svg`·`service.png`, `--code-only` 결과 `service-code-only.svg`·`.png`). 스타일 확인용이며 좌표·문구를 그대로 쓰지 않는다.

## 하지 말 것

- 코드 글자를 `<path>`나 이미지로 바꾸지 않는다. Figma·Canva에서 고칠 수 있게 `<text>`로 남는다.
- 포인터를 3개 이상 두지 않는다. 핵심이 셋이면 그림을 나눈다.
- 코드 창이나 패널을 기울이거나 3D로 돌리지 않는다.
