---
name: akbun-davinciresolve-explainer-slate
description: akbun-draw-study-slate로 만든 설명 영상 장면(akbun-presentation 다크 디자인)을 DaVinci Resolve에서 고칠 수 있는 타임라인으로 옮기는 스타일 slate. 장면마다 Fusion 클립 하나를 만들고, 글자는 Text+, 그림은 투명 레이어 PNG, 선 그려지기는 PNG 시퀀스로 두며, 나타나기·그려지기·옮기기 시점을 Edit 페이지 Inspector의 Timing 컨트롤로 바꿀 수 있게 한다. slate_resolve.py가 comp를 만들고 렌더러 기준 프레임과 픽셀 차이로 검사한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-davinciresolve-explainer-slate

## 목적과 경계

[akbun-draw-study-slate](../../../akbun-draw/skills/akbun-draw-study-slate/SKILL.md)의 장면(spec.json + 포즈 SVG)을 Resolve 타임라인으로 옮긴다. 화면 디자인·장면 설계·녹음 전 시각은 그 skill이 정하고, 이 문서는 Resolve로 옮기는 방법만 정한다. 사용자가 글자·시점을 Resolve 안에서 고치고 싶을 때 쓴다. 소리 없는 MP4만 필요하면 slate skill로 끝난다.

- 장면이 아직 없으면 slate skill의 작업 흐름 1~5(장면 표, SVG 포즈, spec, 렌더, `check_slate.py`)를 먼저 끝낸다. `check_slate.py`가 `ok`가 아닌 장면은 옮기지 않는다.
- 기존 타임라인·프로젝트 설정을 덮어쓰지 않는다. 다른 작업이 열어 둔 프로젝트는 확인 없이 바꾸지 않는다. Resolve가 꺼져 있으면 `launch_resolve` 전에 사용자에게 묻는다.
- 녹음 정리는 [akbun-davinciresolve-narration-cleanup](../akbun-davinciresolve-narration-cleanup/SKILL.md), 녹음 뒤 자막은 [akbun-davinciresolve-make-caption](../akbun-davinciresolve-make-caption/SKILL.md)이다.

## SVG가 Fusion으로 옮겨지는 방식

포즈 SVG의 맨 바깥 요소 하나가 단위 하나다. 이어지는 포즈에서 글자 그대로 같은 요소는 같은 단위로 보고, 그 포즈 구간 동안만 보인다(포즈 교체 = 구간 밖에서 Blend 0).

| SVG | Fusion | Edit Inspector에서 고치는 것 |
|---|---|---|
| `<text>` | Text+ (`글자_NN_k`). Pretendard, 굵기 700 → Bold·600 → SemiBold·500 → Medium, 기준선 = 아래 정렬 | Fusion 페이지 Text+의 글자 |
| 그 밖의 그림 | 화면 전체 크기 투명 PNG Loader (`그림_NN`) | - |
| `data-fade` | MultiMerge `LayerN.Blend` 표현식(길이는 spec 값) | `등장 시점(초) · NN` |
| `data-show` | Blend 계단 표현식 | `등장 시점(초) · NN` |
| `data-draw` | 그려지는 과정을 프레임마다 뽑은 PNG 시퀀스 + TimeStretcher (`그리기_NN`) | `등장 시점(초) · NN` |
| `data-move` | Transform (`이동_NN_k`) Center·Size 표현식(smoothstep) | `등장 시점(초) · NN` |
| 단위마다 | `Timing` 노드의 `OnN`(보이기 체크), `AtN`(시작 초) | `보이기 · NN`, `등장 시점(초) · NN` |

- 시간 속성이 없는 단위는 포즈 구간 동안 늘 보이므로 `AtN`을 바꿔도 달라지지 않는다. 선(`data-draw`)과 화살촉(`data-show`)은 단위가 둘이라 시점을 옮길 때 둘 다 옮긴다.
- `<tspan>`의 다른 크기·색은 Text+ 하나로 합쳐지며 바깥 `<text>`의 스타일만 남는다. 다르게 보여야 하는 글자는 slate 장면에서 `<text>`를 나눈다.
- 시간 속성이 맨 바깥 요소가 아닌 곳에 있으면 `slate_resolve.py`가 멈춘다. slate skill 규칙과 같다.
- 매크로·Timing·표현식 구조와 좌표 단위는 [공통 Resolve 구현](../akbun-davinciresolve-explainer/references/resolve-core.md)을 따른다. Text+ 크기는 그 문서의 `px / 1920`이 아니라 `px / 1280`이다(21.1.1, Text+ Width·Height 1920×1080·`UseFrameFormatSettings` 1에서 실측. 1/1920이면 SVG보다 1.5배 작다).

## 작업 흐름

`<skill>`은 이 디렉터리, `<slate>`는 slate 작업 폴더(spec.json이 있는 곳)다. 스크립트는 `uv run --python 3.12`로 실행한다. Resolve 호출은 DaVinci Resolve MCP의 `run_script`로 하고, 호출당 약 10초 제한이 있어 장면 2~3개씩 나눈다. 파일 읽기·쓰기는 셸에서 한다.

1. **fps.** 새 타임라인을 만들고(기존 이름과 겹치지 않게, 예: `<주제> slate`) `GetSetting("timelineFrameRate")`를 읽는다. 정수가 아니면(23.976, 29.97) 멈추고 사용자에게 알린다.
2. **comp 만들기.** 타임라인 fps로 장면마다 comp와 레이어를 만든다.

    ```bash
    uv run --python 3.12 <skill>/scripts/slate_resolve.py build <slate>/spec.json <slate>/resolve --fps 24
    ```

3. **넣기.** [explainer resolve.md의 "순서"](../akbun-davinciresolve-explainer/references/resolve.md) 3~6을 따른다. 제너레이터 기본 길이를 장면 프레임 수(round(길이 × fps))로 바꾼 임시 프리셋을 적용하고, 타임라인 끝에 장면마다 `InsertFusionCompositionIntoTimeline()`, 원래 프리셋 복원·대조, 클립마다 `ImportFusionComp(<slate>/resolve/<장면 id>.comp)`. 자막 트랙은 아직 없으므로 그 문서의 자막 단계(2, 7, 8)는 건너뛴다. 장면 시작마다 파란 마커(장면 id, 주장 한 줄), 전환은 하드 컷이다.
4. **검사.** 장면마다 마지막 빌드가 끝난 프레임, 포즈가 바뀌기 직전 프레임, `data-move`가 끝난 직후 프레임(있으면)에서 `ExportCurrentFrameAsStill`로 스틸을 뽑고, 같은 시각의 렌더러 기준 프레임과 비교한다. 평균 픽셀 차이가 2 이하여야 한다. 첫 캡처가 검게 나오면 1초 기다려 다시 뽑는다.

    ```bash
    uv run --python 3.12 <skill>/scripts/slate_resolve.py ref <slate>/spec.json <장면 id> <초> <slate>/resolve/ref.png
    uv run --python 3.12 <skill>/scripts/slate_resolve.py diff <스틸>.png <slate>/resolve/ref.png
    ```

    2를 넘으면 원인을 다음 순서로 본다: 글자 크기·위치(Text+ Size·Center), 옮겨 간 단위의 자리(`이동_NN_k` Transform. Center는 0.5가 제자리), 그려지기 시퀀스(Loader `TOOLIT_Clip_Length`가 시퀀스 장수인지), 포즈 구간.
5. **시점 컨트롤 확인.** 한 장면에서 `Timing.AtN`을 1초 앞당겨 `그리기_NN`의 `SourceTime`이나 `LayerN.Blend` 값이 그만큼 옮겨지는지 `GetInput(<입력>, <프레임>)`으로 읽고 원래 값으로 되돌린다.
6. **녹음 뒤.** 작은 차이는 Inspector의 `등장 시점(초)`로 고친다. 장면 길이가 바뀌면 slate skill에서 시각을 다시 맞춘 뒤 2~4를 다시 하고, 같은 클립에 `ImportFusionComp`로 덮어쓴다(길이가 바뀐 장면 뒤는 다시 배치한다).
7. **완료 보고.** 타임라인 이름·fps·길이, 장면 시작 프레임, 장면별 `diff` 값, 시점 컨트롤 확인 결과, 제너레이터 길이 복원 결과. 재생·청취처럼 확인하지 못한 것은 따로 적는다.

## 하지 말 것

- comp 텍스트나 노드를 손으로 고쳐 장면을 바꾸지 않는다. slate 장면을 고치고 다시 만든다.
- 글자를 PNG에 굽지 않는다. 글자는 Text+로 남는다.
- `.setting` 템플릿을 Effects 폴더에 넣는 방식을 쓰지 않는다(Resolve 재시작이 필요하다).
