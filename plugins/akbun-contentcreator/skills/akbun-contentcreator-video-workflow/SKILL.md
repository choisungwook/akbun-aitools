---
name: akbun-contentcreator-video-workflow
description: 유튜브 영상 한 편을 대본 인터뷰와 교정, 모션그래픽 장면 표, DaVinci Resolve 편집, YouTube 업로드 네 단계로 진행한다. 편집 준비까지는 멈추지 않고 실행하고, 사용자가 편집을 끝내면 녹음 정리, 자막, 검수를 잇는다. 업로드는 사용자가 말했을 때만 한다. 시작 전에 $HOME/Downloads에 작업 폴더를 만들고 단계마다 결과를 저장한다. 편집 준비를 뺀 각 단계는 이미 있는 skill을 그대로 부른다. "대본부터 편집 준비까지 한 번에", "영상 workflow 돌려줘", "편집 끝났어, 이어서 해줘" 요청에 사용한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-contentcreator-video-workflow

이 skill은 아래 네 단계를 순서대로 실행하기만 한다. 각 단계의 규칙은 그 단계가 부르는 skill의 `SKILL.md`에 있고 여기에 다시 쓰지 않는다. 부를 skill이 없는 편집 준비만 아래 표에 값을 적는다. skill을 부를 때 그 `SKILL.md`를 읽고 그대로 따른다.

| 순서 | 단계 | skill | 내는 것 |
|---|---|---|---|
| 1 | 대본 | [akbun-contentcreator-review-script-podo](../akbun-contentcreator-review-script-podo/SKILL.md), 이어서 [akbun-contentcreator-review-script-yuja](../akbun-contentcreator-review-script-yuja/SKILL.md) | `01-script/interview.md`, `01-script/review.md`, `01-script/script.md` |
| 2 | 장면 | [akbun-contentcreator-motion-plan](../akbun-contentcreator-motion-plan/SKILL.md) | `02-motion-plan/motion-plan.md` |
| 3 | 편집 | 아래 [편집 단계](#편집-단계)의 준비와 세 skill | Resolve 프로젝트, 편집한 타임라인과 고치기 전 복제본, 검수 표 |
| 4 | 업로드 | [akbun-davinciresolve-publish-youtube](../../../akbun-editvideo/skills/akbun-davinciresolve-publish-youtube/SKILL.md) | `render/`의 영상, `upload.md`, YouTube 업로드 |

## 시작 전에 작업 폴더를 만든다

어느 단계도 시작하기 전에 작업 폴더를 정한다. 먼저 `$HOME/Downloads`에서 같은 주제로 끝나는 폴더(`*-<주제>`)를 찾아 있으면 그 폴더를 이어서 쓴다. 없을 때만 새로 만든다. 폴더 이름은 오늘 날짜와 영상 주제를 소문자 영어와 하이픈으로 줄인 말을 잇는다. 주제는 대본에서 직접 정하고 묻지 않는다.

아래는 작업 폴더의 구조다. 세 하위 폴더를 처음에 모두 만든다.

```text
$HOME/Downloads/<YYYYMMDD>-<주제>/
├── 01-script/
├── 02-motion-plan/
└── 03-media/
```

단계가 끝날 때마다 그 단계의 결과를 위 표의 파일에 저장한다. 1단계는 인터뷰로 `01-script/script.md`를 채운 뒤 그 대본을 교정한다. 교정은 `01-script/interview.md`의 답을 재료로 쓰고 이미 답한 것을 다시 묻지 않는다. `01-script/script.md`에는 고친 대본 전문만 담는다. `[수정함]` 표시와 가정 목록은 빼고, 지적은 `01-script/review.md`에 담는다. `[미정]`이나 `[노트에 없음]`이 남아 있으면 2단계로 가지 않고 멈춰서 알린다. 다음 단계는 저장한 파일을 입력으로 읽는다. `03-media/`는 사용자가 화면 녹화, 녹음, 만든 모션그래픽 영상을 넣는 곳이다.

## 멈추지 않고 진행한다

1단계부터 편집 단계의 준비까지는 사용자 확인 없이 진행한다. skill이 그 안에서 하는 인터뷰와 끝에서 받는 확인은 그 skill의 규칙대로 한다. 사용자가 확인을 받으라고 지시한 때에만 그 지시가 가리키는 단계 뒤에서 멈추고 결과를 보인 뒤 답을 기다린다. 사용자가 결과를 고치면 저장한 파일을 고치고 고친 것을 다음 단계의 입력으로 쓴다.

2단계부터는 `01-script/script.md`의 문장을 바꾸지 않는다. 2단계는 장면 표를 저장하는 데서 끝내고 프롬프트를 생성 도구에 넘기지 않는다. 화면 체계가 정해지지 않았으면 묻지 않고 `[미정: 화면 체계]`로 두고 진행한다.

## 편집 단계

편집 단계는 아래 순서대로 한다. 준비는 skill 없이 직접 한다. 준비 뒤에는 멈춘다. 클립을 타임라인에 올리고 자르는 편집은 사용자가 하기 때문이다.

| 순서 | 실행 수단 | 하는 일 |
|---|---|---|
| 준비 | DaVinci Resolve MCP | 작업 폴더 이름의 새 프로젝트를 1920x1080으로 만들고 `03-media/`를 import한다. 프레임레이트는 가장 긴 영상에 맞춘다. 시작 타임코드가 `00:00:00:00`인 빈 타임라인 `<프로젝트 이름>-v1`을 만들고 V1 `메인 영상`, V2~V4 `덧붙임 1`~`덧붙임 3`, V5 `SUBTITLE`, A1 `레코딩`(모노, 사용자가 녹음하는 트랙), A2 `메인 소리`, A3 `여분`, A4 `효과음`, A5 `배경음악`으로 이름 붙인다. 라우드니스 기준은 -14 LUFS로 둔다. 만든 값을 다시 읽어 확인하고 저장한다. 가져온 파일이 0개면 알린다. 도중에 실패하면 반쯤 만든 프로젝트의 이름을 알리고, 사용자가 지우거나 다른 이름을 정한 뒤 다시 만든다. 같은 이름의 프로젝트가 있거나 렌더 중이면 멈추고, 열린 프로젝트는 저장했다는 답을 받은 뒤 바꾼다 |
| 녹음 정리 | [akbun-davinciresolve-narration-cleanup](../../../akbun-editvideo/skills/akbun-davinciresolve-narration-cleanup/SKILL.md) | 타임라인 컷 모드로 숨소리와 긴 쉼을 자른다. 고치기 전 복제본을 하나 남기고 사용자가 편집한 그 타임라인 안에서 고친다 |
| 자막 | [akbun-davinciresolve-make-subtitle](../../../akbun-editvideo/skills/akbun-davinciresolve-make-subtitle/SKILL.md) | 같은 타임라인에 자막과 챕터 마커를 놓는다. 문구는 실제 발화를 따르고, `01-script/script.md`는 전사에서 빠지거나 틀린 낱말을 찾는 데만 쓴다 |
| 검수 | [akbun-video-postedit](../../../akbun-editvideo/skills/akbun-video-postedit/SKILL.md) | 같은 타임라인을 고치지 않고 검수 표로 보고한다 |

프레임레이트는 타임라인을 만들면 잠기고 메인 영상에서 정해진다. 그래서 `03-media/`에 영상이 없으면 준비를 실행하지 않고 멈춰서, 메인 영상을 넣어 달라고 하거나 프레임레이트를 묻는다.

준비가 끝나면 작업 폴더 경로, 저장한 파일 목록, 만든 프로젝트 이름을 알리고, 편집이 끝나면 다시 불러 달라고 말한다. 사용자가 편집을 끝냈다고 하면 녹음 정리부터 검수까지 잇는다. 그 안에서 각 skill이 사용자에게 묻는 질문에서만 멈춘다.

검수 표를 내면 멈추고 사용자가 고칠 항목을 고르게 한다. 고른 항목은 표의 "고칠 skill"로 고친다.

## 업로드는 따로 한다

4단계는 편집 단계에 이어서 실행하지 않는다. 사용자가 업로드를 말했을 때만 실행한다.

## 이미 끝낸 단계는 건너뛴다

사용자가 확정됐다고 말한 대본은 `01-script/script.md`에 그대로 저장하고 2단계부터(그 밖의 대본은 1단계의 재료다), 장면 표를 주면 `02-motion-plan/motion-plan.md`에 저장하고 편집 단계부터 시작한다. 작업 폴더 이름의 Resolve 프로젝트가 이미 있고 사용자가 편집을 끝냈다고 말했으면 편집 단계의 녹음 정리부터다. 말하지 않았으면 편집이 끝났는지 묻는다. 어느 단계부터인지 알 수 없으면 1단계부터 시작한다.
