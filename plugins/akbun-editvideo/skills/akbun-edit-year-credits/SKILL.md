---
name: akbun-edit-year-credits
description: 한 해를 돌아보는 recap 영상을 DaVinci Resolve 타임라인으로 만든다. 검은 바탕 왼쪽에 사용자의 사진·영상이 짧게 끊겨 바뀌고, 오른쪽에 한 해 동안 한 일이 영화 엔딩 크레딧처럼 가운데 정렬 명조 글로 일정하게 올라가다 마지막 줄이 화면 가운데에서 멈춘다. 머리말은 굵은 고딕 한 줄이다. 크레딧·머리말은 Text+, 사진·영상은 별도 트랙 클립이라 Edit 페이지에서 바로 고친다. "한 해 recap 영상", "연말 결산 영상 템플릿", "엔딩 크레딧처럼 올해 한 일", "year credits로 만들어줘" 요청에 사용한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-edit-year-credits

한 해의 사진·영상을 넘기며, 그해 한 일을 영화가 끝날 때처럼 조용히 올려 보낸다. 크레딧은 "끝까지 봐 준 사람에게 하는 인사"라서 크게 외치지 않는다. 가늘고 작은 명조, 느린 일정한 속도, 위아래가 어둠으로 녹는 글 영역이 그 분위기를 만든다.

## 무엇을 정할 때 어느 파일

| 정할 것 | 파일 |
|---|---|
| 색·글꼴·글자 크기·자산 상자와 글 영역·컷 길이·스크롤 속도·멈춤 길이·검사 기준값 | [references/style.json](references/style.json) |
| spec JSON의 키 | [references/spec.md](references/spec.md) |
| 검사, Resolve 타임라인 만들기 | [scripts/year_credits.py](scripts/year_credits.py) |
| 정답 예시 spec | [references/example/spec.json](references/example/spec.json) |

spec을 검사하고(Resolve 없이) 통과하면 Resolve에 새 타임라인을 만드는 명령이다. 이 skill 디렉터리에서 돌린다.

```bash
uv run --no-project --python 3.12 scripts/year_credits.py check <작업 폴더>/spec.json --fps <타임라인 fps>
uv run --no-project --python 3.12 scripts/year_credits.py build <작업 폴더>/spec.json
```

외부 스크립팅이 막혀 있으면 Resolve MCP `run_script_unsafe`에서 `runpy.run_path("<이 skill>/scripts/year_credits.py")["build"](resolve, "<spec.json>")`로 같은 함수를 부른다.

## 순서

입력은 사진·영상 파일 목록과 그해 한 일이다. spec은 `<작업 폴더>/spec.json`에 두고 자산 경로는 그 폴더 기준으로 쓴다. 작업 폴더는 사용자가 준 자산이 있는 폴더다.

1. **자산 고르기**: 사용자가 준 파일만, 준 순서대로 쓴다. 순서를 말하지 않았으면 파일 이름 순이다. 영상은 쓰고 싶은 순간을 들었으면 그 초를 `in`에 쓴다. `in` + 컷 길이가 영상 길이를 넘으면 그 컷이 짧게 들어가 `build`가 "확인 필요"로 알린다.
2. **크레딧 쓰기**: 한 일을 문단으로 묶는다. 한 문단은 주제(일·배움·사람·생활 등)가 같은 일 1~4줄이고, 그 주제의 일이 하나뿐이면 1줄 문단이다. 한 줄은 사용자 말을 명사로 끝나게 줄인 짧은 구(예: "새벽 세 시의 장애 알림")이고 숫자는 사용자가 쓴 그대로 둔다. 마지막 문단만 문장 한 줄이다. 사용자가 인사·다짐을 말했으면 그것, 아니면 "고맙습니다"처럼 사실을 더하지 않는 인사를 쓴다. 사용자가 말하지 않은 일·수치·이름·계획은 만들지 않는다.
   머리말은 사용자가 준 말, 없으면 올해 연도(예: `2026`)다.
3. **길이 정하기**: 배경음악이 있으면 그 길이(초)를 `seconds`에, 없으면 비워 둔다(자산 수 × `cut_seconds`). 컷은 전체 프레임을 자산 수로 나눈 같은 길이이고, 나머지 프레임은 앞 컷부터 1프레임씩 더한다.
4. **검사**: `--fps`는 Resolve 프로젝트의 타임라인 fps(모르면 30)다. `build`는 프로젝트 fps로 같은 검사를 다시 돌린다. `check`가 100%가 될 때까지 spec을 고친다. 스크롤이 빠르면 `seconds`를 늘리거나 줄을 줄이고, 줄 폭이 넘치면 그 줄을 짧게 쓰거나 둘로 나눈다. 컷이 짧거나 길면 자산 수나 `seconds`를 바꾼다.
5. **만들기**: 사용자 프로젝트에서 `build`. 새 타임라인 하나만 만들고 기존 타임라인은 건드리지 않는다. V1 `CREDITS`에 Text+ 클립 하나(Template 노드 = 크레딧, `글자_머리말` = 머리말, `마스크_크레딧` = 위아래 흐림), V2 `ASSETS`에 자산 컷이 놓인다. 자산은 상자 안에 비율을 지켜 들어가므로 세로 사진은 상자 가운데에 좁게 선다.
6. **확인**: 처음·가운데·끝 프레임을 렌더하거나 MCP `get_image`로 보고, 머리말 글자가 빈 상자로 나오지 않는지, 마지막 줄이 끝에서 가운데에 멈췄는지 본다.

## 고칠 때

- 크레딧 글은 Edit 페이지 Inspector의 Text+ 글 칸에서 바로 고친다. 줄 수가 바뀌면 멈추는 자리가 어긋나므로 spec을 고쳐 새 이름으로 다시 `build`한다.
- 컷 길이를 손으로 바꾼 뒤에도 크레딧은 클립 길이와 따로 돈다. 전체 길이를 바꾸면 다시 `build`한다.
- 자산 위치·크기는 클립 Inspector의 Transform(Zoom·Position)이다. 바꾸면 모든 컷을 같은 값으로 맞춘다.

결과로 타임라인 이름·fps·길이, `check` 표, 확인한 프레임을 보고한다. 재생·청취로 확인하지 못한 것은 따로 적는다.
