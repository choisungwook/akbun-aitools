---
type: Architecture Decision Record
title: "0014 akbun-drawio-aws: the model writes a coordinate-free layout spec, a renderer places, routes and checks"
description: "The skill judges boundaries, order and alignment into a YAML layout spec; render_drawio.py computes sizes, edges, badges and straightening and reports collisions; its official Reference Architecture style table is its own design source"
tags: [decision]
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-12T05:47:17Z }
---

# akbun-drawio-aws는 좌표 없는 layout spec을 쓰고, 렌더러가 배치·선·검사를 맡는다

Scope: akbun-draw-architecture / akbun-drawio-aws

## Decision

- 모델은 무엇을 어느 경계에, 어떤 줄·열·격자에, 어떤 순서와 정렬(`align_x`·`align_y`·`dock`)로 둘지만 YAML layout spec에 쓴다. 좌표는 쓰지 않는다.
- `scripts/render_drawio.py`가 크기, 간격, 선 경로, 일직선 정렬(자동 straighten, 자리가 없으면 여백을 늘려 재배치), 배지와 범례, 제목 블록을 계산하고 겹침을 `확인 필요:` 줄로 돌려준다. 모델은 경고가 0이 될 때까지 spec의 배치를 고친다.
- AWS 공식 Reference Architecture 스타일(보라 VPC, 13px 경계 제목, 청록 번호 배지, 오른쪽 범례)의 경계·아이콘 style 표는 render_drawio.py가 원천이다. akbun-drawio-vpc 계열(초록 VPC, 10px)의 style 표와 값이 달라 가져오지 않는다. PNG export만 `../akbun-drawio-vpc/scripts/export_drawio.sh`를 쓴다.

## Reason

awslabs deploy-on-aws의 aws-architecture-diagram은 모델이 draw.io XML 좌표를 직접 쓰고 hook 스크립트가 색·중첩·배지 겹침을 사후 보정한다. 같은 요청에서도 배치가 매번 달라지고 선 겹침은 사후 보정으로 잡히지 않는다. 사용자는 고정 템플릿이 아니라 요청·codebase·AWS CLI 조회를 보고 skill이 배치를 판단하길 원했고, 판단과 계산을 나누면 판단은 자유롭고 결과는 일관된다. sonnet·haiku 두 라운드 시험에서 두 모델이 같은 요청에 같은 큰 배치(tier별 subnet 기본, AZ 장애 질문만 AZ별)를 골랐다.

버린 대안: 모델이 XML 좌표를 직접 쓰기(deploy-on-aws 방식, 일관성 낮음), akbun-drawio-vpc 생성기 확장(VPC 격자 전용이라 serverless·조직·hybrid를 못 그림), 유형별 고정 템플릿(사용자가 거부, 억지 배치).

되돌리기 어려운 이유: layout spec YAML은 사용자가 저장해 다시 렌더하는 산출물이고 examples 7개와 SKILL.md 판단 규칙이 모두 이 키로 쓰여 있어, 좌표 직접 쓰기로 돌아가면 저장된 spec과 규칙을 모두 버려야 한다.

트레이드오프: spec 형식이 examples·SKILL.md와 렌더러 사이 계약이라 키를 바꾸면 셋을 함께 고쳐야 한다. 자동 정렬은 160px 안 어긋남만 다루고, 허브 하나에 스포크 여럿이면 가운데 하나만 일직선이 된다. AWS 경계 style이 vpc 계열과 이 skill 두 곳에 있어, 한 쪽을 공식 스타일로 바꿀 때 합칠지 다시 정해야 한다.
