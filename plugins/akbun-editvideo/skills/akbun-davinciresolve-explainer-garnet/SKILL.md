---
name: akbun-davinciresolve-explainer-garnet
description: 입체 부품과 지시선을 담은 garnet 장면을 DaVinci Resolve에서 그림과 Text+로 분리해 문구를 수정할 수 있는 타임라인으로 만든다. 직접 호출할 때만 사용한다.
disable-model-invocation: true
---

# akbun-davinciresolve-explainer-garnet

1. [Garnet의 Resolve 전달](../../../akbun-draw/skills/akbun-draw-motion-garnet/SKILL.md#결과물) 폴더를 받는다. 대본만 있으면 해당 스킬로 먼저 만든다. spec의 크기와 정수 fps로 새 타임라인을 만든다. 프로젝트와 다르면 타임라인별 설정을 먼저 적용하고 실제 값을 다시 읽는다. 사용자가 지정한 정수 fps가 다르면 전달 폴더 원본으로 다시 출력한다. 소수 fps가 필수이거나 개별 설정이 안 되면 반올림하지 말고 삽입 전에 멈춰 가능한 정수 fps와 차이를 알린다. 프레임이 빠지거나 그림에 글자가 남으면 합성 전에 고친다.
2. [공통 Resolve 구현](../akbun-davinciresolve-explainer/references/resolve-core.md)의 타임라인 보호·장면 길이·Fusion 타이틀·Inspector 절차를 따른다. 기존 타임라인이나 프로젝트 전역 설정을 덮어쓰지 않는다. spec 장면 순서대로 id가 일치하는 하위 폴더에서 그림과 표를 읽는다. 장면 길이와 각 등장 시점은 전달 폴더 값을 쓴다.
3. Background 색은 spec의 background다. 투명 PNG는 Loader로 읽어 MultiMerge의 해당 레이어에 연결한다. 정지 그림은 클립 전체에 유지하고 시퀀스는 첫 그림을 장면 첫 프레임에 맞춘다. 그림에 구운 움직임을 Fusion에서 중복 적용하지 않는다.
4. 글자 표의 id마다 Text+를 만들고 StyledText를 Template에 노출한다. 가로·세로 중앙 정렬을 쓰면 경계 중심 (x, y)를 (x / 폭, 1 − y / 높이)로 옮기고 Size는 글자 px / 폭으로 시작한다. 여러 줄의 정렬이 다르면 줄별로 나눈다. Blend는 표의 시작부터 완료까지 선형으로 올린다. 시작과 완료가 같으면 그 프레임에 바로 표시한다.
5. 장면별 첫 프레임·전환 중·마지막 스틸을 기준 렌더와 대조한다. 투명 가장자리, 한글 대체, 지시선 접점, 글자의 이중 표시를 살핀다. Text+의 문구를 시험 변경했다가 복원하고, 장면과 글자 수·끝 프레임·임시 설정 복원 여부를 다시 읽는다. 새 타임라인 이름, 사용한 폴더와 검증 결과를 보고한다.
