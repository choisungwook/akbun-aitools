---
type: Architecture Decision Record
title: "0011 Decision records live only in knowledges/decisions"
description: "docs/adr is removed; knowledges/decisions/NNNN-slug.md holds the original decision body under OKF frontmatter, with no mirror"
tags: [decision]
generated: { by: claude-code/claude-opus-5-5, at: 2026-11-29T18:00:00Z }
---

# 결정 기록은 knowledges/decisions 한 곳에만 둔다

Scope: repo

## Decision

- 되돌리기 어려운 결정은 `knowledges/decisions/NNNN-slug.md` 한 파일에만 둔다. OKF frontmatter(`type`·`title`·`description`·`tags`·`generated`) 아래 본문은 결정 원문(`Scope`·`Decision`·`Reason`, 대부분 한국어)이다.
- `docs/adr/`는 지운다. 기존 0002·0004~0006·0008~0010의 본문은 번호를 유지한 채 옮겼다. 0007은 이미 삭제돼 있다.
- 목록은 `knowledges/decisions/index.md`이고, push 전 hook은 `docs/adr/` 대신 `knowledges/decisions/` 변경을 검사 대상으로 본다.

## Reason

`docs/adr/`의 한국어 원본과 `knowledges/decisions/`의 영어 미러가 같은 결정을 두 번 담아, 결정 하나를 고칠 때마다 두 파일과 두 목록을 함께 고쳐야 했다. 미러는 요약이라 버린 대안·트레이드오프가 빠지기도 했다. 사용자가 단일 원천 소스를 요구했다.

버린 대안: 영어 미러만 남기기(원본의 이유·트레이드오프 문장을 번역 요약하면서 잃음), 한 파일에 영어 요약과 한국어 원본을 함께 두기(같은 파일 안에서 다시 두 벌이 됨), `docs/adr/`만 남기고 knowledges에서 링크만 하기(OKF bundle이 결정을 직접 담지 못하고 경로가 bundle 밖으로 나감).

트레이드오프: knowledges bundle의 다른 concept는 영어인데 결정 본문은 대부분 한국어다. agent가 읽는 데는 문제가 없지만 bundle 언어가 섞인다. 이 저장소 밖의 저장소를 분석하는 skill(`akbun-analysis-git-whyandhow`)은 일반 관례인 `docs/adr/`를 계속 찾는다.
