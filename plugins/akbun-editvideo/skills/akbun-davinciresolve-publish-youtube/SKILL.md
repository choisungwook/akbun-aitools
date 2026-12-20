---
name: akbun-davinciresolve-publish-youtube
description: DaVinci Resolve의 확정 편집본을 YouTube에 올린다. 설명에 챕터 목차를 넣고 썸네일·공개 범위·카테고리를 확인한다. 렌더 작업 ID로 전송 결과와 영상 링크를 기록해 같은 영상의 Studio 편집을 이어 간다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-davinciresolve-publish-youtube

Resolve scripting API로 타임라인과 렌더 작업을 관리한다. API가 지원하지 않는 YouTube 입력란은 Deliver 화면에서 채운다. 다른 플러그인의 상대 링크는 저장소 기준이다. 설치본에서는 `akbun-youtube`의 스킬 이름으로 찾는다.

## 시작 조건

- 사용자가 업로드를 명시한 경우에만 진행한다. 파일만 출력할 때는 이전 작업에서 유지된 **Upload directly to YouTube**도 꺼졌는지 확인한다.
- Resolve 환경설정의 Internet Accounts에서 연결 상태를 확인한다. Studio의 현재 채널과 Resolve의 업로드 대상은 다를 수 있다. 로그인 표시만으로 특정 채널을 단정하지 않는다. 연결이 없거나 사용자가 지정한 채널과의 일치를 확인할 수 없으면 전송 전에 사용자에게 연결·확인을 맡긴다.
- 사용자가 확정한 편집본의 프로젝트·타임라인 ID, 길이와 활성 트랙을 확인한다. 이름의 버전 번호만으로 고르지 않는다. 마커를 손봐야 하면 사본에서만 작업하고 원본과 컷·음량·길이를 대조한다.
- 해당 영상의 `upload.md`와 렌더 큐를 대조한다. 로컬 출력과 YouTube 전송을 구분한다. 전송 중이거나 결과가 불분명하면 기존 작업부터 추적한다. 재업로드하면 이전 영상도 남으므로 새 영상을 추가할지 확인한다. 설명·썸네일 등만 고칠 때는 기존 영상 ID로 Studio에서 이어 간다.

## 입력

| 항목 | 기본값 |
|---|---|
| 제목 | 지정하거나 합의한 제목. 미정이면 원문의 핵심과 시청자의 검색어를 담은 후보 3개를 제안한다 |
| 설명 | 사용자가 준 텍스트를 우선하고 없으면 아래 규칙으로 만든다 |
| 공개 범위 | 영상 하나에 Private |
| 카테고리 | Science & Technology |
| 렌더 위치 | 작업 폴더의 `render/`, 파일 이름은 타임라인 이름 |

`upload.md`에 이전 작업 기록을 보존하고 이번 설명을 코드 블록으로 저장한다. 업로드할 때 이 블록을 다시 읽는다.

## 설명 규칙

- [채널 설정의 description_template](../../../akbun-youtube/skills/akbun-youtube-plan-channel-settings/SKILL.md)을 따른다. 음악은 실제 사용한 음원의 곡명과 아티스트를 확인한다.
- 기존 설명의 문구는 유지한다. 최종 컷에 맞춰 기존 목차를 갱신하고 두 줄 이상 이어진 빈 줄을 한 줄로 줄인다. 바꾼 줄을 보고한다.
- [챕터 제목과 마커](../akbun-davinciresolve-make-subtitle/SKILL.md#챕터-제목과-마커-요청-시)에 따라 목차를 만든다. 메모만 있으면 실제 발화와 장면 전환에 맞춰 사본에 챕터를 만든다. 렌더 직전에 마커와 종료 프레임을 다시 읽고 설명의 시각·제목 및 마지막 구간까지 검증한다.

## 절차

### 1. 렌더 설정

```python
if not project.SetCurrentTimeline(timeline) or not resolve.OpenPage("deliver"):
  raise RuntimeError("대상 타임라인과 Deliver 화면 확인 필요")
settings = {"SelectAllFrames": True, "TargetDir": render_dir, "CustomName": timeline.GetName()}
if not project.SetRenderSettings(settings):
  raise RuntimeError("렌더 설정 확인 필요")
```

`render_dir`은 출력 폴더의 절대 경로다. Text+ 자막은 영상에 포함된다. Subtitle 트랙을 구울 때만 [자막 트랙 모드](../akbun-davinciresolve-make-subtitle/SKILL.md#자막-트랙-모드)를 적용한다.

### 2. YouTube 필드 (computer use)

Deliver의 Render Settings에서 **YouTube Settings**를 펼친다. Custom Export에서도 이 패널을 쓸 수 있다.

- **Upload directly to YouTube**를 켠다.
- **Title**과 **Description**은 라벨로 입력란을 확인하고 각각 전체 선택 후 붙여 넣는다. 다른 작업의 값이 남아 있으면 교체 전에 보존한다.
- **Chapters from Markers**는 끈다. 목차를 생략할 때도 편집 메모가 자동 전송되지 않도록 해제 상태를 확인한다.
- **Upload Thumbnail**은 준비한 이미지가 있을 때만 켠다. **Thumbnail Path**에 파일의 절대 경로를 지정한다. 생성 요청이 있으면 본편 스타일과 원문의 관점에 맞춰 먼저 만들고 축소본에서 글자와 잘림을 본다.
- **Privacy**, **Category**는 현재 선택값을 읽고 지정한다. 클릭이 반영되지 않으면 드롭다운을 열어 방향키와 Return으로 고른다.
- 전체 구간·영상·오디오 출력과 위 입력값을 다시 읽는다. 제목·설명은 줄바꿈까지 대조한다. 불일치하면 큐에 넣지 않는다.

### 3. 렌더 큐와 시작

**Add to Render Queue**를 누르기 전에 `before = {j["JobId"] for j in project.GetRenderJobList()}`를 보관한다. 한 번 누른 뒤 목록이 갱신되면 다음 코드를 실행한다. 호출 사이에 변수는 유지되지 않을 수 있으므로 같은 프로젝트의 `before`, `timeline`, `render_dir`을 넘긴다. 새 작업이 없거나 모호하면 다시 추가하지 말고 큐를 확인한다.

```python
added = [j for j in project.GetRenderJobList() if j["JobId"] not in before]
matches = [j for j in added if j["TimelineName"] == timeline.GetName() and j["TargetDir"] == render_dir]
if len(matches) != 1:
  raise RuntimeError("새 렌더 작업을 특정할 수 없음")
job = matches[0]
if (job["MarkIn"], job["MarkOut"]) != (timeline.GetStartFrame(), timeline.GetEndFrame() - 1):
  raise RuntimeError("전체 구간 확인 필요")
if not job["IsExportVideo"] or not job["IsExportAudio"] or project.IsRenderingInProgress():
  raise RuntimeError("영상·오디오 출력과 실행 중인 작업 확인 필요")
job_id = job["JobId"]
if not project.StartRendering([job_id]):
  raise RuntimeError("렌더 시작 실패")
```

### 4. 완료 확인

`IsRenderingInProgress()`를 10초 간격으로 확인한다. 렌더 종료나 `GetRenderJobStatus(job_id)`의 `None`만으로 전송 성공을 판단하지 않는다. `ffprobe`로 영상 길이와 오디오 유무를 검사하고, 해당 작업의 **Upload completed**와 영상 링크를 찾는다.

화면을 볼 수 없거나 링크가 없으면 로컬 프로젝트의 `Batch Renders/<JobId>.xml`을 읽기 전용으로 확인한다. `SyRecordInfo`의 `DbId`와 `SessionName`을 대조한다. `Status`가 `UPLOAD_COMPLETE`면 전송 완료다. `COMPLETE`는 로컬 출력만 입증한다. `FieldsBlob`이 16진수인 경우 바이트로 변환해 UTF-16BE 키 `YouTubeWebLinkUrl`의 값만 읽는다. 설명 속 링크나 다른 작업의 URL을 쓰지 않는다. 형식이 다르거나 ID를 얻지 못하면 확인된 상태까지만 기록한다.

## 알아 둘 동작

- `upload.md`에 타임라인, 렌더 작업 ID, 확인 근거, 영상 ID와 시청·Studio 링크를 기록한다. [Studio 메타데이터](../../../akbun-youtube/skills/akbun-youtube-set-video-metadata/SKILL.md) 작업이 요청됐으면 이 ID를 넘긴다. Studio 접근 오류가 나도 재업로드하지 않는다.
- 화면이 잠겨도 이미 시작한 작업은 API와 해당 렌더 기록으로 추적한다. UI 조작이 남았을 때만 잠금 해제를 요청하고, 이어서 작업할 창과 대상을 다시 확인한다.

## 끝났을 때 보고

- 타임라인, 렌더 파일 경로와 길이, 전송 상태와 확인 근거, 확보한 영상 링크.
- 제목·설명·썸네일·공개 범위·카테고리 중 Resolve에 입력한 값과 YouTube에서 실제 확인한 값. 미확인 항목과 이유를 구분해 적는다.
