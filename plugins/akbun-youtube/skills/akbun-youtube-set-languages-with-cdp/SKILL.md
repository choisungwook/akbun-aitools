---
name: akbun-youtube-set-languages-with-cdp
description: Chrome CDP(Claude in Chrome 같은 브라우저 자동화 도구) 전용. 업로드한 YouTube 영상의 기본 언어를 정하고, 언어별 제목·설명·썸네일을 YouTube Studio 언어 화면에 등록하는 workflow. 번역문은 akbun-youtube-translate-title-description의 번역표를 쓰고, 이 skill은 화면 조작만 한다. 세부정보에서 동영상 언어와 제목·설명 언어를 넣고 저장한 뒤, 언어마다 언어 추가, 제목·설명 입력, 썸네일 업로드, 게시, 게시됨 확인을 반복한다. 공개 상태는 바꾸지 않는다. "크롬으로 유튜브 다국어 설정해줘", "CDP로 유튜브 언어 설정해줘" 요청에 사용한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-youtube-set-languages-with-cdp

업로드한 영상 하나의 언어 설정을 브라우저 자동화(CDP)로 끝낸다. [`akbun-youtube-translate-title-description`](../akbun-youtube-translate-title-description/SKILL.md)과 하는 일은 같고 실행 수단만 다르다. 번역 규칙, 번역표 형식, 제한(제목 100자, 설명 5,000바이트)은 그 skill을 따른다. 화면 규칙은 [`akbun-youtube-set-video-metadata`의 `Studio 화면 조작 규칙`](../akbun-youtube-set-video-metadata/SKILL.md#studio-화면-조작-규칙)을 따르되, `paste_text`만 아래 `input` 방식으로 바꾼다.

## 실행 수단

아래는 실행 수단을 고르는 기준이다.

```yaml
execution:
  requires: 사용자가 로그인한 Chrome을 다루는 CDP 도구    # 예: Claude in Chrome의 navigate, find, javascript, file_upload
  check: 도구 목록에 페이지 이동, 요소 찾기, 페이지 JavaScript 실행, 파일 업로드가 있다
  without_cdp: 번역표만 만든다
  work_tab: 새 탭을 열어 쓴다. 사용자가 보던 탭을 쓰지 않는다
  urls:
    details: https://studio.youtube.com/video/{video_id}/edit
    languages: https://studio.youtube.com/video/{video_id}/translations
```

## 입력 방법

Studio의 제목·설명 칸은 `contenteditable` 요소다. 값을 넣고 다시 읽는 방법이다.

```yaml
input:
  how: 칸에 focus한 뒤 document.execCommand('selectAll'), document.execCommand('insertText', false, 값)
  why: insertText는 실제 타이핑처럼 입력 이벤트를 낸다. 2026-12 영상 두 편의 제목·설명과 일본어·영어 번역을 이 방법으로 넣어 저장·게시했다
  details_fields:
    title: "#title-textarea #textbox"
    description: "#description-textarea #textbox"
  language_dialog_fields: 지금 화면에 보이는 대화상자 안의 보이는 contenteditable 요소. 위에서부터 제목, 설명 순이다
  read_back: 넣은 뒤 그 요소의 innerText를 읽어 번역표와 비교한다
```

언어 대화상자에서 제목 칸을 찾아 값을 넣는 예다. 설명은 같은 방식으로 두 번째 칸에 넣는다.

```javascript
const dlg = [...document.querySelectorAll('[role=dialog],tp-yt-paper-dialog,ytcp-dialog')]
  .find(d => d.offsetParent && d.querySelector('[contenteditable=true]'));
const el = [...dlg.querySelectorAll('[contenteditable=true]')].filter(e => e.offsetParent)[0];
el.focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, TITLE);
el.innerText;
```

## 썸네일

언어별 썸네일 입력은 대화상자 안에 숨은 `input[type=file]`이다.

```yaml
thumbnail:
  find: 대화상자를 연 상태에서 input[type=file]을 모두 나열해 대화상자 안에 있는 것을 고른다
  upload: CDP 도구의 파일 업로드로 그 요소에 파일을 넣는다. 숨은 요소라 클릭으로는 열리지 않는다
  file_limits:
    - 도구가 읽을 수 있는 폴더의 파일만 올라간다. 실패하면 파일을 작업 폴더로 복사해 다시 올린다
    - 도구마다 크기 제한이 있다(예: Claude in Chrome 10 MB). 썸네일은 1920x1080 JPG로 줄인다
  check: 대화상자의 썸네일 미리보기가 바뀌었는지 본다
```

## 절차

아래는 실행 순서다.

```yaml
procedure:
  - step: 1
    name: 번역표 준비
    do:
      - akbun-youtube-translate-title-description의 1~4단계(원문 읽기, 현재 값 읽기, 번역표, 승인)를 한다
      - 번역표에 언어별 썸네일 경로를 더한다. 없으면 썸네일을 건너뛴다
  - step: 2
    name: 기본 언어 정하기
    do:
      - 세부정보 화면을 연다. 채널과 영상 ID를 확인한다
      - 자세히 보기의 동영상 언어, 제목 및 설명 언어를 원문 언어(기본 한국어)로 고른다
      - 저장을 누르고 새로 고쳐 값을 다시 읽는다
    why: 동영상 언어가 있어야 번역을 추가할 수 있다(https://support.google.com/youtube/answer/6289575)
  - step: 3
    name: 언어마다 등록하기
    repeat: 번역표 순서로 한 언어씩 끝낸다
    do:
      - 언어 화면을 연다
      - 그 언어 행이 없으면 언어 추가를 누르고 목록에서 고른다. 행에 뜬 언어 이름이 맞는지 본다
      - 제목 및 설명 열의 추가(값이 있으면 수정)를 눌러 대화상자를 연다
      - input 방식으로 제목과 설명을 넣고 다시 읽는다
      - 썸네일이 있으면 thumbnail 방식으로 올린다
      - 게시를 누르고 그 행이 게시됨으로 바뀌었는지 본다
  - step: 4
    name: 검증하기
    do:
      - 언어 화면을 새로 고치고 등록한 언어가 모두 게시됨인지 본다
      - 언어마다 다시 열어 제목과 설명을 번역표와 비교한다
      - 세부정보 화면의 원문과 공개 상태가 시작할 때와 같은지 본다
      - 결과를 번역표의 result와 log에 적는다

never:
  - 공개 상태 변경
  - 영상 삭제
  - 입력의 영상이 아닌 영상 수정
  - 로그인, 2단계 인증 화면 입력
```

## 완료 확인

아래를 모두 만족해야 끝난다.

```yaml
done_when:
  - 동영상 언어와 제목 및 설명 언어가 저장돼 있다
  - 등록한 언어가 모두 게시됨이고 제목과 설명이 번역표와 같다
  - 올린 썸네일이 언어 행에 보인다
  - 공개 상태와 원문이 시작할 때와 같다
  - 건너뛴 언어와 썸네일, 이유를 알렸다
```
