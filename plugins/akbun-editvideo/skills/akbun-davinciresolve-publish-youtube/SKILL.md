---
name: akbun-davinciresolve-publish-youtube
description: DaVinci Resolve의 확정 편집본을 YouTube에 올린다. 설명에 챕터 목차를 넣고 썸네일·공개 범위·카테고리를 확인한다. 렌더 작업 ID로 전송 결과와 영상 링크를 기록해 같은 영상의 Studio 편집을 이어 간다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-davinciresolve-publish-youtube

Resolve scripting API로 타임라인과 렌더 작업을 관리한다. API가 지원하지 않는 YouTube 입력란은 Deliver 화면에서 채운다. 다른 플러그인의 상대 링크는 저장소 기준이다. 설치본에서는 `akbun-youtube`의 스킬 이름으로 찾는다.

## 시작 조건

- 사용자가 업로드를 명시한 경우에만 진행한다. 요청 한 번에 확정한 영상 한 건만 전송한다. Deliver에 들어가면 설정 변경 전에 **Add to Render Queue**가 보이는 신규 작업 모드인지 확인한다. 기존 작업 편집 모드이거나 구분이 안 되면 아무것도 바꾸지 않고 중단한다. 신규 작업 모드 진입 시와 프리셋을 고를 때마다 **Upload directly to YouTube**를 끄고 실제 해제 상태를 읽는다. 이 체크는 Deliver를 떠났다가 돌아오면 다시 켜질 수 있으므로 큐에 추가하기 직전마다 다시 읽는다. 검토본·부분 렌더·로컬 출력은 이 확인 뒤에만 큐에 추가한다. 화면을 볼 수 없을 때만 먼저 추가하고, 시작하기 전에 `Batch Renders/<JobId>.xml`의 `FieldsBlob`을 16진수에서 바이트로 바꿔 UTF-16BE 키 `IsYouTubeUploadEnabled`를 찾는다. 키가 없으면 로컬 출력이고, 있으면 업로드 작업이므로 시작하지 않는다. 파일이 없거나 읽지 못해도 시작하지 않는다. 기존 큐 작업은 설정을 물려받았을 수 있어 실행·수정·삭제하지 않는다.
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
if not resolve.OpenPage("deliver"):
  raise RuntimeError("대상 타임라인과 Deliver 화면 확인 필요")
```

신규 작업 모드와 자동 업로드 해제를 확인한다. 프로젝트 기본값과 대상 타임라인의 가로·세로 해상도, Deliver 출력 크기를 각각 읽는다(Deliver 값은 읽는 API가 없으므로 화면에서 본다). 출력이 타임라인보다 크고 업스케일이 승인되지 않았으면 여기서 멈춘다. 사용자가 추가를 취소하면 큐가 그대로인지 확인하고 자동 업로드를 해제한다. 임의로 다시 추가하지 않는다.

```python
if not project.SetCurrentTimeline(timeline):
  raise RuntimeError("대상 타임라인 선택 실패")
```

전환 후에도 신규 작업 모드인지, 업로드가 꺼졌는지 다시 읽는다.

```python
# 앞 작업의 형식·오디오 전용 설정을 물려받지 않도록 형식과 영상·오디오 출력을 직접 정한다
codecs = project.GetRenderCodecs("mp4") or {}
codec = next((v for k, v in codecs.items() if "264" in k), None)
if not codec or not project.SetCurrentRenderFormatAndCodec("mp4", codec):
  raise RuntimeError(f"mp4 H.264 형식 설정 실패: {codecs}")
span = None  # 타임라인 전체. 쇼츠처럼 일부만 올리면 (MarkIn, MarkOut) 절대 프레임, 끝 포함
settings = {"SelectAllFrames": span is None, "TargetDir": render_dir, "CustomName": timeline.GetName(),
            "ExportVideo": True, "ExportAudio": True, "ExportSubtitle": False}
if span:
  settings.update(MarkIn=span[0], MarkOut=span[1])
if not project.SetRenderSettings(settings):
  raise RuntimeError("렌더 설정 확인 필요")
```

`render_dir`은 출력 폴더의 절대 경로다. Text+ 자막은 영상에 포함된다. Subtitle 트랙은 굽지 않는다. 켜져 있던 트랙 번호를 기록하고 `SetTrackEnable("subtitle", 번호, False)`로 끈 뒤 렌더하고, 렌더가 끝나거나 중단되면 다시 켠다. 사용자가 굽기를 요청했을 때만 트랙을 켜 둔 채 [자막 트랙 모드](../akbun-davinciresolve-make-subtitle/SKILL.md#자막-트랙-모드)의 렌더 설정을 적용한다.

출력 경로에 기존 파일이 있으면 새 경로를 잡는다. 아래 함수와 값을 같은 호출에서 쓸 수 없으면 함수는 다시 정의하고 기준값은 `upload.md`에서 그대로 읽는다. 큐에 추가한 뒤 기준값을 다시 만들지 않는다.

```python
def target(resolve):
  p = resolve.GetProjectManager().GetCurrentProject()
  t = p.GetCurrentTimeline()
  if p.IsRenderingInProgress() is not False:
    raise RuntimeError("렌더 중이거나 상태 확인 불가")
  return [p.GetUniqueId(), t.GetUniqueId(), t.GetName(), *(span or (t.GetStartFrame(), t.GetEndFrame() - 1))]

def queue_ids(jobs):
  ids = [j["JobId"] for j in jobs]
  if not all(ids) or len(set(ids)) != len(ids):
    raise RuntimeError("큐 ID 확인 필요")
  return sorted(ids)

expected = target(resolve)
if not all(expected[:2]) or expected[:2] != [project.GetUniqueId(), timeline.GetUniqueId()]:
  raise RuntimeError("확정한 편집본과 다름")
before = queue_ids(project.GetRenderJobList())
```

`expected`, `before`, `span`, 절대 출력 폴더 `render_dir`, 확장자 포함 파일명 `filename`, 확인한 Deliver 출력 크기 `size`(가로·세로 정수 리스트)와 이번 제목을 기록한다.

### 2. YouTube 필드 (computer use)

Deliver의 Render Settings에서 **YouTube Settings**를 펼친다. Custom Export에서도 이 패널을 쓸 수 있다.

- 대상 프로젝트와 타임라인을 다른 세션이 조작하지 않는지 확인한다. 앞에서 기록한 기준값을 대조하고, 최종 한 건을 추가할 때만 **Upload directly to YouTube**를 켠다. 켠 순간부터 오류·중단을 포함한 모든 경로에서 아래 해제 절차를 수행한다.
- **Title**과 **Description**은 라벨로 입력란을 확인하고 각각 전체 선택 후 붙여 넣는다. 다른 작업의 값이 남아 있으면 교체 전에 보존한다.
- **Chapters from Markers**는 끈다. 목차를 생략할 때도 편집 메모가 자동 전송되지 않도록 해제 상태를 확인한다.
- **Upload Thumbnail**은 준비한 이미지가 있을 때만 켠다. **Thumbnail Path**에 파일의 절대 경로를 지정한다. 생성 요청이 있으면 본편 스타일과 원문의 관점에 맞춰 먼저 만들고 축소본에서 글자와 잘림을 본다.
- **Privacy**, **Category**는 현재 선택값을 읽고 지정한다. 클릭이 반영되지 않으면 드롭다운을 열어 방향키와 Return으로 고른다.
- 전체 구간·영상·오디오 출력과 위 입력값을 다시 읽는다. 제목·설명은 줄바꿈까지 대조한다. 불일치하면 큐에 넣지 않는다.

### 3. 렌더 큐와 시작

대상과 큐가 기준값 그대로일 때 **Add to Render Queue**를 한 번만 누른다. **Render All**, 기존 작업 재시작, 인자 없는 렌더, 큐 일괄 삭제는 금지한다. 추가 직후 새 작업의 설정을 편집하지 않는 상태에서 현재 Deliver의 **Upload directly to YouTube**를 끄고 다시 읽는다. 이전 작업의 제목·설명을 다음 영상에 쓰지 않는다. 해제를 확인할 수 없거나 작업 편집 모드이면 시작하지 않는다. 오류·취소 시에도 켜 둔 설정을 해제하고 미실행 업로드 작업 ID를 기록한다. 다른 프로젝트로 전환됐으면 그 프로젝트를 건드리지 말고 미확인 상태를 알린다.

아래 함수로 새 ID를 구해 `upload.md`에 전송 대기로 먼저 기록한다. 실행 직전 같은 ID와 설정을 다시 검사한다. 큐에 다른 변경이 있거나 대상이 달라졌으면 중단한다. 응답이 없거나 실패해도 다시 추가·시작하지 않는다. 재개할 때는 기록된 ID로 4단계만 수행한다.

```python
def single_job(jobs, before, expected, render_dir, filename, size):
  ids = queue_ids(jobs)
  added = [j for j in jobs if j["JobId"] not in before]
  if len(added) != 1 or len(ids) != len(before) + 1:
    raise RuntimeError("큐가 정확히 한 건만 늘어나야 함")
  job = added[0]
  if [job["TimelineName"], job["MarkIn"], job["MarkOut"]] != expected[2:]:
    raise RuntimeError("타임라인 또는 전체 구간 불일치")
  if (job["TargetDir"].rstrip("/"), job["OutputFilename"]) != (render_dir.rstrip("/"), filename):
    raise RuntimeError("출력 경로 불일치")
  if [job["FormatWidth"], job["FormatHeight"]] != size:
    raise RuntimeError("출력 해상도 불일치")
  if job["RenderMode"] != "Single clip" or job["IsExportVideo"] is not True or job["IsExportAudio"] is not True:
    raise RuntimeError("단일 파일 영상·오디오 출력 확인 필요")
  return job["JobId"]

job_id = single_job(project.GetRenderJobList(), before, expected, render_dir, filename, size)
```

`direct_off`는 해제 후 화면에서 읽은 값이 명확히 꺼짐일 때만 참이다. 기존 전송 시도 기록이 없는 이번 호출에서만 실행 직전 시각을 기록하고 아래를 한 번 실행한다.

```python
if direct_off is not True or target(resolve) != expected:
  raise RuntimeError("자동 업로드 해제와 활성 편집본 재확인 필요")
if single_job(project.GetRenderJobList(), before, expected, render_dir, filename, size) != job_id:
  raise RuntimeError("렌더 작업이 교체됨")
status = project.GetRenderJobStatus(job_id) or {}
# JobStatus 글자는 Resolve 화면 언어를 따를 수 있어 진행률과 오류로 판단하고 글자는 기록만 한다
if not status or status.get("CompletionPercentage", 0) != 0 or status.get("Error"):
  raise RuntimeError("미실행 대기 상태가 아니거나 확인 불가. 기존 작업 추적만 허용")
if not project.StartRendering([job_id]):
  raise RuntimeError("작업 ID로 상태를 추적하고 재시작 금지")
```

### 4. 완료 확인

`IsRenderingInProgress()`를 10초 간격으로 확인한다. 렌더 종료나 `GetRenderJobStatus(job_id)`의 `None`만으로 전송 성공을 판단하지 않는다. `ffprobe`로 영상 스트림·오디오 스트림 유무와 길이를 검사하고, `GetRenderJobList()`의 그 작업에 `UploadStatus`가 있으면 먼저 읽고, 자동 업로드 해제 상태를 재확인하고 해당 작업의 **Upload completed**와 영상 링크를 찾는다.

화면을 볼 수 없거나 링크가 없으면 로컬 프로젝트의 `Batch Renders/<JobId>.xml`을 읽기 전용으로 확인한다. `SyRecordInfo`의 `DbId`와 `SessionName`을 대조한다. `Status`가 `UPLOAD_COMPLETE`면 전송 완료다. `COMPLETE`는 로컬 출력만 입증한다. `FieldsBlob`이 16진수인 경우 바이트로 변환해 UTF-16BE 키 `YouTubeWebLinkUrl`의 값만 읽는다. 설명 속 링크나 다른 작업의 URL을 쓰지 않는다. 형식이 다르거나 ID를 얻지 못하면 확인된 상태까지만 기록한다.

## 알아 둘 동작

- 자막을 굽지 않은 영상은 SRT를 따로 올려야 자막이 보인다. 업로드가 끝나면 Studio의 해당 영상 자막 화면에서 SRT를 올리고, 접근할 수 없으면 SRT 경로와 함께 자막이 아직 없다고 보고한다.
- `upload.md`에 타임라인, 렌더 작업 ID, 확인 근거, 영상 ID와 시청·Studio 링크를 기록한다. [Studio 메타데이터](../../../akbun-youtube/skills/akbun-youtube-set-video-metadata/SKILL.md) 작업이 요청됐으면 이 ID를 넘긴다. Studio 접근 오류가 나도 재업로드하지 않는다. 업로드 직후에는 영상 처리가 끝나지 않아 쇼츠 표시와 관련 동영상 칸이 없거나 썸네일이 저장되지 않을 수 있다. 처리가 끝난 뒤 설정하고 새로 고쳐 확인한다.
- 화면이 잠겨도 이미 시작한 작업은 API와 해당 렌더 기록으로 추적한다. UI 조작이 남았을 때만 잠금 해제를 요청하고, 이어서 작업할 창과 대상을 다시 확인한다.

## 끝났을 때 보고

- 타임라인, 렌더 파일 경로와 길이, 전송 상태와 확인 근거, 확보한 영상 링크, 자동 업로드 해제 여부.
- 제목·설명·썸네일·공개 범위·카테고리 중 Resolve에 입력한 값과 YouTube에서 실제 확인한 값. 미확인 항목과 이유를 구분해 적는다.
