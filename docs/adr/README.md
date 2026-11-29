# 결정 기록

되돌리기 어렵고, 맥락 없이는 이상해 보이고, 실제 트레이드오프가 있었던 결정만 남긴다. 조건과 형식은 `AGENTS.md`의 결정 기록 규칙을 따른다.

| 번호 | 범위 | 결정 |
|---|---|---|
| [0002](0002-drawio-aws-vpc-reference-image-is-not-pixel-target.md) | repo (그리기 skill·스타일 토큰) | 참고 이미지는 스타일 출처이고 픽셀 목표가 아님. 피사체는 옮기지 않음 |
| [0004](0004-md-to-notion-sync-prefers-cli-with-mcp-fallback.md) | akbun-md-to-notion | Notion 동기화는 CLI 우선, MCP는 대체 |
| [0005](0005-describe-youtube-transcript-output-is-transcript-grounded.md) | akbun-describe-youtube-transcript | 출력은 자막에 근거한 시간순 대본 |
| [0006](0006-travel-vlog-orchestrator-is-the-color-workflow-skill.md) | akbun-editvideo / akbun-davinciresolve-workflow | 여행 브이로그 오케스트레이터는 색보정 workflow skill 하나. 촬영 시간순 타임라인이 항상 첫 단계, 하늘은 workflow 밖 |
| [0008](0008-explainer-svg-router-reduced-to-chalkboard-skill.md) | akbun-draw / akbun-draw-chalkboard | 정적 16:9 SVG 그림체는 칠판 skill 하나. 그림체는 `styles/chalkboard.json` 디자인 토큰이고 토큰은 구도를 고정하지 않음 |
| [0009](0009-diagram-haru-spec-assembled-prompt-and-color-roles.md) | akbun-draw / akbun-draw-diagram-haru | 관계에 맞는 배치(sequence 포함)를 고르고, 없는 도형·팔레트는 작업 폴더에 정의. 선·글자는 검정, 음영 칩은 비교할 때만 |
| [0010](0010-presentation-is-design-source-with-render-folder-contract.md) | akbun-presentation / 영상 도구 | 다크 발표 디자인 값은 `tokens.json`에만, 덱은 `deck.json`, 렌더러는 `render.html` 하나. 영상 도구는 렌더 폴더로만 만나 같은 id를 보간 |
