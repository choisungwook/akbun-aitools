---
name: akbun-get-favorites
description: akbun이 인상 깊게 본 유튜브 채널·영상, 테크블로그 글 목록(favorites.jsonl)을 조회하거나 새 항목을 추가한다. '인상 깊었던 채널 보여줘', '즐겨찾기에 이 채널 추가해줘' 같은 요청에 쓴다.
disable-model-invocation: true
---

# akbun-get-favorites

## 데이터

목록은 이 skill 폴더의 `favorites.jsonl` 한 파일이다. 한 줄이 한 항목이고, 필드는 아래와 같다.

| 필드 | 값 |
|---|---|
| `type` | `channel`(유튜브 채널), `video`(유튜브 영상), `post`(블로그 글), `blog`(블로그 전체) 중 하나 |
| `title` | 채널·영상·글 이름 |
| `url` | 원본 주소. 항목을 구분하는 키라 중복되면 안 된다 |
| `lang` | 콘텐츠 언어 코드(`ko`, `en`, `ja` …) |
| `tags` | 주제 태그 배열. 소문자, 하이픈 구분 |
| `note` | 왜 인상 깊었는지. 사용자가 말한 이유를 한국어 평서문으로 옮긴다 |
| `added` | 추가한 날짜 `YYYY-MM-DD` |

## 조회

1. `favorites.jsonl`을 읽는다.
2. 사용자가 말한 조건(유형, 언어, 태그, 낱말)으로 거른다. 조건이 없으면 전부.
3. `| 제목 | 유형 | 언어 | 왜 인상 깊었나 |` 표로 보여 주고, 제목은 `url` 링크로 건다. 최근 `added`가 위로 온다.

아래 명령은 태그로 거르는 예시다.

```bash
jq -c 'select(.tags | index("multilingual"))' favorites.jsonl
```

## 추가

1. 사용자가 준 URL에서 `type`을 정한다(`/@이름`·`/channel/`은 `channel`, `watch?v=`·`youtu.be/`는 `video`, 블로그 글 하나의 주소는 `post`, 블로그 첫 화면 주소는 `blog`).
2. `url`이 이미 있으면 새 줄을 넣지 않고 그 줄의 `note`·`tags`를 고친다.
3. `title`은 사용자가 준 이름, 없으면 URL의 핸들이나 페이지 제목을 쓴다. 확인할 수 없으면 핸들 그대로 둔다.
4. `note`는 사용자가 말한 이유만 쓴다. 지어내지 않는다.
5. 파일 끝에 한 줄 JSON으로 붙이고, 붙인 줄이 `jq`로 읽히는지 확인한다.

설치된 plugin 캐시가 아니라 저장소의 `plugins/akbun-learning/skills/akbun-get-favorites/favorites.jsonl`을 고쳐야 다음 배포에 남는다.
