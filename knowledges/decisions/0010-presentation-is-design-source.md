---
type: Architecture Decision Record
title: "0010 akbun-presentation is the design source; video tools meet it only through the render folder"
description: "tokens.json holds every design value, deck.json holds the deck with stable element ids and cumulative steps, render.html is the only renderer, and the exported render folder is the contract with video tools"
tags: [decision]
generated: { by: claude-code/claude-opus-5-5, at: 2026-11-29T18:00:00Z }
---

# akbun-presentation이 다크 발표·영상 장면의 디자인 원천 소스이고, 영상 도구와는 렌더 폴더로만 만난다

Scope: akbun-presentation / akbun-presentation, 영상 도구(akbun-editvideo와 이 저장소 밖의 영상 내보내기 앱)

## Decision

- akbun 다크 발표의 색·글꼴·크기·고정 위치·선 굵기·역할별 모양은 `references/tokens.json` 한 파일에만 둔다. SKILL.md는 값이 아니라 판단 규칙과 이유를 쓴다.
- 덱은 `deck.json` 하나로 쓴다. 요소는 `box`·`text`·`arrow`·`marker`·`cross`이고 모두 덱 안에서 겹치지 않는 `id`를 가진다. 단계별 연속 슬라이드는 `steps`의 누적 `show`·`hide`·`set`이다. 모양은 좌표 외에 `role`로만 고른다.
- 그리는 코드는 `scripts/render.html` 하나다. pptx 빌더(`scripts/deck.py pptx`)는 같은 deck.json과 tokens.json을 pptx 도형으로 옮긴다.
- 영상 도구와의 계약은 `deck.py export`가 만드는 렌더 폴더(render.html, deck.json/deck.js, tokens.json/tokens.js)다. 영상 도구는 이 폴더 밖을 읽지 않고, `stateAt`·`drawState`로 같은 `id`를 단계 사이에서 보간해 그린다. 영상 쪽은 움직임·타이밍만 가지고 디자인 값을 따로 두지 않는다.
- 렌더(PNG·영상)는 SIL OFL 글꼴(Pretendard)을, pptx는 Gmarket Sans를 쓴다.
- 숫자로 판정할 수 있는 규칙(최소 글자, 겹침, 테두리 걸침, 다이어그램 영역, 노랑 채움 수, 컴포넌트 수, 칸 간격, 메시지 줄 수, 글꼴 대체)은 render.html 검사 모드가 본다.

## Reason

같은 akbun 그림체가 akbun-presentation(표와 문장)과 akbun-davinciresolve-explainer(자체 akbun 팔레트·도형)에 따로 있어, 한쪽을 고치면 다른 쪽이 어긋났다. vLLM prefill/decode 장면을 발표와 영상 양쪽에 쓰려 하자 디자인 값이 두 곳에서 갈라질 위험이 분명해졌고, 사용자가 단일 원천 소스를 요구했다. 좌표 규칙을 문장으로만 두었을 때는 시안이 헤더 위치·최소 글자·선 굵기를 여러 곳에서 어겼고, 글자가 상자 테두리에 걸치는 결함도 눈으로 보기 전까지 몰랐다.

버린 대안: 영상 전용 새 skill에 디자인을 함께 두기(원천이 다시 둘이 됨), 영상 도구가 presentation 스크립트를 경로로 불러오기(두 plugin을 함께 설치해야만 동작하고 버전이 엇갈림), pptx를 원천으로 두고 영상은 pptx를 이미지로 바꿔 쓰기(단계 사이 보간이 불가능하고 렌더 프로그램에 의존), Remotion(React 빌드와 회사 규모별 유료 라이선스).

트레이드오프: 좌표를 모델이 직접 쓰므로 자동 배치가 없고, 검사는 숫자 규칙만 본다(구도·의미는 콘택트 시트로 사람이 본다). pptx 빌더와 render.html은 같은 spec을 각자 그리는 두 구현이라, 요소 종류를 더할 때 둘을 함께 고쳐야 한다. 이 환경에는 pptx를 이미지로 렌더할 프로그램이 없으면 pptx 화면은 미검증으로 남는다.
