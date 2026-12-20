# 영상 편집 스킬 사용자 매뉴얼

이 문서는 `akbun-editvideo` 플러그인의 스킬을 어떤 상황에 고르고, 각 스킬이 어떤 문제를 해결하는지 안내한다. 실제 작업 지침과 세부 조건은 연결된 `SKILL.md`가 기준이다.

영상·Resolve 용어는 [용어사전](terms_editvideo.md)을 참고한다.

스킬은 이름을 직접 불러 사용할 수 있다. 예: `$akbun-davinciresolve-make-subtitle`.

## 스킬 이름 변경

다음 스킬은 새 호출명으로 사용한다.

| 이전 이름 | 새 호출명 |
|---|---|
| `akbun-edit-hanji` | `$akbun-edit-collage` |
| `davinciresolve-narration-cleanup` | `$akbun-davinciresolve-narration-cleanup` |
| `explainer-dark-diagram` | `$akbun-davinciresolve-explainer-dark-diagram` |

## 어떤 흐름을 고를까

| 상황 | 시작할 스킬 | 해결하는 문제와 동작 |
|---|---|---|
| 어두운 다이어그램 스타일로 설명 영상을 만들고 녹음에 맞추고 싶음 | [akbun-davinciresolve-explainer-dark-diagram](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer-dark-diagram/SKILL.md) | 대본을 읽기 시간 기준으로 장면화하고 자막 트랙을 보며 녹음하게 한다. 녹음 후 테이크를 내용으로 장면에 배정해 장면 길이·등장 시점·자막을 실제 목소리에 맞춘다. |
| 대본으로 그림이 자막에 맞춰 튀어나오는 설명 영상을 만들고, 색 조합·도형 스타일을 고르고 싶음 | [akbun-davinciresolve-explainer](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/SKILL.md) | akbun-draw-explain-sora로 장면 그림을 등장 단위 레이어로 만들고, 장면마다 Fusion 클립 하나에서 팝·자라기·페이드·펀치 인으로 움직인다. 발광·후광 없이 색 대비로 강조하고, 코드는 `cat` 프롬프트가 있는 터미널 카드로 보여 준다. `#202020` 단색 배경 위 하드 컷과 Pretendard 자막 트랙(Position Y 85)을 쓴다. |
| 발표 덱(akbun-presentation)의 단계 슬라이드를 움직이는 설명 영상으로 만들고 싶음 | [akbun-edit-deck-motion](../plugins/akbun-editvideo/skills/akbun-edit-deck-motion/SKILL.md) | 디자인 원천이 export한 렌더 폴더에 시간표만 입힌다. 같은 id 요소는 위치를 보간하고 새 요소는 교차 페이드, 슬라이드가 바뀌면 배경을 거쳐 넘어간다. edit.json·SRT·video.html·콘택트 시트를 만들고, MP4와 Resolve 내보내기는 영상 내보내기 앱이 한다. |
| 설명 영상 편집을 시작하기 전에 프로젝트를 준비하고 싶음 | [akbun-davinciresolve-prepare](../plugins/akbun-editvideo/skills/akbun-davinciresolve-prepare/SKILL.md) | 새 프로젝트를 1920x1080으로 만들고 폴더를 import한 뒤, 메인 영상·덧붙임 3개·SUBTITLE 비디오 트랙과 메인 소리·후시녹음·여분·효과음·배경음악 오디오 트랙에 이름을 붙인 빈 타임라인을 만든다. 프레임레이트는 가장 긴 영상에 맞추고 같은 이름의 프로젝트가 있으면 멈춘다. |
| 녹음의 숨소리와 빈 시간을 덜어 내고 싶음 | [akbun-davinciresolve-narration-cleanup](../plugins/akbun-editvideo/skills/akbun-davinciresolve-narration-cleanup/SKILL.md) | 주파수 프로필로 숨소리를 찾아 지우고 긴 쉼을 줄인 장면별 음성 파일과 지운 구간 보고서를 만든다. 직접 편집한 타임라인이면 같은 판정으로 녹음·화면 녹화 클립을 잘라 새 판에 잇는다. 애매한 구간은 남긴다. |
| 편집한 영상의 음악·효과음을 장면 감정에 맞춰 설계하고 직접 믹스하고 싶음 | [akbun-edit-sound-design](../plugins/akbun-editvideo/skills/akbun-edit-sound-design/SKILL.md) | 먼저 사운드 소스를 구할 도구(Epidemic Sound MCP, 로컬 폴더)와 편집 도구(Resolve, ffmpeg)를 묻는다. 장면마다 감정을 정하고 같은 조의 음악 조각·패드·라이저·히트와 붐·우쉬·앰비언스·폴리·침묵을 plan.json 층으로 쌓은 뒤, 레벨·조 검사, 역할별 stem과 -14 LUFS 마스터·합본을 만들고 Resolve에는 역할별 오디오 트랙으로 올린다. |
| 한 단계만 처리하고 싶음 | 아래의 해당 작업별 스킬 | 필요한 채도·자막·오디오·출력만 따로 요청한다. |

## 시나리오별 사용 순서

아래는 실제 요청의 시작점이다.

| 상황·준비된 입력 | 시작과 이어지는 스킬 | 받게 되는 결과·직접 확인할 부분 |
|---|---|---|
| 완성한 가로 영상에서 Shorts 후보 추출 | `davinciresolve-youtube-shorts` | 별도 세로 후보, 원래 오디오 처리 보존. 잘린 말·음악 tail·세로 구도 확인 |

## 말소리 있는 개발자 영상

### 촬영 후 편집 흐름

촬영 후에는 아래 스타일·자막 스킬을 필요한 작업별로 고른다.

| 편집할 문제 | 스킬이 하는 일 |
|---|---|
| 프로젝트 진행이나 개발자 일상을 기록 | [davinciresolve-style-project](../plugins/akbun-editvideo/skills/davinciresolve-style-project/SKILL.md): 목표·장애·선택·결과의 변화를 화면과 내레이션으로 보여준다. |

## 색보정은 무엇을 고를까

채도 스킬은 Color 페이지의 `SAT` 라벨 노드에만 쓴다.

| 보이는 문제 또는 요청 | 스킬과 동작 |
|---|---|
| 변환·대비 후 색이 약함 | [akbun-davinciresolve-saturation](../plugins/akbun-editvideo/skills/akbun-davinciresolve-saturation/SKILL.md): 측정값이 낮은 클립의 채도만 보충한다. 채도를 낮추는 작업은 하지 않는다. |

## 그래픽, 출력

| 필요 | 스킬과 동작 |
|---|---|
| 웹 페이지·GitHub 저장소를 둘러보며 요소를 짚기 | [akbun-edit-page-tour-lilac](../plugins/akbun-editvideo/skills/akbun-edit-page-tour-lilac/SKILL.md): 2배 스크린샷을 창 카드에 넣고 카메라가 요소마다 짧게 다가가 머물며 연보라 형광펜·외곽 상자로 짚는 전체 화면 장면을 만든다. 본편을 밀지 않는 새 트랙에 놓고, 노드 라벨로 Fusion 페이지에서 위치·색을 고친다. |
| 공식문서 여러 개를 책상 위 인쇄물처럼 한 장씩 넘기며 인용 문장에 빨간 표시와 이유 글 | [akbun-edit-docflip](../plugins/akbun-editvideo/skills/akbun-edit-docflip/SKILL.md): 문서 캡처, 좌표 격자로 문장 상자 고르기, 검사·4장 스케치 승인 뒤 초당 8장 끊김 mp4 렌더 |
| 공식문서의 인용 문단을 신문 기사 조각처럼 바꿔 형광펜으로 가리키기 | [akbun-edit-newsprint](../plugins/akbun-editvideo/skills/akbun-edit-newsprint/SKILL.md): 문서 캡처, 흑백 잉크로 바꾼 기사를 깊이 있는 신문 지면에 배치, 형광펜·빨간 펜, 여러 문서의 같은 낱말 매치컷, 인터뷰에서 고른 화면 이동·확대만 쓰고 검사·4장 스케치 승인 뒤 초당 12장 끊김 mp4 렌더 |
| 말과 그림의 속도가 다르거나 한 장면에서 무엇을 봐야 할지 불분명할 때 | [akbun-edit-collage](../plugins/akbun-editvideo/skills/akbun-edit-collage/SKILL.md)는 경력 1년 이상 엔지니어를 기본 독자로 삼는다. 단색 바탕에 실제 발화에 맞춰 종이 오림의 시차, 전문가 근거와 비교 그래프로 질문을 풀고 첫 장면에서 답을 확인한다. 제목과 부제는 발표하듯 이어 말하고 대사만 흰 글자와 부드러운 그림자로 구분한다. 새 장면은 akbun-draw의 공용 SVG 렌더러를 쓰며 Kubernetes 리소스는 내장한 공식 도형부터 찾는다. 소리 사용 여부·음원·편집 도구를 먼저 묻는다. 시청용 MP4와 별도로 Resolve에서는 주제마다 타임라인을 만든다. 영상 컷, 제목·부제·대사, 녹음·음악·효과·현장음을 따로 편집할 수 있고 검은 화면이 보이면 원본과 합성, 뷰어 배율을 점검한다. 이전 장면 파일도 열 수 있다. |
| 여러 글·게시물·이슈를 겹쳐 보여주며 구절 짚기 | [akbun-edit-quote-cards-lilac](../plugins/akbun-editvideo/skills/akbun-edit-quote-cards-lilac/SKILL.md): 실제 출처 스크린샷 카드 2~4장을 겹쳐 쌓고 읽는 구절에 형광펜을 쓸어 칠한다. |
| 한 해를 돌아보는 recap 영상을 엔딩 크레딧처럼 | [akbun-edit-year-credits](../plugins/akbun-editvideo/skills/akbun-edit-year-credits/SKILL.md): 사진·영상 목록과 그해 한 일을 spec.json에 적으면 새 타임라인을 만든다. 검은 바탕 왼쪽 상자에 자산이 같은 길이로 끊겨 바뀌고(V2 `ASSETS`), 오른쪽에 가운데 정렬 명조 크레딧이 일정한 속도로 올라가 마지막 줄이 화면 가운데에서 멈춘다(V1 `CREDITS` Text+ 한 클립). `check`가 컷 길이·줄 폭·스크롤 속도를 먼저 검사한다. |
| 화면 녹화 없이 설치·사용 명령을 터미널에 타이핑하는 장면 | [akbun-edit-terminal-typing](../plugins/akbun-editvideo/skills/akbun-edit-terminal-typing/SKILL.md): 명령·출력·주석을 spec.json에 적으면 숯색 배경 검은 창에 금색 프롬프트로 한 글자씩 타이핑하는 mp4를 만든다. 명령은 실행하지 않고 출처에 있는 출력만 쓰며, 내레이션은 만들지 않는다. |
| 터미널·AI 도구 화면 녹화에 주석 달기 | [akbun-draw-code-nari](../plugins/akbun-draw/skills/akbun-draw-code-nari/SKILL.md): 실제 녹화를 어두운 창 카드에 넣고 오류 줄 옆에 노란 손그림 화살표·라벨, 토큰 하이라이트를 붙인다. 출력을 지어내지 않는다. |
| 내레이션 영상의 사진·영상 컷을 모션그래픽으로 바꾸기 | [akbun-davinciresolve-motion-stamp](../plugins/akbun-editvideo/skills/akbun-davinciresolve-motion-stamp/SKILL.md): 레퍼런스 영상의 스타일을 분석하고 장면마다 내레이션 내용에 맞춰 카드·칩·숫자 타일·도장·막대그래프 배치를 정한다. ProRes 4444 알파 MOV로 렌더해 복제한 타임라인에 놓고 전환·효과음까지 넣는다. 화면에는 자막과 다른 키워드·숫자만 쓴다. |
| 자막·챕터 제목 넣기, 재사용 자막 템플릿 만들기 | [akbun-davinciresolve-make-subtitle](../plugins/akbun-editvideo/skills/akbun-davinciresolve-make-subtitle/SKILL.md): 자막 Text+는 본편과 마커를 밀지 않고 `SUBTITLE` 트랙에 놓는다. 외형 지정이 없으면 하단 중앙의 정적 Cinema를 사용하고, 요청 시 타이핑·키워드·밑줄·원을 만든다. DRFX를 Downloads에 생성하고 macOS 설치법을 안내한다. |
| 직접 편집한 타임라인을 업로드 전에 검수하기 | [akbun-video-postedit](../plugins/akbun-editvideo/skills/akbun-video-postedit/SKILL.md): 숨소리·쉼·필러, 끊긴 컷, 구간별 음량, 배경음악 볼륨과 끝 위치, 자막(한 줄·시제·빠진 단어·동기), 챕터 마커, 화면 속 민감정보를 보고 시각·근거·고칠 skill이 붙은 표로 보고한다. 타임라인은 고치지 않는다. |
| 완성한 타임라인을 Resolve에서 바로 YouTube에 올리기 | [akbun-davinciresolve-publish-youtube](../plugins/akbun-editvideo/skills/akbun-davinciresolve-publish-youtube/SKILL.md): Deliver 페이지의 YouTube 업로드로 렌더하고 제목·설명(마커 목차)·공개 범위·카테고리를 채운 뒤 렌더 큐의 Upload completed까지 확인한다. 다시 올리면 기존 영상을 덮어쓰지 않고 새 영상이 생긴다. |
| YouTube Shorts 후보 만들기 | [davinciresolve-youtube-shorts](../plugins/akbun-editvideo/skills/davinciresolve-youtube-shorts/SKILL.md): 선택한 타임라인에서 세로 영상 후보를 만들고 원본과 오디오 구성을 보존한다. |

### 창 카드 장면 사용 (page-tour, quote-cards, terminal-callout)

대본과 스크린샷(또는 터미널 녹화)을 주고 스킬을 부른다. 예: “이 저장소 스크린샷으로 대본 2문장에 맞춰 이름·폴더 목록을 차례로 짚어줘.” 얼굴 화면은 넣지 않는다.

1. AI agent가 대본을 초당 6.5음절로 읽는다고 보고 신호 단어마다 등장 시각을 잡아 장면 표와 `plan.json`을 만든다.
2. 작업 타임라인을 복제하고 본편보다 위의 새 트랙에 단색 캔버스 클립을 놓은 뒤, 그 클립의 Fusion에 `FRAME_01`·`SHOT_01`·`MARK_01`·`CARD_01_LAYOUT`·`CAMERA` 같은 이름의 노드를 만든다. 다른 트랙의 클립·마커가 그대로인지 자동으로 대조한다.
3. 녹음 뒤에는 Resolve 전사·SRT·Whisper의 단어 시각으로 plan의 시각만 고치고 `retime`으로 다시 맞춘다. 직접 옮긴 표시·카드 위치와 색은 그대로 남는다.
4. 위치·색·크기는 Fusion 페이지에서 해당 노드의 Inspector로 고친다. 기본(캔버스 클립) 모드에서는 이 값들이 Edit 페이지 Inspector에 나오지 않는다(21.1.1 실측).
5. Edit 페이지 Inspector에서 바로 고치고 싶으면 “Edit Inspector에서 고칠 수 있게 만들어줘”라고 요청한다. 장면이 장면 전용 타임라인 끝에 Fusion 타이틀로 붙고, 클립을 고르면 Inspector → Video → Title 탭에 표시 색·위치·폭·높이, 카드 위치·크기, 주석 글자·위치가 나온다. 대신 장면을 본편 타임라인으로 직접 복사해 붙여야 하고, 녹음 후에는 시각만 다시 맞추는 대신 장면을 다시 만든다. 자세한 노드 표와 절차는 [fusion-cards 참조](../plugins/akbun-editvideo/skills/akbun-edit-page-tour-lilac/references/fusion-cards.md)에 있다.

검증 프레임은 `grab`이 클립 구간을 Deliver 렌더 잡으로 한 번 렌더해 뽑는다. Fusion 노드 하나를 직접 렌더하는 `grab --tool`은 프레임마다 "Render completed!" 창을 남기고, 이 창이 열려 있으면 다음 편집 API가 실패하므로 꼭 필요할 때만 쓰고 창을 닫는다.

## 측정·촬영 규칙을 읽는 법

- devtalk는 주 음성(내레이션)을 화면과 구분하며 주장 문장을 두 번 녹음할 의무가 없다. 컷 수·샷 길이는 출발점이고 이야기의 pause·자료 읽기 시간을 보존한다. 그래픽 도구가 미정이면 아이디어를 유지하고 다른 편집을 진행한다.

## 버전과 세부 절차

이 매뉴얼은 스킬 선택을 돕는 안내서다. DaVinci Resolve AI Assistant 2026.9 기준으로 사용하며, 특정 버전·도구·스크립트 조건, 입력 확인, 되돌리기, 검증 방법은 각 스킬의 `SKILL.md`에서 확인한다. 그래픽 제작 도구를 아직 선택하지 않았다면 기획 단계에서는 그래픽 아이디어만 정리하고, 도구를 정한 뒤 해당 제작 스킬을 사용한다.

## 재사용 자막 템플릿

`$akbun-davinciresolve-make-subtitle`에 문구·표시 시간을 준다. 외형 지정이 없으면 `Akbun Cinema`가 기본이다. 하단 중앙·흰 글자·검은 외곽선이며 애니메이션·효과음은 없다. Source Han Sans KR Regular, 한 줄(약 32자)을 사용하고 대표 자막의 가독성을 확인한다. 타이핑·키워드를 요청하면 참고 영상/구간을 줄 수 있다. AI가 `/tmp`에 직접 캡처해 글자 공개 순서·정렬·색을 분석한다. 문장형 `Akbun Typewriter`와 큰 세리프 키워드형 `Akbun Keyword`는 Text+·도형으로 구성해 문구와 강조를 다시 편집할 수 있다.

템플릿만 요청하면 `~/Downloads/Akbun-Caption/<내용해시>/`의 `.drfx`·setting 3개·`readme.md` 사용설명서를 받는다. Finder에서 더블클릭해 Resolve에 설치하고 Edit → Effects → Titles에서 찾아 본편 위의 별도 비디오 트랙에 드래그한다. 이 설치는 다음 프로젝트에도 유지되며 폰트는 별도다. 원본 패키지는 백업한다.

Inspector에서 문구·위치·크기와 밑줄/원의 Visibility를 조절한다. 문장형 Reveal Duration은 클립 길이에 대한 비율이며 기본 0.65다. 타이핑·키워드의 글꼴은 오뮤 다예쁨체·나눔명조를 기본으로 확인하고 OFL 대안으로 나눔손글씨 펜을 안내한다. 문구 변경 뒤 강조 위치는 다시 맞춘다. Epidemic Sound 연결이 안 되면 효과음의 분·초·길이·검색어·오디오 트랙을 채팅으로 받는다.

"자막 트랙", "SRT", "렌더 시 자막 굽기"를 말하면 Text+ 대신 Resolve Subtitle 트랙을 쓴다. 전사를 표준어로 다듬되 시제는 발화 그대로 두고, 자막은 한 줄(약 32자)로 최소 3초·최대 5초 표시한다. Track 스타일(Gmarket Sans Medium, 자막 중심이 하단에서 10~15% 위, 반투명 검정 배경)을 트랙 전체에 적용한다. 편집된 타임라인에 SRT를 넣으면 끝에 붙으므로 `MoveItems`로 제자리에 옮기고, 컷을 바꾸면 단어 전사를 새 컷에 다시 매핑해 SRT를 교체한다. 중첩 타임라인을 쓰면 내부 타임라인 자막은 지워 이중 burn-in을 막는다.

호출명 변경: `davinciresolve-caption-template`·`akbun-davinciresolve-caption-template`·`akbun-davinciresolve-make-caption` → `akbun-davinciresolve-make-subtitle`. 여행 자막 `davinciresolve-subtitle-travelnote`와 대사 자막 `davinciresolve-subtitle-devtalk`는 이 스킬로 합쳤다. 이전 호출명 대신 새 이름을 사용한다.

## 대본에서 설명 영상 만들기

[akbun-davinciresolve-explainer](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/SKILL.md)은 누가 만들어도 같은 결과가 나오게 설계했다. 장면은 JSON spec(무엇을, 어느 순서로, 언제)으로만 쓰고, 모양·색·배치는 `references/`의 jsonl 라이브러리가 정한다. `scripts/scene.py`가 SVG·레이어 PNG·Fusion comp를 만들고 검사표로 채점한다. 호출할 때 색 조합(`night` 기본, `apple-orchard`, `fiery-ocean`)과 도형 스타일(`gouache`)을 고른다. akbun 다크 발표 디자인처럼 다른 디자인은 디자인 원천의 토큰으로 만든 외부 디자인 파일(`scene.py design-from-tokens`)을 spec `theme.design`으로 받는다. 모든 장면이 고른 팔레트의 단색 배경이고, 사람은 얼굴 없는 실루엣(큰 원 머리 + 반원 몸통)이다. 강조는 점선 상자와 펀치 인으로만 하고, 코드는 `$ cat <파일>` 프롬프트와 실제 줄만 담은 터미널 카드로 보여 준다. 장면 전환은 하드 컷이다.

예: `$akbun-davinciresolve-explainer 이 대본을 fiery-ocean 색으로 장면을 나눠 Resolve 타임라인으로 움직여줘.`

1. 대본을 장면 spec(자막·레이어·등장 시점·펀치 인)으로 나누고 확인받는다. 등장 시점은 그 대상을 말하는 자막의 시작 시각이다.
2. `scene.py build`로 장면마다 SVG와 레이어 PNG를 만들고 `scene.py check`로 채점한다. 장면별·장면 사이 점수가 모두 95% 이상이어야 다음으로 간다.
3. `scene.py comp`로 만든 comp를 Fusion 클립에 넣는다. Edit 페이지 Inspector에서 레이어별 보이기·등장 시점과 펀치 인 시점·배율을 고친다.
4. 장면을 다 넣은 뒤 자막 트랙 잠금을 풀고, 자막 스타일(Pretendard Medium 42, 팔레트 SUB 색, 외곽선 0, Position Y 85)을 Inspector → Track 탭으로 맞춘다.
5. 스킬을 고치면 서로 다른 주제 5개를 새 agent로 만들어 모두 95% 이상인지 본다(`references/testing.md`).

## 발표 덱을 움직이는 설명 영상으로 (deck-motion)

[akbun-edit-deck-motion](../plugins/akbun-editvideo/skills/akbun-edit-deck-motion/SKILL.md)은 움직임과 타이밍만 맡는다. 색·배치·그리기는 디자인 원천(akbun-presentation)의 렌더 폴더가, 프레임 렌더·MP4·Resolve 내보내기는 영상 내보내기 앱이 맡는다. 보간 규칙은 `scripts/motion.js` 하나에만 있어 영상 앱도 그 파일을 그대로 쓴다.

예: `$akbun-edit-deck-motion 이 발표 덱 렌더 폴더를 단계마다 자막에 맞춰 움직이는 영상 편집본으로 만들어줘.`

1. akbun-presentation에서 `deck.py export`로 렌더 폴더를 만든다.
2. `motion.py plan`으로 시간표 초안(머무는 시간 = 자막 글자 수 ÷ 초당 7자 + 1초, 전환 0.8초·슬라이드 사이 0.5초)을 만들고 필요하면 고친다.
3. `motion.py check`로 페이지와 시간을 검사하고, `motion.py sheet`로 전환과 머무는 구간 프레임을 한 장에 모아 본다.
4. `motion.py srt`로 자막을, `motion.py build`로 영상 앱에 넘길 편집 폴더를 만든다.

## 설명 영상을 녹음에 맞추기 (dark-diagram)

[akbun-davinciresolve-explainer-dark-diagram](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer-dark-diagram/SKILL.md)은 장면 빌드 방식을 공통 Resolve 구현에서 가져오고 스타일과 녹음 맞춤 흐름을 정한다. 배경 `#202020`에 색으로 역할을 나눈 글자와 화살표를 기본으로 그리고, 구분·포함·색 전환이 필요한 실제 대상만 둥근 박스·영역으로 감싼다. 선 아이콘·터널·패킷을 더하고, 요소는 살짝 커지며 등장하고 장면은 천천히 확대된다. 왼쪽 위에 챕터 이름·장면 부제목·주황 결론 한 줄을 두고 화면 아래는 자막 자리로 비운다.

예: `$akbun-davinciresolve-explainer-dark-diagram 이 주제로 대본과 장면을 만들고, 내가 녹음하면 녹음에 맞춰 다시 그려줘.`

1. 대본(md·srt)과 장면을 만든다. 장면 길이는 초당 5.0음절에 15% 여유다.
2. 자막 트랙 `대본`을 먼저 넣고 장면을 배치한다. 자막 글꼴·위치는 Inspector → Track 탭에서 Gmarket Sans Medium 28, Position Y 110으로 바꾼다.
3. 사용자가 A1에 녹음한다. 대본과 다르게 말해도 된다.
4. 녹음 원본 타임라인을 보존하고, 임시 타임라인에서 음성 인식을 돌려 테이크를 내용으로 장면에 배정한다. 실제 사례·특정 조직을 가리키는 문장은 기본으로 빼고 보고한다. 녹음에서 말하지 않은 장면은 빼는 쪽을 기본으로 제안한다.
5. [akbun-davinciresolve-narration-cleanup](../plugins/akbun-editvideo/skills/akbun-davinciresolve-narration-cleanup/SKILL.md)으로 장면별 음성을 만들고, 장면 길이·등장 시점·자막을 실제 목소리에 맞춰 타임라인을 다시 만든다.
6. 효과음과 챕터 마커를 넣는다. 챕터 마커는 장면 메모 마커와 다른 색으로 두고, 0:00 시작·3개 이상·각 10초 이상을 검사한 뒤 매번 마지막에 다시 단다.
7. 첫 렌더 전에 자막을 화면에 구울지 자막 파일로 올릴지, 업로드 채널·카테고리·공개 범위를 한 번에 정한다. 업로드는 YouTube 렌더 프리셋 job으로 하고, 제목·설명·챕터를 채운 설정은 렌더 프리셋으로 저장해 다시 쓴다. 업로드 완료는 Resolve 로그로 확인한다.

## 녹음 숨소리·쉼 정리

[akbun-davinciresolve-narration-cleanup](../plugins/akbun-editvideo/skills/akbun-davinciresolve-narration-cleanup/SKILL.md)은 숨소리를 대역별 레벨로 판정한다. 1~6kHz에 소음이 있고 목소리 배음(70~300Hz)이 없으며 8kHz 이상이 약한 0.12~0.8초 구간이 유성음과 떨어져 있으면 숨소리다. 들리는 숨소리 시각을 알려 주면 그 구간을 재서 규칙을 확인하고 녹음 전체에 다시 적용한다.

예: `$akbun-davinciresolve-narration-cleanup 02:25:02~02:25:10이 숨소리야. 이 주파수로 녹음 전체 숨소리를 지우고 긴 쉼도 줄여줘.`

0.3초 넘는 쉼은 0.27초로 줄이고 장면 사이에는 약 0.6초의 숨고르기를 남긴다. 결과는 장면별 -16 LUFS wav와 지운 구간 보고서다. 녹음이나 목소리가 든 화면 녹화를 타임라인에 직접 편집해 두었다면 타임라인 컷 모드를 쓴다. 같은 판정의 남길 구간(`--fps`의 `frames`)으로 클립을 잘라 새 판에 잇기 때문에 영상과 소리가 함께 잘리고, 자르기로는 소리를 줄일 수 없어 남긴 쉼 안의 숨소리도 잘라 낸다. 필러("그", "이제" 등)는 전사에서 후보를 보여 주고 확정한 것만 지우며, 음량은 클립 볼륨으로 -16 LUFS에 맞춘다. 원본 녹음은 수정하지 않으며, 스펙트로그램 확인은 직접 듣기를 대신하지 않는다.
