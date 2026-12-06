---
name: akbun-davinciresolve-publish-youtube
description: DaVinci Resolve Deliver 페이지의 YouTube 업로드로 타임라인을 렌더하고 올린다. 제목, 설명(마커로 만든 챕터 목차 포함), 공개 범위, 카테고리를 채우고 렌더 큐에서 업로드 완료까지 확인한다. Resolve는 기존 영상을 덮어쓰지 않고 새 영상으로 올리므로, 다시 올릴 때는 렌더 전에 확인받는다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-davinciresolve-publish-youtube

편집이 끝난 타임라인을 Resolve에서 바로 YouTube에 올린다. 렌더 설정과 상태 확인은 Resolve scripting API로 하고, API가 없는 YouTube 필드(제목, 설명, 공개 범위, 카테고리, 챕터·썸네일 체크박스)는 computer use로 Deliver 페이지에서 채운다.

## 시작 조건

- 사용자가 업로드를 명시했을 때만 렌더 큐에 넣는다. 이번 세션에서 "업로드하지 마"를 들었으면 다시 명시할 때까지 멈춘다.
- YouTube 계정 연결은 사용자가 Resolve 환경설정(Internet Accounts)에서 해 둔 상태를 전제한다. 연결이 없으면 멈추고 알린다. agent는 로그인하지 않는다.
- 대상은 최신 판 타임라인 `<이름>-v<N>`이다. 이전 판은 고치지 않는다.
- Resolve는 기존 영상을 교체하지 않고 매번 새 영상을 올린다(21.2.1). 렌더 큐나 `upload.md`에 이미 올린 기록이 있으면 렌더 큐에 넣기 전에 "YouTube에 새 영상이 하나 더 생기고 이전 영상은 남는다"고 알리고 확인받는다.

## 입력

| 항목 | 기본값 |
|---|---|
| 제목 | 사용자가 준 제목. 없으면 시청자가 검색창에 칠 말로 후보 3개를 제안하고 고르게 한다 |
| 설명 | 사용자가 준 텍스트. 없으면 아래 설명 규칙으로 만든다 |
| 공개 범위 | Private |
| 카테고리 | Science & Technology |
| 렌더 위치 | 작업 폴더의 `render/`, 파일 이름은 타임라인 이름 |

설명은 작업 폴더의 `upload.md`에 코드블록으로 저장하고, 입력할 때 그 파일에서 읽는다. 다음 업로드에서 이전 설명을 되살릴 수 있게 하기 위해서다.

## 설명 규칙

- 설명의 섹션 순서와 제한은 [akbun-youtube-plan-channel-settings](../../../akbun-youtube/skills/akbun-youtube-plan-channel-settings/SKILL.md)의 `description_template`을 따른다. 사용자가 설명을 주면 그 텍스트를 우선한다.
- 사용자가 준 설명은 문구를 바꾸지 않는다. 바꾸는 것은 두 가지뿐이고, 바꾼 줄은 보고한다. 하나는 새 마커 때문에 늘어난 목차 줄이고, 다른 하나는 두 줄 이상 이어진 빈 줄을 한 줄로 줄이는 것이다.
- 목차는 타임라인 마커로 만든다. 마커 규칙은 [akbun-davinciresolve-make-subtitle](../akbun-davinciresolve-make-subtitle/SKILL.md)의 챕터 마커 절을 따르고, 목차 줄은 마커 이름에서 `CHAPTER ` 접두사를 뺀 `mm:ss 이름`이다. 렌더 직전에 마커를 다시 읽어 마지막 마커에서 영상 끝까지를 포함한 모든 구간이 10초 이상인지 확인한다. 업로드 사이에 사용자가 컷을 바꾸면 구간이 짧아지기 때문이다.

## 절차

### 1. 렌더 설정

```python
project.SetCurrentTimeline(timeline)
resolve.OpenPage("deliver")
project.SetRenderSettings({"SelectAllFrames": True, "TargetDir": "<작업 폴더>/render", "CustomName": "<타임라인 이름>"})
```

자막 트랙을 굽는 영상이면 렌더 설정은 make-subtitle의 자막 트랙 모드를 따른다.

### 2. YouTube 필드 (computer use)

Resolve 메인 창을 `app_screenshot`으로 찍고 왼쪽 Render Settings 아래 **YouTube Settings**를 쓴다.

- **Upload directly to YouTube**를 켠다.
- **Title**은 클릭한 뒤 `app_type` mode replace로 바꾼다.
- **Description**은 `app_ax_find` role `AXTextArea` 중 Description 라벨 옆 필드다. `element_index`로 `app_type` mode replace. 필드 전체가 바뀌므로 이전 설명이 `upload.md`에 있는지 먼저 확인한다.
- **Chapters from Markers**는 끈다. 설명에 목차를 쓰면 이 옵션으로는 챕터가 붙지 않았다(21.2.1).
- **Upload Thumbnail**은 썸네일 파일을 받지 않았으면 끈다.
- **Privacy**, **Category** 드롭다운은 항목 클릭이 먹지 않는다. 드롭다운을 클릭한 뒤 `down`과 `return` 키로 고른다.
- 끝나면 `app_zoom`으로 패널을 확대해 값을 읽는다.

### 3. 렌더 큐와 시작

**Add to Render Queue**를 누른다. 렌더 큐 패널은 바로 갱신되지 않을 수 있으니 API로 job을 찾아 그 job만 시작한다. 이전 판 job이 큐에 남아 있어도 다시 돌리지 않는다.

```python
job = [j for j in project.GetRenderJobList() if j.get("TimelineName") == "<타임라인 이름>"][-1]
project.StartRendering([job["JobId"]])
```

### 4. 완료 확인

`project.IsRenderingInProgress()`가 False가 될 때까지 10초 간격으로 기다린다. 업로드가 끝난 job은 `GetRenderJobStatus`가 `None`을 돌려주므로, 완료는 렌더 큐 패널을 `app_zoom`으로 확대해 job 행의 **Upload completed**로 판단한다. 렌더 파일 길이는 `ffprobe -show_entries format=duration`으로 확인한다.

## 알아 둘 동작

- 덮어쓰기 확인창은 나오지 않는다(21.2.1). 다시 올리면 YouTube Studio에 이전 판이 그대로 남는다. 영상 삭제는 되돌릴 수 없으므로 agent가 하지 않고 사용자에게 맡긴다. 올린 뒤 메타데이터만 고칠 때는 akbun-youtube의 `akbun-youtube-set-video-metadata`를 쓴다.
- 화면이 잠기면 computer use 동작이 모두 거부된다. 멈추고 잠금 해제를 요청한다. 잠금 뒤에는 창 id가 바뀔 수 있으니 `app_list_windows`로 다시 찾는다.

## 끝났을 때 보고

- 타임라인 이름, 렌더 파일 경로와 길이, 렌더 큐 상태.
- 제목, 공개 범위, 카테고리, 설명에서 사용자 텍스트와 달라진 줄.
- YouTube Studio에 이전 판이 남아 있을 수 있다는 안내. agent는 YouTube Studio 화면을 보지 않았다는 점.
