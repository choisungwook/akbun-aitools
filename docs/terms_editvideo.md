# 영상 편집·DaVinci Resolve 용어사전

영상 기획·촬영·편집과 `akbun-editvideo` 스킬에서 자주 쓰는 용어를 쉽게 설명한다. Resolve 메뉴와 구체적인 실행 절차는 각 스킬의 `SKILL.md`를 따른다.

## 이야기와 촬영

| 용어 | 뜻 |
|---|---|
| 훅 (hook) | 도입부에서 시청자의 관심을 붙잡는 질문·상황·핵심 문장. 영상이 약속하는 내용을 빠르게 보여준다. |
| 약속 (plot promise) | 제목과 썸네일이 시청자에게 알리는 "이런 영상을 보게 된다"는 내용. 도입부는 이 약속을 화면과 글자로 전달한다. |
| 콜드 오픈 (cold open) | 제목 화면이나 설명 없이 가장 강한 장면으로 바로 시작하는 도입. |
| 인트로 (intro) | 본편에 필요한 맥락이나 주제를 소개하는 도입 구간. |
| 궁금증 고리 (curiosity gap, open loop) | 시청자가 아는 것과 알고 싶은 것 사이의 틈. 대비·질문·중단·예고로 열고 본편에서 닫는다. 닫히지 않는 고리는 열지 않는다. |
| 예고 (foreshadow) | 끝이나 중간에 무엇이 있는지 미리 알리는 컷이나 문구. 본편에 실제로 있는 것만 예고한다. |
| 로그라인 (logline) | 영상이 무엇에 관한 것인지 한 문장으로 설명한 이야기의 중심 문장. |
| 비트 (beat) | 이야기의 한 단계. 하나의 메시지나 변화가 있고, 말·장면·목표 길이를 연결할 수 있다. |
| 스토리 아크 (story arc) | 이야기의 변화 흐름. 개발자 diary에서는 맥락과 목표에서 시작해 사건·장애·선택·결과로 이어질 수 있다. |
| day-in-the-life | 하루 전체를 빠짐없이 기록하는 형식이 아니라, 하루 중 이야기의 변화를 보여주는 순간을 골라 담는 영상 형식. |
| 주차 diary | 특정 주차의 진행을 기록하는 형식. 할 일 목록보다 이번 주의 변화와 다음 질문에 초점을 둔다. |
| 스토리보드 (storyboard) | 비트가 어떤 화면과 순서로 보일지 프레임 단위로 계획한 문서. |
| 샷 스케치 (shot sketch) | 한 샷의 카메라 위치, 프레임, 동작, 빛을 촬영 전에 재현할 수 있게 그린 그림. |
| 샷 리스트 (shot list) | 촬영할 샷과 각 샷의 목적·준비 사항을 정리한 목록. |
| 셋업 (setup) | 카메라 위치와 조명·소품 배치를 포함해 한 장면을 찍기 위한 준비 상태. 같은 셋업을 여러 비트에서 재사용할 수 있다. |
| 커버리지 (coverage) | 장면의 이해에 필요한 서로 다른 화면 크기·각도·세부 화면의 묶음. 샷 수를 채우기보다 각 화면이 주는 정보가 달라야 한다. |
| A-roll | 일반적인 영상 용법에서 이야기의 주가 되는 화면이나 인터뷰·진행자 촬영분. 단순히 음성만을 뜻하지 않는다. |
| 주 음성·내레이션 (voice-over, VO) | 영상 위에 얹는 말소리. 촬영하면서 녹음하거나 나중에 따로 녹음할 수 있다. 이 저장소의 촬영 계획에서는 모호함을 줄이려고 `A-roll` 대신 이 말을 쓴다. |
| B-roll | 주 음성이나 이야기 위에 보태는 보조 화면. 행동·장소·근거·분위기처럼 비트 이해에 필요한 정보를 제공한다. |
| 컷어웨이 (cutaway) | 말하거나 행동하는 주 화면에서 잠깐 벗어나 관련된 물건·행동·주변 화면을 보여주는 샷. B-roll의 한 쓰임이다. |
| 타임랩스 (time-lapse) | 긴 시간에 일어난 변화를 짧게 보여주는 촬영 방식. 시간 경과가 의미를 더할 때 사용한다. |
| 레퍼런스 (reference) | 촬영 전에 구도·빛·색의 방향을 논의하기 위해 참고하는 이미지나 영상. 그대로 복제할 대상이 아니라 의도를 공유하는 자료다. |

## DaVinci Resolve와 타임라인

| 용어 | 뜻 |
|---|---|
| 프로젝트 (project) | 미디어, 타임라인, 편집·색·오디오 설정을 담는 Resolve 작업 단위. |
| 미디어 풀 (Media Pool) | 프로젝트에 가져온 영상·음성·이미지 파일을 모아 관리하는 곳. |
| 클립 (clip) | 미디어 파일 전체 또는 타임라인에 놓인 일부 구간. 문맥에 따라 소스 클립과 편집 클립을 구분한다. |
| 타임라인 (timeline) | 영상·음성 클립과 효과가 시간순으로 배열된 편집 시퀀스. |
| 타임코드 (timecode, TC) | 영상의 위치를 시·분·초·프레임으로 표시하는 주소. 소스 타임코드는 원본 파일 위치, 타임라인 타임코드는 편집 시퀀스 안의 위치다. |
| 프레임레이트 (fps) | 1초에 표시되는 영상 프레임 수. 타임라인과 출력의 움직임·길이 계산에 영향을 준다. |
| 중첩 타임라인 (nested timeline) | 타임라인 하나를 다른 타임라인 안에 클립처럼 넣은 것. 안쪽 타임라인의 색·자막·오디오가 그대로 보이고, 안쪽을 고치면 바깥에도 반영된다. |
| ripple | 클립을 넣거나 지울 때 그 뒤의 클립이 함께 밀리거나 당겨지는 편집. 잠긴 트랙은 밀리지 않는다. |
| 트랙 잠금 (track lock) | 트랙의 클립이 편집으로 바뀌거나 밀리지 않게 막는 설정. |
| 마커 (marker) | 타임라인이나 클립의 특정 위치에 남기는 메모·작업 표시. 챕터·그래픽 삽입 지점·확인할 문제 등을 가리킬 수 있다. |
| 노드 (node) | Color 페이지에서 색 변환·보정 등을 개별 단계로 처리하는 블록. 노드를 순서대로 연결해 이미지 처리를 구성한다. |
| Serial 노드 | 앞 노드의 결과를 받은 뒤 다음 처리를 이어 하는 노드. |
| 스틸 (still) | 타임라인의 한 순간을 이미지로 저장한 프레임. 전후 비교나 스코프 측정의 근거로 쓸 수 있다. |
| 키프레임 (keyframe) | 효과·위치·마스크 등의 값이 시간에 따라 변하도록 지정하는 기준점. |
| 마스크 (mask) | 이미지의 어느 부분에 효과를 적용할지 선택하는 모양이나 영역. |
| Power Window | Color 페이지에서 영상의 특정 영역을 선택해 보정하거나 추적하는 마스크 도구. |
| 안정화 (stabilization) | 카메라 흔들림을 줄여 화면이 더 안정적으로 보이도록 하는 처리. |
| 렌더·출력 (render/export) | 편집 타임라인을 영상 파일로 만드는 과정. 자동 업로드는 렌더 설정에 남을 수 있으므로 최종 한 건을 추가한 직후 해제한다. Resolve의 렌더 작업 ID는 출력과 전송 상태를 추적하는 값이며, YouTube 영상 ID는 업로드된 영상의 시청·편집 링크에 쓰는 값이다. |
| 화면비 (aspect ratio) | 가로와 세로 길이의 비율. 일반 영상은 가로형, Shorts는 세로형 비율을 사용한다. |
| 검은 띠 (letterbox) | 화면비가 다른 영상을 자르지 않고 맞췄을 때 남는 위아래 빈 자리. Shorts에서는 이 가운데 휴대폰 화면에서 가려지지 않는 자리에만 제목과 자막을 둔다. |

## 색과 밝기

| 용어 | 뜻 |
|---|---|
| 색보정 (color correction) | 촬영 조건 차이를 정리해 노출·화이트밸런스·색공간을 자연스럽고 일관되게 만드는 기술적 조정. |
| 룩 (look) | 영상의 분위기와 시각적 취향을 만드는 창의적 색 표현. 색보정으로 소스의 기본 상태를 정리한 뒤 적용하는 것이 이해하기 쉽지만, 실제 노드 순서는 색관리와 소스에 맞춘다. |
| 컬러 그레이딩 (color grading) | 색보정과 창의적 룩 작업을 통틀어 부르는 경우가 많다. 요청이 모호하면 기술 보정인지 스타일 변경인지 구분한다. |
| 노출 (exposure) | 영상 신호가 얼마나 밝거나 어둡게 기록·표현되는지를 말한다. |
| 스톱 (stop) | 노출량의 두 배 또는 절반을 나타내는 단위. +1스톱은 빛이 두 배, +2스톱은 네 배에 해당한다. 장면 선형 빛 기준의 배율이며, 감마·Log 신호값의 고정 차이는 스톱이 아니다. 화면에서 체감되는 밝기는 신호와 모니터 환경에 따라 달라질 수 있다. |
| 스코프 (scope) | Waveform·Vectorscope 같은 영상 신호 측정 도구. 비교 근거를 제공하지만 최종 화면이 시청 환경에서 적절하게 보이는지까지 대신 판단하지는 않는다. |
| Waveform | 화면의 밝기 신호가 어느 범위에 분포하는지 보여주는 스코프. 노출과 클리핑 확인에 쓴다. |
| Vectorscope | 색상 방향과 채도 분포를 보여주는 스코프. 색 균형을 살피는 데 도움을 준다. |
| IRE | 영상 밝기 신호의 단계 표현 단위. Rec.709 SDR Waveform에서 보통 0–100 IRE 범위를 읽는다. |
| 퍼센타일 (percentile, P10/P50/P95) | 밝기 픽셀을 어두운 순서로 정렬했을 때 각각 10·50·95% 위치의 값. 한 픽셀에 좌우되지 않는 밝기 분포 비교에 쓴다. |
| 유효 영상 영역 | 레터박스·자막·UI를 제외한 실제 영상 영역. 밝기 통계는 이 영역 전체에서 계산한다. |
| ROI (관심 영역) | 수목·벽돌 등 측정할 물체를 지정한 영역. 색 군집 반경은 같은 ROI의 픽셀 반경 중앙값으로 비교한다. |
| 고휘도 비율 | 유효 영역에서 Y′가 99 IRE 이상인 픽셀 비율. 채널 클리핑이나 디테일 소실의 증거와 같지 않다. |
| 노드 순서 / 조정 순서 | 신호가 통과하는 연결 순서와 사람이 컨트롤을 만지는 순서. 노출→WB→대비로 연결해도 대비부터 조정할 수 있다. |
| 앵커 프레임 (anchor frame) | 색 스타일의 방향과 스코프 목표를 먼저 정할 대표 장면의 프레임. 다른 컷을 같은 분포로 강제하는 기준은 아니다. |
| 허용 오차 (tolerance) | 목표 측정값에서 어느 정도 벗어남을 허용할지 정한 범위. 스타일별로 다르며 보기 좋은 화면보다 우선하지 않는다. |
| 퍼센트포인트 (%p) | 두 백분율 값 사이의 절대 차이. 예를 들어 vectorscope 반경 40%와 목표 32%의 차이는 8%p다. |
| 클리핑 (clipping) | 밝거나 어두운 신호가 표현 범위 끝에 닿아 세부 정보가 사라지는 현상. |
| 화이트밸런스 (white balance, WB) | 광원의 색을 고려해 흰색·회색이 불필요하게 파랗거나 노랗게 치우치지 않도록 색 균형을 맞추는 것. |
| 중립 픽셀 (neutral pixel) | 화면에서 거의 무채색으로 간주할 수 있는 픽셀. |
| 색온도 (color temperature) | 빛이 파랗거나 노랗게 느껴지는 경향. 일반적으로 숫자가 높을수록 더 푸른 빛, 낮을수록 더 따뜻한 빛으로 표시된다. |
| 틴트 (tint) | 색 균형의 초록·자홍 방향 조정. 색온도의 파랑·노랑 축과 구분된다. |
| Log | 넓은 밝기 범위를 담기 위해 영상 신호를 압축해 기록하는 감마 표현. 일반 보기용 영상처럼 바로 보이지 않을 수 있다. |
| Rec.709 | HD 영상과 일반 디스플레이에서 널리 쓰이는 SDR 색공간·감마 기준. Log 소스를 보기 좋은 신호로 변환할 때 목표가 될 수 있다. |
| LUT | 입력 색을 다른 색으로 변환하는 표. 기술 변환용과 분위기를 만드는 창의적 룩용이 있으며 목적을 혼동하지 않는다. |
| CST (Color Space Transform) | 입력 색공간·감마를 출력 색공간·감마로 변환하는 처리. LUT와 목적이 겹칠 수 있지만 설정 방식이 다르다. |
| 대비 (contrast) | 밝은 영역과 어두운 영역 사이의 차이. 대비를 높이면 화면이 또렷해질 수 있지만 세부가 날아갈 수도 있다. |
| Pivot | 대비 조정이 중심으로 작용하는 밝기 기준점. 대비 양과 함께 조정하면 중간톤을 기준으로 밝고 어두운 영역이 어떻게 벌어질지 바꾼다. |
| 채도 (saturation) | 색이 얼마나 선명하거나 무채색에 가까운지 나타내는 정도. |
| DCTL | Resolve Color 페이지에서 실행할 수 있는 색 처리 프로그램 형식. |

## 음향·자막·그래픽

| 용어 | 뜻 |
|---|---|
| 현장음 (production sound) | 촬영 장소에서 함께 녹음된 말소리와 주변 소리. 편집에서 실제 공간감을 전달한다. |
| 앰비언스 (ambience) | 장소의 지속적인 배경 소리. 실내의 공기 소리나 야외의 바람·도시 소음 등이 예다. |
| 효과음 (sound effect, SFX) | 동작·공간·전환·강조를 만드는 소리. 짧은 악센트뿐 아니라 긴 환경음·질감도 포함할 수 있다. |
| 배경음악 (background music, BGM) | 영상 아래에서 분위기와 흐름을 보태는 음악. 말소리와 현장음을 가리지 않도록 섞는다. |
| LUFS | 사람의 청감 특성을 고려한 음량 측정 단위. 평균 음량과 최종 출력 레벨을 맞출 때 쓴다. |
| 덕킹 (ducking) | 말소리가 나올 때 음악이나 배경 소리를 낮춰 음성을 잘 들리게 하는 조정. |
| 사운드 디자인 (sound design) | 어떤 소리가 언제·어디서·어떤 감정으로 들릴지 구성하는 작업. 소스 선택·레이어·편집·공간·음악의 흐름을 함께 다룬다. |
| 믹싱 (mixing) | 여러 소리의 레벨·대역·위치·시간별 변화를 조절해 함께 들리게 하는 작업. 설계와 겹치지만 최종 파일 출력·계측과는 구분한다. |
| 큐 / 큐시트 (cue / cue sheet) | 소리가 들어갈 한 구간과 그 목록. 이 저장소에서는 ID·TC·장면 앵커·의도·자산·처리·검토 상태를 연결한다. |
| 룸톤 (room tone) | 같은 녹음 공간의 조용한 바닥 소리. 대사 컷 사이를 자연스럽게 잇는 데 쓴다. 완전한 디지털 무음과 다르다. |
| 폴리 (Foley) | 화면 동작에 맞춰 발걸음·옷·물건 소리 등을 직접 녹음하는 작업. 모든 라이브러리 SFX의 동의어가 아니다. |
| 극중음 / 비극중음 (diegetic / non-diegetic) | 장면 세계 안에서 들리는 소리 / 관객을 위해 덧붙인 소리. 화면 밖 소리도 극중음일 수 있으며 BGM도 장면 속 라디오라면 극중음이다. |
| Tonal SFX / 비조성 SFX | 뚜렷한 음높이가 있어 음악과의 음정 관계를 확인하는 효과음 / 주로 소음·질감 중심인 효과음. 어느 쪽도 감정 표현에서 항상 우월하지 않다. |
| 패드 / 드론 (pad / drone) | 분위기·화성을 채우는 지속적인 음색 / 지속음·낮은 움직임으로 긴장이나 공간을 유지하는 소리. 레이어가 서로 겹치는 대역을 확인한다. |
| 라이저 / 스웰 / 히트 (riser / swell / hit) | 상승하는 기대감 / 부풀어 오르는 소리 / 순간적인 강세. 끝·최고점·attack을 장면 변화에 맞춘다. |
| 트랜지언트·어택 / 바디 / 테일 | 소리의 빠른 시작·타격 / 중심 질감 / 뒤에 남는 여운. 파일 시작과 실제 어택 위치는 다를 수 있다. |
| 스템 (stem) | 음성·배경음악·효과음 또는 악기군처럼 역할별로 나눈 하위 믹스. 한 역할의 음량만 바꿀 수 있다. 같은 소리가 든 원음이나 전체 믹스를 함께 재생하면 소리가 겹친다. |
| Key / 코드 / phrase / 강박 | 곡의 조성 / 순간의 화음 / 음악적 구절 / 박자의 중심 강세. 같은 key여도 코드·멜로디·리듬이 충돌할 수 있다. 이야기 비트와 음악의 박은 구분한다. |
| J-cut / L-cut | 다음 화면의 소리가 화면보다 먼저 시작 / 이전 화면의 소리가 다음 화면까지 남는 연결. 장면의 공간과 흐름을 잇는다. |
| 크로스페이드 (crossfade) | 한 소리를 줄이면서 다른 소리를 키워 겹쳐 연결하는 것. 길이·곡선은 신호와 음악 구조에 맞추며 constant-power도 항상 음량이 일정하지는 않다. |
| 리버브·테일 (reverb / tail) | 공간의 반사로 이어지는 잔향 / 그 여운. 리버브를 걸었어도 처리·렌더 구간이 짧으면 tail이 잘릴 수 있다. |
| EQ / high-pass / low-pass | 주파수별 크기 조절 / 저역을 줄이고 고역을 통과 / 고역을 줄이고 저역을 통과시키는 필터. 말과 음악의 충돌 대역을 줄이는 데 쓴다. |
| 패닝 (panning) | 소리의 좌우 위치 조절. stereo를 넓히는 것과 실제 surround 채널 제작은 다르며 모노 재생도 확인한다. |
| 오토메이션 / sidechain | 시간에 따라 gain·pan·효과 값 변경 / 다른 신호를 검출 입력으로 쓰는 방식. 음성을 기준으로 음악을 낮추는 덕킹에 사용할 수 있다. |
| 클립 게인 / dBFS / dBTP / integrated LUFS | 클립 게인(`AudioVolume`)은 소스에 적용한 증감량(dB)이다. 샘플 피크(dBFS)·재구성 신호의 추정 피크(dBTP)·구간 전체의 지각 음량(LUFS)은 녹음·스템·완성본 각각의 신호에서 측정한다. |
| HOOK_TEXT_TEMPLATE | 미디어 풀의 같은 이름 bin에 두는 Fusion Title 항목. 이것을 `SUBTITLE` 트랙에 놓아 자막 클립을 만든다. 기존 프로젝트와의 호환을 위해 이름을 유지한다. 프로젝트마다 Resolve 화면에서 한 번 만든다. |
| Workflow Integration / MCP | Resolve 안에서 여는 플러그인 경로 / AI가 연결 서비스의 도구를 사용하는 프로토콜. Epidemic 검색·다운로드와 Resolve 타임라인 조작은 서로 다른 역할이다. |
| 대사 자막 (subtitle/caption) | 말한 내용을 글자로 보여주는 자막. 전사와 대조해 실제 발화와 맞춘다. |
| Text+ | DaVinci Resolve의 Fusion 기반 텍스트 도구. 키워드·제목·장면 코멘트 등을 화면에 얹을 때 쓴다. |
| 영화식 자막 (cinema caption) | 별도 외형 지정이 없을 때 쓰는 Akbun Cinema. 하단 중앙의 정적 흰 글자와 검은 외곽선, 한 줄(약 32자)이며 타이핑·페이드·효과음을 자동 추가하지 않는다. |
| 타이핑 자막 (typewriter caption) | 완성 문장의 위치·줄바꿈을 고정하고 Text+ Write On End로 글자를 순차 공개하는 자막. 손으로 획을 그리는 애니메이션과 구분한다. |
| Fusion Title 템플릿 | Text+와 필요한 도형을 그룹으로 묶고 문구·폰트·강조 컨트롤을 Inspector에 노출한 재사용 타이틀. 본편 위의 별도 비디오 트랙에 배치한다. |
| DRFX | Edit/Titles 등의 폴더 구조를 가진 Fusion 템플릿 설치용 ZIP 패키지. 더블클릭해 설치하며 영상 미디어나 프로젝트 파일과 구분한다. |
| Reveal Duration / Delay | 타이핑 템플릿의 공개 시간·시작 지연을 클립 전체 길이에 대한 0~1 비율로 정한 값. 초·프레임 값이 아니다. |
| CAPTION 트랙 | 예전 자막 템플릿용 비디오 트랙 이름. 지금은 `akbun-davinciresolve-make-subtitle`이 모든 Text+ 자막을 `SUBTITLE` 트랙에 놓고, 기존 `CAPTION` 트랙을 쓰려면 `--track`으로 지정한다. |
| 후시녹음 | 영상을 찍거나 화면을 녹화한 뒤에 따로 녹음하는 내레이션. 편집 준비 타임라인에서는 메인 영상의 소리와 다른 오디오 트랙에 둔다. |
| 덧붙임 트랙 | 메인 영상 위에 덮는 모션그래픽·그림·화면 표시를 올리는 비디오 트랙. 편집 준비 타임라인의 V2~V4다. |
| Subtitle 트랙 (Resolve 자막 트랙) | Resolve 기본 자막 트랙. SRT를 넣고 Inspector Track 탭 스타일을 트랙 전체에 적용한다. 렌더 설정 `ExportSubtitle`·`SubtitleFormat=BurnIn`으로 영상에 굽는다. 이름이 비슷한 SUBTITLE 비디오 트랙과 다르다. |
| SUBTITLE 트랙 | 자막·키워드 Text+만 놓는 비디오 트랙. 화면용 챕터 제목은 별도 `CHAPTER` 트랙에 놓는다. 번호가 아니라 이름으로 찾는다. Text+를 타임라인 중간에 바로 삽입하면 V1에 끼어들어 모든 트랙과 마커를 밀기 때문에, 미디어 풀의 `HOOK_TEXT_TEMPLATE`을 이 트랙에 놓아 자막마다 일반 Text+ 클립 하나를 만든다. |
| 밑줄 / 원 표시 / 형광 강조 | 글자 아래의 선(underline) / 단어를 둘러싼 원·타원(circle callout) / 글자 뒤 색 띠(highlight). 선택한 부분을 강조하며 글자와 같은 좌표계로 움직인다. |
| Write-on | 선이나 획이 시간에 따라 그려지는 효과. 밑줄·원 표시의 시작과 완성을 효과음에 맞출 수 있다. |
| Marker stroke / Scribble | 마커의 한 획 / 연속해서 긋는 필기 소리. `marker on paper stroke`, `marker writing circle`, `highlighter drag` 등으로 검색하고 강조 획과 동기화한다. 특정 자산명이나 필터를 뜻하지 않는다. |
| 미삽입 큐시트 | 효과음을 넣지 못했을 때 채팅에 남기는 경과 분·초, 길이, 검색어, 동기화 기준, 대상 트랙과 실패 사유. 타임라인이 있으면 실제 Resolve TC·fps·시작 TC도 병기한다. |
| 모션그래픽 (motion graphics) | 글자·도형·도표·아이콘 등이 움직이며 개념이나 정보를 보여주는 그래픽. 필요한 이유를 먼저 정하고 제작 도구는 별도로 선택한다. |
| GFX | 그래픽 작업 시 직접 등록하는 위치 표시용 타임라인 마커 이름. 제작 도구는 별도로 선택한다. |
| 챕터 (chapter) | 영상의 주제를 나누는 구간 제목. 타임라인 마커와 게시 플랫폼의 챕터 정보로 만들 수 있다. |

## 브이로그 사운드 검색 용어

Epidemic Sound에서 효과음·BGM 후보를 찾을 때 사용할 **영문 검색 표현**이다. 실제 곡명이나 공식 카테고리·필터 이름을 보장하는 목록은 아니다. 아래 조합을 그대로 넣어 결과가 적으면 핵심 단어부터 검색하고 하나씩 좁힌다.

### 환경음과 일상 동작 검색

| 검색 용어 | 뜻·찾는 소리 | 조합 예시와 확인점 |
|---|---|---|
| `ambience`, `ambient sound`, `background` | 장소를 채우는 지속적인 배경 소리 | `city ambience distant`. 음악 검색의 `ambient`와 구분하려 효과음 영역에서 검색 |
| `room tone`, `room ambience` | 조용한 실내의 바닥 소리 | `room tone quiet`, `small room ambience`. 음성 녹음 공간과 어울리는지 확인 |
| `city`, `traffic`, `street` | 도시·차량·거리 소리 | `traffic distant`, `quiet street`. 차가 많은 도로와 조용한 골목을 구분 |
| `cafe`, `crowd`, `chatter` | 카페·군중·웅성거림 | `cafe ambience`, `crowd murmur`. 또렷한 타인의 대사가 내레이션을 방해하지 않는지 확인 |
| `wind`, `leaves`, `birds` | 바람·나뭇잎·새소리 | `wind trees gentle`, `leaves rustle`. 실제 계절·장소와 맞는지 확인 |
| `rain`, `water`, `ocean waves` | 비·물·파도 | `rain window`, `water stream`, `ocean waves gentle`. 소리의 크기와 촬영 거리를 비교 |
| `footsteps`, `walking` | 걷는 발소리 | `footsteps pavement`, `footsteps gravel`, `footsteps wood`. 신발·바닥 재질과 걸음 싱크 확인 |
| `keyboard`, `typing`, `mouse click` | 키보드·마우스 동작음 | `keyboard typing soft`, `mouse click single`. 실제 동작보다 크거나 빠르지 않게 선택 |
| `coffee pour`, `cup`, `kettle` | 커피·컵·주전자 소리 | `coffee pour`, `cup ceramic`, `kettle boil`. 준비·따르기·내려놓기를 나눠 검색 |
| `page turn`, `pen`, `cloth`, `zipper`, `door` | 책·필기·옷·가방·문 등 생활 동작 | `page turn slow`, `pen writing`, `cloth rustle`, `zipper bag`, `door close soft` |
| `train interior`, `subway`, `car interior` | 이동 수단 안의 환경음 | `train interior steady`, `car interior rain`. 실내/외부 시점이 다른 소리를 구분 |

### 전환·강조·음악적 효과음 검색

| 검색 용어 | 뜻·잘 맞는 역할 | 조합 예시와 확인점 |
|---|---|---|
| `whoosh`, `swoosh`, `swish` | 공기나 물체가 스치는 움직임 | `soft whoosh`, `short swish`. 이름은 겹쳐 쓰이므로 실제 소리를 비교 |
| `click`, `tick`, `tap` | 작은 클릭·딱 소리·두드림 | `soft click`, `wood tap`. UI 변화나 작은 동작에 사용 |
| `pop`, `bubble` | 가볍게 튀는 소리 | `soft pop`, `bubble pop`. 카드·키워드 등장에 쓰되 반복 피로 확인 |
| `ding`, `chime`, `bell` | 짧은 음높이가 있는 울림 | `notification chime`, `soft bell`. 결과 강조에 쓰며 BGM과 음정 충돌 확인 |
| `hit`, `impact`, `thump`, `boom` | 순간적인 타격·무게감 | `soft impact`, `low thump`. 일상 영상에서는 거대한 충격음보다 작은 후보부터 비교 |
| `riser`, `build up` | 점차 높아지거나 강해져 변화를 예고하는 소리 | `short riser`, `subtle riser`. 도착점을 화면 변화·음악 강박과 비교 |
| `swell`, `reverse`, `suckback` | 부풀거나 역방향으로 빨려 들어가는 인상 | `gentle swell`, `reverse cymbal`, `short suckback`. `reverse`는 재생 방향/가공 방식이며 항상 음악적 소리는 아님 |
| `downlifter`, `fall`, `decay` | 고조 이후 내려앉거나 사라지는 소리 | `soft downlifter`, `long decay`. `decay`는 감쇠 특성으로도 쓰이므로 다른 명사와 조합 |
| `glitch`, `digital`, `static` | 디지털 끊김·전자적 잡음 | `short digital glitch`, `soft static`. 버그·화면 변화를 과장할 때의 선택지이며 개발자 영상의 필수 효과는 아님 |
| `stinger`, `sting` | 짧게 마침표를 찍는 음악적 악센트 | `short stinger`, `soft musical sting`. 말·결과 화면보다 앞서 주목을 빼앗지 않는지 확인 |
| `tonal hit`, `tonal riser`, `texture` | 음높이가 있는 타격·고조 또는 소리의 질감 | `soft tonal hit`, `airy texture`. `texture`만으로 음높이 유무를 단정하지 않음 |
| `pad`, `drone`, `pulse` | 지속적인 화성·지속음·반복 맥동 | `warm pad`, `subtle drone`, `soft pulse`. 곡 사이 여백·집중·긴장에 사용하며 tonal 여부와 반복 리듬 확인 |

### BGM의 분위기·스타일·악기 검색

| 검색 용어 | 의미·어울리는 출발 상황 | 검색 조합 예시 |
|---|---|---|
| `warm`, `cozy`, `gentle` | 따뜻하고 편안한 인상. 아침·책상·일상 | `warm acoustic`, `gentle piano` |
| `calm`, `relaxed`, `laid back`, `mellow` | 차분하고 여유로운 흐름. 산책·작업 과정 | `laid back electronic`, `mellow instrumental` |
| `reflective`, `introspective`, `nostalgic` | 되돌아봄·내면적 분위기·그리움. 회고·주차 diary | `reflective piano`, `nostalgic acoustic` |
| `dreamy`, `atmospheric`, `ambient` | 몽환적·공간감 중심의 분위기. 풍경·여백 | `dreamy ambient`, `atmospheric instrumental` |
| `curious`, `playful`, `quirky` | 호기심·장난기·독특함. 발견·작은 시행착오 | `curious pizzicato`, `playful light percussion`. pizzicato는 현을 손가락으로 뜯는 주법 |
| `tension`, `suspense`, `dark` | 긴장·기다림·어두운 인상. 막힘·다음 결과의 예고 | `minimal tension`, `subtle suspense`. 같은 태그라도 공포·액션처럼 과할 수 있음 |
| `hopeful`, `uplifting`, `optimistic` | 기대·고양감·긍정적 변화. 해결·다음 계획 | `gentle uplifting`, `hopeful instrumental` |
| `lo-fi`, `lofi`, `chillhop`, `downtempo` | 거친 녹음 질감을 활용한 스타일·느긋한 힙합 계열·느린 전자음악 계열 | `lofi instrumental`, `chillhop mellow`, `downtempo minimal`. 말 없는 곡이라는 보장은 없음 |
| `acoustic`, `indie folk`, `piano`, `felt piano` | 어쿠스틱 악기·포크 계열·피아노·펠트로 부드럽게 만든 피아노 음색 | `acoustic guitar gentle`, `felt piano sparse` |
| `electronic`, `synth`, `light percussion` | 전자음악·신시사이저·가벼운 타악기 | `minimal synth`, `light percussion steady`. 기술 영상이라고 강한 전자음을 강제하지 않음 |
| `cinematic`, `underscore` | 영화적인 전개·대사나 장면을 받치는 음악 | `minimal cinematic underscore`. `cinematic`만 검색하면 큰 오케스트라·트레일러 곡도 나오므로 의도로 좁힘 |
| `instrumental`, `no vocals`, `sparse`, `minimal` | 보컬 없는 곡·성긴 편성·적은 요소를 원하는 표현 | `reflective piano instrumental`, `ambient sparse`. 합창·보컬 질감이나 강한 멜로디가 남는지 미리듣기 |

분위기 단어는 감정을 강제로 지정하는 정답이 아니다. 같은 `uplifting`도 조용한 기대부터 큰 축하까지 다르므로 실제 말·화면과 비교한다. `instrumental`은 음성 간섭을 줄이는 출발점이며 반주가 성기다는 뜻은 아니다.

### 검색을 좁히는 수식어와 방법

| 표현 | 뜻·선택 목적 | 예시 |
|---|---|---|
| `soft`, `subtle`, `gentle` / `hard`, `heavy` | 부드러운·눈에 덜 띄는 / 강한·무거운 인상 | `soft impact`와 `heavy impact`를 대비해서 듣기 |
| `close`, `distant` / `interior`, `exterior` | 가까운·먼 거리 / 실내·실외 관점 | `distant traffic`, `train interior` |
| `dry`, `reverberant`, `airy`, `warm` | 잔향이 적은·울리는·공기감 있는·따뜻한 음색 | `dry click`, `airy whoosh`. warm은 음량·음정의 수치가 아님 |
| `short`, `long`, `single`, `loop` | 길이·한 번의 사건·반복 가능한 구간을 원하는 표현 | `single click`, `rain loop`. loop라는 이름이어도 실제 접합부 검청 |
| `slow`, `fast`, `steady`, `pulsing` | 속도·일정함·맥동하는 흐름 | `footsteps slow`, `steady pulse` |
| `wood`, `metal`, `glass`, `ceramic`, `gravel` | 나무·금속·유리·도자기·자갈 재질 | `wood tap`, `metal click`, `footsteps gravel` |

1. **효과음:** 소리의 명사부터 찾고 재질·동작·거리 중 필요한 조건을 더한다. `footsteps` → `footsteps gravel` → `footsteps gravel slow`. 결과가 없으면 마지막 조건을 빼거나 동의어를 바꾼다.
2. **BGM:** 감정 + 스타일/악기부터 찾고 보컬 유무·밀도·길이·BPM을 조정한다. 예: `reflective piano`를 듣고 보컬이 있으면 instrumental 후보로 좁힌다. 느린 BPM도 편성이 빽빽할 수 있으므로 템포만으로 말 가림을 판단하지 않는다.
3. **음악 연결:** `stem`은 악기군별 하위 믹스, `key`는 조성, `BPM`은 분당 박 수, `build`·`breakdown`은 고조·편성 축소 구간을 찾을 때의 표현이다. 곡 설명·제공 스템을 확인하고 실제 phrase와 코드를 들어 연결한다. `stem`을 검색했다고 스템 파일을 얻는 것은 아니다.
4. **AI 요청:** “내레이션 아래에서 멜로디가 적고 따뜻한 피아노, 중간에 드럼을 뺄 수 있는 후보”처럼 목적을 먼저 설명해도 된다. 키워드는 대안을 찾는 수단이다.

위 문자열은 검색 표현이며 따옴표 검색·제외 연산자 같은 특수 문법을 전제하지 않는다. UI나 MCP에 지원되는 필터가 있으면 그 필드로 조건을 전달한다. Epidemic Sound의 공식 MCP는 음악의 분위기·악기·BPM·보컬 등과 SFX의 검색어·길이·태그를 지원하며, 정확한 필드는 현재 연결의 도구 스키마를 확인한다. [공식 MCP 검색 문서](https://developers.epidemicsound.com/docs/mcp/)

## 용어를 읽을 때 참고

- 사람마다 `look`, `color grading`, `color correction`을 넓거나 좁은 뜻으로 쓸 수 있다. 요청이 모호하면 기술적 균형 조정과 창의적 스타일 변경 중 무엇을 원하는지 먼저 구분한다.
- 스코프 목표는 비교와 반복을 돕는 기준이다. 실제 밝기·색 판단은 원본, 모니터링 환경, 장면 의도와 함께 확인한다.
- A-roll은 업계에서 보통 주요 촬영 화면을 뜻하며, 음성만을 가리키지 않는다. 이 저장소의 촬영 스킬은 혼동을 피하려 `주 음성(내레이션)`과 B-roll 화면을 구분해 쓴다.

## 설명형 모션그래픽 제작

explainer 스킬들과 [공통 Resolve 구현](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/references/resolve-core.md)에서 사용하는 용어다.

| 용어 | 뜻 |
|---|---|
| 설명형 모션그래픽 영상 (Explainer video) | 내레이션과 단계별 도형·글자로 개념을 설명하는 영상. 이 스킬의 결과는 Resolve에서 수정 가능한 타임라인이다. |
| 빌드 단계 (build step) | 같은 다이어그램에 요소를 순서대로 더하는 묶음. Inspector에서 묶음의 등장 시점과 위치를 조절한다. |
| Template 매크로 | Fusion 노드를 감싸 필요한 컨트롤을 Edit Inspector에 공개하는 MacroOperator. 완성 이미지를 붙이는 방식과 다르다. |
| InstanceInput | 매크로 내부 노드의 입력을 외부 Inspector 컨트롤로 노출하는 연결이다. |
| Timing 노드 | 등장 시점·위치·표시 값을 보관하는 보조 노드 이름. 화면에는 연결하지 않고 다른 노드의 표현식이 값을 읽는다. |
| 표현식 애니메이션 | 시간과 Timing 값을 계산해 페이드·화살표 진행·강조를 제어하는 방식. 시점을 Inspector에서 바꿀 수 있다. |
| MultiMerge / 레이어_합성 / 레이어_목록 | MultiMerge는 여러 요소를 레이어로 합치는 Fusion 노드다. explainer·dark-diagram에서는 이 노드 이름이 `레이어_합성`이고, `레이어_목록`은 그 뒤에서 화면 전체를 확대하는 Transform이다. 레이어 번호가 클수록 위에 보인다. |
| 제너레이터 기본 길이 | 타이틀 삽입 시 사용하는 환경설정의 Standard generator duration. 임시 변경 전 원래 값을 기록하고 삽입 뒤 복원한다. |

## 대본 설명 영상(akbun-davinciresolve-explainer)

[akbun-davinciresolve-explainer](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/SKILL.md)에서 사용하는 용어다.

| 용어 | 뜻 |
|---|---|
| 장면 spec | 장면 하나를 적은 JSON. 자막, 레이어(shape·등장 시점), row 배치, 이어받을 앞 장면, 펀치 인만 정하고 모양·색 값은 쓰지 않는다. |
| shape 라이브러리 | `references/shapes.jsonl`. 사람·상자·원통·코드 카드·화살표·점선 상자·✕·태그의 치수·색 키·모션을 한 줄씩 정의한 파일. |
| 색 조합(팔레트) | `references/palettes.jsonl`의 한 줄. 모든 팔레트가 같은 색 키(BG, LINE, EMPH, COMPUTE …)를 가져서 어떤 도형과도 섞어 쓸 수 있다. 기본은 `night`. |
| 도형 스타일 | `references/shape-styles.jsonl`의 한 줄. `gouache`(손채색 질감·붓 화살표). |
| 외부 디자인 | 다른 디자인 원천의 색(팔레트 색 키 전부)과 도형 스타일을 담은 JSON. spec `theme.design`으로 준다. akbun-presentation 디자인은 `scene.py design-from-tokens`가 tokens.json의 역할(BG·BODY·LINE·ACCENT·PROBLEM·ON_ACCENT·INACTIVE)과 선 굵기에서 만든다. |
| 검사표 | `references/checklist.jsonl`. 장면별(S)·장면 사이(X) 항목을 `scene.py check`가 참/거짓으로 채점하고, 95% 이상이어야 통과다. |
| 레이어 PNG | `scene.py build`가 akbun-draw-explain-sora 렌더러로 등장 단위(대상·화살표·태그·코드 카드·점선 강조 상자)마다 만든 화면 전체 크기의 투명 PNG. 위치 정보가 그림 안에 있어 Fusion에서는 크기 변화의 중심(Pivot)만 준다. |
| layers.json | 레이어 순서, 파일 이름, 그림 영역(bbox), 크기 변화 중심(pivot, Fusion 좌표), 태그 글자, 자막을 적은 파일. |
| 팝 | 대상 중심에서 0.3초 동안 0.6배 → 약 1.04배 → 1.0배로 넘쳤다 돌아오며 나타나는 등장. |
| 자라기 | 화살표·연결선이 0.25초 동안 0.85배에서 1.0배로 커지며 나타나는 등장. 넘침이 없다. |
| 페이드 | 코드 카드처럼 큰 면이 0.25초 동안 나타나는 움직임. |
| 코드 카드 | 터미널 창 모양 레이어. 첫 줄은 `$ cat <파일 이름>`, 그 아래는 실제 파일에서 뽑은 줄만 쓰고 건너뛴 자리는 `...`로 표시한다. 코드 글자는 D2Coding 29px(기본 24px의 1.2배). |
| 펀치 인 | 장면의 핵심 순간에 강조 대상 중심으로 화면 전체를 0.2초 만에 1.3~1.8배 확대하는 움직임. 장면당 한 번까지이고, 확대한 대상이 자막 자리(y 860)를 덮지 않는 배율까지만 쓴다. |

## 호롱 디자인 시스템(akbun-video-design-horong)

[akbun-video-design-horong](../plugins/akbun-editvideo/skills/akbun-video-design-horong/SKILL.md)에서 사용하는 용어다.

| 용어 | 뜻 |
|---|---|
| 호롱(Horong) | 설명 영상 화면의 디자인 시스템 이름. 어둡지만 눈부시지 않은 바탕과 손으로 그은 선을 쓴다. |
| 토큰 | `references/tokens.json`의 값 하나. 색, 글꼴, 선, 시간에 이름을 붙여 장면 코드가 값 대신 이름을 쓰게 한다. |
| 뜻 색 | GOLD(저장한 것), TEAL(새로 나온 것), CORAL(틀림·낭비). 영상 끝까지 뜻을 바꾸지 않는다. |
| 눈부심 상한 | 배경 위의 밝은 면과 글자가 넘지 말아야 할 대비. 대비 하한과 함께 `horong.py check`가 검사한다. |

## 덱 움직임(akbun-edit-deck-motion)

[akbun-edit-deck-motion](../plugins/akbun-editvideo/skills/akbun-edit-deck-motion/SKILL.md)에서 사용하는 용어다.

| 용어 | 뜻 |
|---|---|
| 렌더 폴더 | 디자인 원천(akbun-presentation)의 `deck.py export`가 만든 폴더. `render.html`, `deck.json`, `tokens.json`과 그 js 판이 있고, 이 skill과 영상 앱이 읽는 유일한 디자인 입력이다. |
| 시간표(edit.json) | 페이지(슬라이드·단계)마다 머무는 시간 `hold`, 앞 장면에서 넘어오는 전환 `in`, 이징 `ease`를 적은 파일. `build`가 시작·끝 시각과 자막을 확정해 넣는다. |
| 위치 보간 | 같은 슬라이드의 다음 단계로 넘어갈 때, 두 단계에 모두 있는 같은 id 요소의 좌표·크기를 이징으로 옮기는 것. |
| 교차 페이드 | 새로 나타나거나 사라지거나 모양이 바뀌는 요소를 위해, 위치를 보간한 앞뒤 두 장면을 투명도로 섞는 것. |
| 배경 거쳐 넘기기 | 다른 슬라이드로 갈 때 앞 장면이 배경색으로 사라진 뒤 다음 장면이 나타나는 전환. 두 장면 글자가 겹치지 않는다. |
| video.html | 편집 폴더의 재생 페이지. `?t=초`로 한 프레임, `?play=1`로 재생, `?probe=초`로 보간된 좌표를 보여 준다. |

## 녹음 정리와 녹음 맞춤

[akbun-davinciresolve-narration-cleanup](../plugins/akbun-editvideo/skills/akbun-davinciresolve-narration-cleanup/SKILL.md)과 [akbun-davinciresolve-explainer-dark-diagram](../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer-dark-diagram/SKILL.md)에서 사용하는 용어다.

| 용어 | 뜻 |
|---|---|
| 잡음 바닥 (noise floor) | 말이 없을 때 방에 깔린 소리 크기. 각 주파수 대역의 5번째 백분위수로 잡고, 대역 레벨은 이 값 위 몇 dB인지로 비교한다. |
| 숨소리 프로필 | 숨소리를 가려내는 대역별 레벨 패턴. 1~6kHz는 바닥 위 14~42dB, 70~300Hz는 그보다 4dB 이상 낮고, 8~20kHz는 10dB 이상 낮으며 0.12~0.8초 이어진다. |
| 유성음 | 성대가 떨려 70~300Hz에 배음이 생기는 소리. 모음과 ㄴ·ㅁ 등. 숨소리는 유성음과 30ms 이상 떨어져 있어야 지운다. |
| 쉼 줄이기 | 말 사이 0.3초가 넘는 빈 시간을 앞 0.12초·뒤 0.15초만 남기고 잘라 내는 처리. 0.3초 이하의 쉼은 말의 리듬이므로 둔다. |
| 숨고르기 간격 | 장면이 넘어갈 때 앞 장면의 말 끝과 다음 장면의 말 시작 사이에 두는 약 0.6초(앞 여백 0.25초 + 뒤 여백 0.35초). |
| 녹음 원본 타임라인 | 녹음 테이크가 처음 놓인 타임라인. 이름과 ID를 기록해 원본을 보존하고 정리·재배치는 새 타임라인에서 한다. |
| 내용 배정 | 테이크를 시간 위치가 아니라 인식한 말의 내용으로 장면에 연결하는 방식. 대본과 다르게 말해도 맞는 장면에 들어간다. |
| 말한 구절 단서 | 대본의 등장 단서를 실제로 말한 구절로 바꾼 대응표. 인식 자막에서 그 구절의 시각을 찾아 요소 등장 시점으로 쓴다. |
| 챕터 마커 | 설명란 목차에 쓸 Blue 타임라인 마커 `CHAPTER <이름>`. 같은 색의 편집 메모와 구분한다. 시작 시각은 영상 시작 기준으로 계산한다. 목차만 만들 때는 화면 제목을 추가하지 않는다. |
| 자막 굽기 (burn-in) | 자막 트랙을 화면에 그려 넣어 렌더하는 방식. 시청자가 끌 수 없고, 같은 언어 자막 파일을 또 올리면 두 번 보인다. |
| 글자 흐름 | 처리 순서·프로그램 이름·개념 단계를 상자 없이 글자와 화살표로만 그린 다이어그램. 처리 단계 BLUE, 주인공 YELLOW 또는 WHITE, 판정 GREEN, 문제 RED 글자로 역할을 나눈다. 박스·영역은 구분·포함·색 전환이 필요한 실제 대상에만 쓴다. |
| 시각 대응표 (pieces) | 정리 전 음성의 남긴 조각이 정리 후 몇 초에 놓였는지 적은 표. 인식 자막의 시각을 옮길 때 쓴다. |
| 타임라인 컷 모드 | 장면 음성 파일을 만들지 않고, 같은 판정으로 남길 원본 구간(`frames`)만 구해 타임라인 클립을 잘라 새 판에 잇는 narration-cleanup 모드. 화면 녹화의 영상과 소리가 함께 잘린다. |
| 끊긴 컷 | 단어 중간에서 끝나거나 시작하는 클립 경계. 사용자가 의도해서 자른 경우가 많아 akbun-video-postedit은 표시만 한다. |
| 필러 | 문장 머리에서 뜻 없이 나온 "그", "이", "이제", "뭐" 같은 말. 뜻이 있는 경우가 많아 사용자가 확정한 것만 지운다. |

## 창 카드 장면

`akbun-draw-code-nari`에서 쓰는 용어다.

| 용어 | 뜻 |
|---|---|
| 창 카드 (window card) | 연회색 캔버스 위에 놓인 브라우저·터미널 창 모양 틀. 안에 실제 스크린샷이나 화면 녹화가 들어간다. 틀(그림자·신호등 점·제목줄)은 `resolve_cards.py frame`으로 만든 PNG다. |
| 캔버스 클립 | 장면 하나를 담는 단색 영상 클립. PNG는 Resolve가 5초로 넣어 버려서, 타임라인 fps의 짧은 단색 영상을 원하는 길이로 놓고 그 클립에 Fusion comp를 붙인다. |
| 신호 단어 | 화면 요소가 나타나는 시점을 묶는 대본 속 단어. 녹음 전에는 초당 6.5음절로 시각을 계산하고, 녹음 후에는 단어 시각(Resolve 전사·SRT·Whisper)으로 다시 맞춘다. |
| 형광펜 쓸기 (highlight sweep) | 색 사각형이 왼쪽에서 오른쪽으로 쓸려 나타나는 표시. 밝은 화면은 곱하기(Multiply), 어두운 화면은 반투명 채움으로 칠한다. |
| 외곽 상자 (box) | 대상 둘레의 속이 빈 사각형 표시. |
| 짚기 | 카메라가 0.5~0.9초 동안 다가가 1.2초 이상 머무는 움직임. 머무는 동안 아주 조금 계속 커진다. |
| 느린 흐름 | 장면 내내 카메라가 등속으로 아주 조금씩 다가가거나 옮겨 가는 움직임. 화면이 완전히 멈추지 않게 한다. |
| 핵심 순간 확대 | 장면당 한 번, 짚는 대상 쪽으로 크게 다가가는 움직임. 보이는 영역이 캔버스 밖으로 나가지 않게 가운데를 정한다. |
| plan.json | 장면 하나의 시간·카드·표시·주석·카메라 키를 적은 파일. `build`가 이것으로 노드를 만들고 `retime`이 시각만 다시 적용한다. |
| retime | 녹음 뒤 plan의 시각만 바꿔 다시 적용하는 단계. 클립 길이가 바뀌면 comp를 백업해 새 길이의 클립에 다시 넣는다. 위치·색은 건드리지 않는다. |
| grab | 만든 장면의 클립 구간을 Deliver 렌더 잡으로 렌더해 프레임별 PNG와 한 장짜리 시트로 확인하는 단계. 노드 하나만 볼 때는 `--tool`을 쓰는데, 이때는 렌더마다 Resolve에 완료 창이 남는다. |
| title 모드 | plan `"mode": "title"`. 장면을 장면 전용 타임라인 끝에 Fusion 타이틀로 붙이고 노드를 Template 매크로로 감싸, Edit Inspector → Video → Title 탭에 표시 색·위치·크기, 카드 위치·크기, 주석 글자·위치를 띄운다. retime은 지원하지 않는다. |
| 장면 전용 타임라인 | title 모드 장면을 순서대로 붙이는 본편 없는 타임라인(`title_timeline`). 타이틀 삽입이 재생 헤드 뒤 클립·마커를 밀기 때문에 본편 타임라인 대신 쓴다. |
| 노드 라벨 | 사용자가 Fusion 페이지에서 찾을 노드 이름. `MARK_01_SHAPE`(표시 위치·크기), `MARK_01_COLOR`(표시 색), `CARD_01_LAYOUT`(카드 위치·크기), `CAMERA`(카메라 키프레임)처럼 역할을 이름에 담는다. |

## 사운드 디자인(akbun-edit-sound-design)

| 용어 | 뜻 |
|---|---|
| 층 (layer) | plan.json의 소리 한 줄. 역할·파일·놓는 시각(`at`)·소스 구간(`in`~`out`)·볼륨·페이드·덕킹을 가진다. |
| 역할 (role) | 층이 하는 일. score·pad·riser·hit·boom·whoosh·ambience·foley·dialogue. 역할별 레벨 범위는 `references/rules.json`에 있다. |
| 패드 (pad) | 장면 밑에 길게 깔리는 화음 소리. 감정(경이, 긴장)을 받치고 그림을 덮지 않게 낮게 둔다. |
| 라이저 / 히트 | 다음 순간으로 끌어올리는 점점 커지는 소리 / 정점이나 장면 전환에서 터지는 소리. 라이저 정점에 히트를 붙인다. |
| 조 (key) | 곡의 음계 중심(예: D major). 음정 있는 층을 같은 조로 맞추면 이어 붙여도 어색하지 않다. 붐처럼 음정이 약한 소리는 조와 무관하다. |
| 덕킹 (ducking) | 대사나 중요한 순간 동안 다른 층을 잠깐 낮추는 것. plan.json `duck`에 `[시작, 끝, dB]`로 적는다. |
| stem | 역할별로 섞은 오디오 파일. 모두 켜면 마스터와 같은 소리가 나도록 같은 이득을 받는다. |
| 모양 보기 (scan) | 곡을 듣기 전에 구간별 RMS 레벨로 쌓임·정점·떨어짐을 찾는 것. |
