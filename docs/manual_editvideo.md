# 영상 편집 스킬 사용자 매뉴얼

이 문서는 `akbun-editvideo` 플러그인의 스킬을 어떤 상황에 고르고, 각 스킬이 어떤 문제를 해결하는지 안내한다. 실제 작업 지침과 세부 조건은 연결된 `SKILL.md`가 기준이다.

영상·Resolve 용어는 [용어사전](terms_editvideo.md)을 참고한다.

스킬은 이름을 직접 불러 사용할 수 있다. 예: `$akbun-davinciresolve-make-subtitle`.

## 스킬 이름 변경

다음 스킬은 새 호출명으로 사용한다.

| 이전 이름 | 새 호출명 |
|---|---|
| `davinciresolve-narration-cleanup` | `$akbun-davinciresolve-narration-cleanup` |
| `explainer-dark-diagram` | `$akbun-davinciresolve-explainer-dark-diagram` |

## 어떤 흐름을 고를까

| 상황 | 시작할 스킬 | 해결하는 문제와 동작 |
|---|---|---|
| 어두운 다이어그램 스타일로 설명 영상을 만들고 녹음에 맞추고 싶음 | [akbun-davinciresolve-explainer-dark-diagram](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer-dark-diagram/SKILL.md) | 대본을 읽기 시간 기준으로 장면화하고 자막 트랙을 보며 녹음하게 한다. 녹음 후 테이크를 내용으로 장면에 배정해 장면 길이·등장 시점·자막을 실제 목소리에 맞춘다. |
| 대본으로 그림이 자막에 맞춰 튀어나오는 설명 영상을 만들고, 색 조합·도형 스타일을 고르고 싶음 | [akbun-davinciresolve-explainer](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/SKILL.md) | akbun-draw-explain-sora로 장면 그림을 등장 단위 레이어로 만들고, 장면마다 Fusion 클립 하나에서 팝·자라기·페이드·펀치 인으로 움직인다. 발광·후광 없이 색 대비로 강조하고, 코드는 `cat` 프롬프트가 있는 터미널 카드로 보여 준다. 고른 팔레트의 단색 배경 위 하드 컷과 Pretendard 자막 트랙(Position Y 85)을 쓴다. |
| 장면마다 색과 모양이 흔들리지 않는 손그림 설명 화면을 직접 그리고 싶음 | [akbun-video-design-horong](../plugins/akbun-editvideo/skills/akbun-video-design-horong/SKILL.md) | 호롱 디자인 시스템의 토큰과 규칙을 읽고, 장면 코드를 재생되는 HTML로 만든다. 색 대비와 눈부심은 스크립트가 검사한다. |
| 발표 덱(akbun-presentation)의 단계 슬라이드를 움직이는 설명 영상으로 만들고 싶음 | [akbun-edit-deck-motion](../plugins/akbun-editvideo/skills/akbun-edit-deck-motion/SKILL.md) | 디자인 원천이 export한 렌더 폴더에 시간표만 입힌다. 같은 id 요소는 위치를 보간하고 새 요소는 교차 페이드, 슬라이드가 바뀌면 배경을 거쳐 넘어간다. edit.json·SRT·video.html·콘택트 시트를 만들고, MP4와 Resolve 내보내기는 영상 내보내기 앱이 한다. |
| 녹음의 숨소리와 빈 시간을 덜어 내고 싶음 | [akbun-davinciresolve-narration-cleanup](../plugins/akbun-editvideo/skills/akbun-davinciresolve-narration-cleanup/SKILL.md) | 주파수 프로필로 숨소리를 찾아 지우고 긴 쉼을 줄인 장면별 음성 파일과 지운 구간 보고서를 만든다. 직접 편집한 타임라인이면 같은 판정으로 녹음·화면 녹화 클립을 잘라 새 판에 잇는다. 애매한 구간은 남긴다. |
| 음악·효과음을 설계하거나 기존 편집본에서 배경음악만 조절할 때 | [akbun-edit-sound-design](../plugins/akbun-editvideo/skills/akbun-edit-sound-design/SKILL.md) | 미정인 음원 출처와 편집 도구만 묻는다. 새 믹스는 발화·화면에 맞춘 plan.json을 검사하고 역할별 스템과 마스터를 만든다. 기존 음량만 바꾸면 사본에서 요청한 역할에만 증감량을 적용하고 나머지 소리가 유지됐는지 확인한다. |
| 한 단계만 처리하고 싶음 | 아래의 해당 작업별 스킬 | 필요한 자막·오디오·출력만 따로 요청한다. |

## 시나리오별 사용 순서

아래는 실제 요청의 시작점이다.

| 상황·준비된 입력 | 시작과 이어지는 스킬 | 받게 되는 결과·직접 확인할 부분 |
|---|---|---|
| 완성한 가로 영상에서 Shorts 후보 추출 | `davinciresolve-youtube-shorts` | 요청한 수(기본 5개)의 세로 후보, 문장 단위 시작·끝, 원래 오디오 처리 보존. 잘린 말·음악 tail 확인 |
| 완성한 영상 전체를 Shorts 한 편으로 요약 | `davinciresolve-youtube-shorts` | 장면 목록을 먼저 정하고 새 세로 타임라인으로 만든 3분 이하 영상. 장면 수와 글이 읽히는지 확인 |

## 스킬 없이 말로 요청하는 작업

아래 작업은 스킬이 없다. 원하는 결과를 문장으로 말하면 AI가 Resolve MCP로 처리한다. 기준값이 장면과 취향마다 달라 고정한 절차보다 말로 정하는 편이 맞기 때문이다.

| 필요 | 요청 예 |
|---|---|
| 색보정 | “이 구간만 채도를 조금 올려줘. 바꾸기 전과 후를 보여줘.” 먼저 요청하지 않은 색은 바꾸지 않는다. |
| 편집 준비 | “이 폴더로 1920x1080 프로젝트를 만들고 메인 영상, 후시녹음, 배경음악 트랙을 나눠줘.” |
| 편집 스타일 | “목표, 막힌 점, 결과 순서로 6분 안에 엮어줘. 얼굴은 넣지 마.” |

## 그래픽, 출력

| 필요 | 스킬과 동작 |
|---|---|
| 터미널·AI 도구 화면 녹화에 주석 달기 | [akbun-draw-code-nari](../plugins/akbun-draw/skills/akbun-draw-code-nari/SKILL.md): 실제 녹화를 어두운 창 카드에 넣고 오류 줄 옆에 노란 손그림 화살표·라벨, 토큰 하이라이트를 붙인다. 출력을 지어내지 않는다. |
| 자막·챕터 제목 넣기, 재사용 자막 템플릿 만들기 | [akbun-davinciresolve-make-subtitle](../plugins/akbun-editvideo/skills/akbun-davinciresolve-make-subtitle/SKILL.md): 자막 Text+는 본편과 마커를 밀지 않고 `SUBTITLE` 트랙에 놓는다. 외형 지정이 없으면 하단 중앙의 정적 Cinema를 사용하고, 요청 시 타이핑·키워드·밑줄·원을 만든다. DRFX를 Downloads에 생성하고 macOS 설치법을 안내한다. |
| 업로드 전 편집본을 검수할 때 | [akbun-video-postedit](../plugins/akbun-editvideo/skills/akbun-video-postedit/SKILL.md)는 숨소리·쉼·필러, 컷 경계, 녹음·스템·완성본의 음량, 배경음악 조정, 자막과 발화의 차이, 챕터와 민감정보를 살핀다. 편집본을 유지하고 시각·근거·제안을 표로 보고한다. |
| 확정한 편집본을 Resolve에서 YouTube에 올릴 때 | [akbun-davinciresolve-publish-youtube](../plugins/akbun-editvideo/skills/akbun-davinciresolve-publish-youtube/SKILL.md)는 자막과 편집 메모를 보존하고 설명에 챕터 목차를 넣는다. Deliver에서 썸네일·공개 범위·카테고리를 확인하고 확정본 한 건을 큐에 추가한 직후 자동 업로드를 끈다. 다른 큐 변경이 없을 때만 새 ID 하나를 실행하고 그 ID로 영상 링크를 추적한다. 이후 썸네일·태그 등은 [같은 영상의 Studio 설정](../plugins/akbun-youtube/skills/akbun-youtube-set-video-metadata/SKILL.md)에서 바꾼다. |
| YouTube Shorts 후보 만들기 | [davinciresolve-youtube-shorts](../plugins/akbun-editvideo/skills/davinciresolve-youtube-shorts/SKILL.md): 선택한 타임라인에서 후보를 뽑거나 전체를 한 편으로 다시 엮는다. 가로 화면은 자르지 않고 제목은 그림 위, 자막은 그림 아래에 휴대폰 화면에서 가려지지 않는 자리로 두며(좌표는 akbun-youtube-shorts-guideline의 layout.json), 화면 채우기(Smart Reframe)는 요청했을 때만 한다. 원본은 읽기만 한다. |

### 창 카드 장면 사용 (terminal-callout)

대본과 터미널 녹화를 주고 [akbun-draw-code-nari](../plugins/akbun-draw/skills/akbun-draw-code-nari/SKILL.md)를 부른다. 예: “이 녹화에서 오류 줄이 나올 때 노란 화살표로 짚어줘.” 얼굴 화면은 넣지 않는다.

1. AI agent가 대본을 초당 6.5음절로 읽는다고 보고 신호 단어마다 등장 시각을 잡아 장면 표와 `plan.json`을 만든다.
2. 작업 타임라인을 복제하고 본편보다 위의 새 트랙에 단색 캔버스 클립을 놓은 뒤, 그 클립의 Fusion에 `FRAME_01`·`SHOT_01`·`MARK_01`·`CARD_01_LAYOUT`·`CAMERA` 같은 이름의 노드를 만든다. 다른 트랙의 클립·마커가 그대로인지 자동으로 대조한다.
3. 녹음 뒤에는 Resolve 전사·SRT·Whisper의 단어 시각으로 plan의 시각만 고치고 `retime`으로 다시 맞춘다. 직접 옮긴 표시·카드 위치와 색은 그대로 남는다.
4. 위치·색·크기는 Fusion 페이지에서 해당 노드의 Inspector로 고친다. 기본(캔버스 클립) 모드에서는 이 값들이 Edit 페이지 Inspector에 나오지 않는다(21.1.1 실측).
5. Edit 페이지 Inspector에서 바로 고치고 싶으면 “Edit Inspector에서 고칠 수 있게 만들어줘”라고 요청한다. 장면이 장면 전용 타임라인 끝에 Fusion 타이틀로 붙고, 클립을 고르면 Inspector → Video → Title 탭에 표시 색·위치·폭·높이, 카드 위치·크기, 주석 글자·위치가 나온다. 대신 장면을 본편 타임라인으로 직접 복사해 붙여야 하고, 녹음 후에는 시각만 다시 맞추는 대신 장면을 다시 만든다. 자세한 노드 표와 절차는 [fusion-cards 참조](../plugins/akbun-draw/skills/akbun-draw-code-nari/references/fusion-cards.md)에 있다.

검증 프레임은 `grab`이 클립 구간을 Deliver 렌더 잡으로 한 번 렌더해 뽑는다. Fusion 노드 하나를 직접 렌더하는 `grab --tool`은 프레임마다 "Render completed!" 창을 남기고, 이 창이 열려 있으면 다음 편집 API가 실패하므로 꼭 필요할 때만 쓰고 창을 닫는다.

## 버전과 세부 절차

이 매뉴얼은 스킬 선택을 돕는 안내서다. DaVinci Resolve 21.1 기준으로 사용하며, 특정 버전·도구·스크립트 조건, 입력 확인, 되돌리기, 검증 방법은 각 스킬의 `SKILL.md`에서 확인한다. 그래픽 제작 도구를 아직 선택하지 않았다면 기획 단계에서는 그래픽 아이디어만 정리하고, 도구를 정한 뒤 해당 제작 스킬을 사용한다.

## 재사용 자막 템플릿

`$akbun-davinciresolve-make-subtitle`에 문구·표시 시간을 준다. 외형 지정이 없으면 `Akbun Cinema`가 기본이다. 하단 중앙·흰 글자·검은 외곽선이며 애니메이션·효과음은 없다. Source Han Sans KR Regular, 한 줄(약 32자)을 사용하고 대표 자막의 가독성을 확인한다. 타이핑·키워드를 요청하면 참고 영상/구간을 줄 수 있다. AI가 `/tmp`에 직접 캡처해 글자 공개 순서·정렬·색을 분석한다. 문장형 `Akbun Typewriter`와 큰 세리프 키워드형 `Akbun Keyword`는 Text+·도형으로 구성해 문구와 강조를 다시 편집할 수 있다.

템플릿만 요청하면 `~/Downloads/Akbun-Caption/<내용해시>/`의 `.drfx`·setting 3개·`readme.md` 사용설명서를 받는다. Finder에서 더블클릭해 Resolve에 설치하고 Edit → Effects → Titles에서 찾아 본편 위의 별도 비디오 트랙에 드래그한다. 이 설치는 다음 프로젝트에도 유지되며 폰트는 별도다. 원본 패키지는 백업한다.

Inspector에서 문구·위치·크기와 밑줄/원의 Visibility를 조절한다. 문장형 Reveal Duration은 클립 길이에 대한 비율이며 기본 0.65다. 타이핑·키워드의 글꼴은 오뮤 다예쁨체·나눔명조를 기본으로 확인하고 OFL 대안으로 나눔손글씨 펜을 안내한다. 문구 변경 뒤 강조 위치는 다시 맞춘다. Epidemic Sound 연결이 안 되면 효과음의 분·초·길이·검색어·오디오 트랙을 채팅으로 받는다.

"자막 트랙", "SRT", "렌더 시 자막 굽기"를 말하면 Text+ 대신 Resolve Subtitle 트랙을 쓴다. 전사를 표준어로 다듬되 시제는 발화 그대로 두고, 자막은 한 줄(약 32자)로 최소 3초·최대 5초 표시한다. Track 스타일(Gmarket Sans Medium, 자막 중심이 하단에서 10~15% 위, 반투명 검정 배경)을 트랙 전체에 적용한다. 편집된 타임라인에 SRT를 넣으면 끝에 붙으므로 `MoveItems`로 제자리에 옮기고, 컷을 바꾸면 단어 전사를 새 컷에 다시 매핑해 SRT를 교체한다. 중첩 타임라인을 쓰면 내부 타임라인 자막은 지워 이중 burn-in을 막는다.

호출명 변경: `davinciresolve-caption-template`·`akbun-davinciresolve-caption-template`·`akbun-davinciresolve-make-caption` → `akbun-davinciresolve-make-subtitle`. 여행 자막 `davinciresolve-subtitle-travelnote`와 대사 자막 `davinciresolve-subtitle-devtalk`는 이 스킬로 합쳤다. 이전 호출명 대신 새 이름을 사용한다.

## 대본에서 설명 영상 만들기

[akbun-davinciresolve-explainer](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/SKILL.md)은 누가 만들어도 같은 결과가 나오게 설계했다. 장면은 JSON spec(무엇을, 어느 순서로, 언제)으로만 쓰고, 모양·색·배치는 `references/`의 jsonl 라이브러리가 정한다. `scripts/scene.py`가 SVG·레이어 PNG·Fusion comp를 만들고 검사표로 채점한다. 호출할 때 색 조합(`night` 기본, `apple-orchard`, `fiery-ocean`)과 도형 스타일(`gouache`)을 고른다. akbun 다크 발표 디자인처럼 다른 디자인은 디자인 원천의 토큰으로 만든 외부 디자인 파일(`scene.py design-from-tokens`)을 spec `theme.design`으로 받는다. 모든 장면이 고른 팔레트의 단색 배경이고, 사람은 얼굴 없는 실루엣(큰 원 머리 + 반원 몸통)이다. 강조는 점선 상자(코드 줄은 `code-mark`)와 펀치 인으로만 하고, 코드는 `$ cat <파일>` 프롬프트와 실제 줄만 담은 터미널 카드로 보여 준다. 장면 전환은 하드 컷이다.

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
6. 장면을 모두 만든 뒤 효과음과 챕터 마커를 넣는다. 장면 메모를 제외하고 영상 끝까지 각 챕터의 길이를 확인한다.
7. 첫 렌더 전에 자막을 화면에 구울지 파일로 올릴지 정한다. 업로드를 요청한 경우에만 [YouTube 게시 절차](../plugins/akbun-editvideo/skills/akbun-davinciresolve-publish-youtube/SKILL.md)를 따른다.

## 녹음 숨소리·쉼 정리

[akbun-davinciresolve-narration-cleanup](../plugins/akbun-editvideo/skills/akbun-davinciresolve-narration-cleanup/SKILL.md)은 숨소리를 대역별 레벨로 판정한다. 1~6kHz에 소음이 있고 목소리 배음(70~300Hz)이 없으며 8kHz 이상이 약한 0.12~0.8초 구간이 유성음과 떨어져 있으면 숨소리다. 들리는 숨소리 시각을 알려 주면 그 구간을 재서 규칙을 확인하고 녹음 전체에 다시 적용한다.

예: `$akbun-davinciresolve-narration-cleanup 02:25:02~02:25:10이 숨소리야. 이 주파수로 녹음 전체 숨소리를 지우고 긴 쉼도 줄여줘.`

장면별 녹음은 정리한 wav와 구간 보고서를 만든다. 목소리가 든 화면 녹화는 타임라인 사본에서 컷 양쪽을 듣고 잘린 첫 음절과 어미를 복원한다. 자동 후보와 실제 처리 건수를 구분하고, 확정한 구간으로 영상·음성·자막을 맞춘다. 필러는 사용자가 선택한 것만 지운다. 정리한 음성을 쓸 때는 같은 원음이 겹쳐 재생되지 않게 한다.
