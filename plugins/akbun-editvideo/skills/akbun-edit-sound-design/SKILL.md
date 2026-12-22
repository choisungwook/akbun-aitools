---
name: akbun-edit-sound-design
description: 편집된 영상의 음악과 효과음을 장면과 발화에 맞춰 설계한다. plan.json의 레벨·조를 검사해 역할별 stem, 마스터, 영상 합본을 만들거나 DaVinci Resolve의 기존 믹스에서 요청한 역할만 조절한다. 음원 출처와 편집 도구는 미정인 것만 묻는다. "이 영상 사운드 디자인 해줘", "효과음·음악 깔아줘", "배경음악만 낮춰줘" 요청에 사용한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-edit-sound-design

그림과 발화가 소리의 시점을 정한다. 새로 설계할 때는 장면의 감정 흐름에 맞춰 음악과 효과음을 고른다. 기존 믹스에서 특정 역할의 음량만 바꾸면 6절의 수정 절차로 간다.

## 무엇을 정할 때 어느 파일

| 정할 것 | 파일 |
|---|---|
| 역할 목록과 쓰임, 역할별 레벨 범위, 조 규칙, 덕킹 깊이, 마스터 목표 음량, 검사 허용 폭 | `references/rules.json` (숫자·역할 규칙의 원천은 여기 한 곳) |
| 계획 검사, 음악 모양 보기, stem·마스터·합본 렌더 | `scripts/sound_mix.py` |
| Resolve에 역할별 트랙으로 올리기 | `scripts/resolve_place_stems.py` |

## 1. 먼저 묻기

이번 작업에서 지정한 음원과 편집 도구를 확인하고, 미정인 것만 사용 가능한 선택지와 함께 묻는다. 이전 곡이나 효과음을 다시 넣을 때는 해당 판의 계획과 미디어 경로에서 원음을 찾는다.

| 질문 | 선택지 예 |
|---|---|
| 사운드 소스를 어떤 도구로 구할 수 있나 | Epidemic Sound MCP, 로컬 효과음·음악 폴더, 사용자가 직접 받아 둔 파일 |
| 어느 도구로 편집하나 | DaVinci Resolve(MCP)에 역할별 트랙으로, ffmpeg로 마스터와 합본만 |

함께 받을 것: 영상(또는 Resolve 타임라인), 대사·내레이션이 있는지, 원하는 분위기 한 줄. 분위기를 말하지 않으면 그림에서 정하고 계획에 가정으로 적는다.

## 2. 층의 역할

역할 목록과 각 역할의 쓰임(`use`), 레벨 범위(`peak_db`), 조 규칙(`key`, `required_key`)은 `rules.json`의 `roles`에서 읽는다. 역할을 더하거나 범위를 바꿀 때는 그 파일만 고치고 `--selftest`를 돌린다. 이 문서에는 숫자를 다시 적지 않는다.

침묵도 층이다. 중요한 순간 바로 앞을 비우면(다른 층을 덕킹하거나 빼면) 다음 소리에 주의가 모인다.

## 3. 계획 세우기

1. **장면 나누기.** Resolve면 `describe_timeline`으로 컷 시각을, 파일이면 `ffmpeg -i 영상 -vf "select='gt(scene,0.3)',showinfo" -f null -` 출력의 `pts_time`이 컷 시각이다. 장면마다 그림 내용 한 줄과 느낄 감정 한 단어를 표로 적는다. 그림은 장면당 한 장의 접촉 시트로 한 번만 본다.
2. **감정 곡선.** 시작(조용히 들어옴), 쌓기, 정점(가장 큰 히트 하나), 풀림, 끝(침묵이나 꼬리)을 장면 위에 놓는다. 정점은 영상 안에서 하나만 가장 크게.
3. **조 정하기.** 뼈대 곡의 조를 계획의 `key`로 두고, `rules.json`에서 `key`가 `any`가 아닌 역할은 같은 조만 쓴다. 조가 다르면 귀가 훈련되지 않은 사람도 어색함을 느낀다. 조를 모르는 효과음은 음정이 약한 것(붐, 노이즈 라이저)을 고른다.
4. **음악은 모양으로 고른다.** `scan`으로 곡의 RMS 모양을 보고 느린 쌓임, 큰 정점, 뚝 떨어지는 곳을 찾는다. 듣기 전에 모양으로 후보를 줄인다. 곡의 정점이 그림의 정점 컷에 오도록 `at`과 `in`을 맞춘다(`at = 컷 시각 - (정점 시각 - in)`).
5. **효과음 타이밍.** 역할별 `use`에 맞춘다. 화면 녹화에서는 발화에 맞춰 밑줄·강조·전환이 실제로 보이는 시점에 소리의 첫 타격을 맞춘다. 라이저 정점은 `scan`으로 찾는다.
6. **덕킹.** 대사가 있으면 그 구간 `score`·`pad`·`ambience`에 `rules.json`의 `duck.under_dialogue_db` 깊이로, 정점 앞 침묵은 `duck.silence_before_peak_db` 깊이로 `duck`을 건다.
7. 장면 표와 층 목록을 보여 주고, 새로 고를 음원을 확인한 뒤 받는다.

## 4. 소스 구하기

- **Epidemic Sound MCP**: 음악은 `SearchRecordings`에 `musicalKeys`(예: `d-major`)와 `vocals: false`로 조를 걸어 찾는다. 응답이 매우 크므로 `first`는 3~5. 효과음은 `SearchSoundEffects`(조 정보 없음). 받기는 `DownloadRecording`(`stemType: FULL`, WAV)·`DownloadSoundEffect`(WAV)로 받은 URL을 `curl -sSfL -o`로 내려받는다. 곡 길이를 그림에 맞춰야 하면 `EditRecording`의 `targetDurationMs`와 `requiredRegionsAtOffsets`로 정점 위치를 고정한 편집본을 만든다.
- **로컬 폴더**: 파일 이름·폴더 이름에서 역할과 조를 읽는다. 조를 모르는 층은 그 층의 `key`를 비워 둔다. 계획 `key`가 있으면 `required_key` 역할은 층 `key`가 비면 `check`가 막는다. 뼈대 곡의 조도 모르면 계획 `key`까지 비우고 보고에 가정으로 적는다.
- 받은 파일은 작업 폴더 `assets/`에 역할이 드러나는 이름으로 둔다. 출처·곡명은 계획의 `note`에 적는다.

## 5. plan.json

경로는 plan.json 기준 상대 경로. 시각은 초. `duration`은 영상 길이와 같게 둔다(짧으면 합본 영상이 그만큼 잘린다). 층마다 `role`, `file`, `at`, `out`은 필수이고 나머지는 생략하면 0이나 없음이다.

```json
{
  "video": "picture.mp4",
  "duration": 30,
  "key": "d-major",
  "layers": [
    {"role": "score", "file": "assets/score.wav", "at": 6, "in": 12, "out": 36, "gain_db": -9,
     "key": "d-major", "fade_in": 1.5, "fade_out": 3, "duck": [[16.6, 18.0, -8]], "note": "왜 여기인지"}
  ]
}
```

| 필드 | 뜻 |
|---|---|
| `at` | 타임라인에 놓는 시각 |
| `in`, `out` | 소스에서 쓸 구간 |
| `gain_db` | 층 볼륨. `check`가 알려 주는 만큼 고친다 |
| `fade_in`, `fade_out` | 층 앞뒤 페이드 길이 |
| `duck` | `[시작, 끝, dB]` 목록. 시작·끝은 타임라인 초(소스 초가 아님). `duck.ramp_s`에 걸쳐 내려갔다 올라온다 |
| `lowpass` | Hz. 물속, 벽 너머처럼 먹먹하게 |
| `reverb` | `true`면 짧은 잔향. 소리 꼬리를 길게 늘일 때 |

영상 원본 소리(현장음·대사)를 쓰려면 `file`에 그 영상을 넣고 역할을 `dialogue`나 `ambience`로 둔다.

## 6. 편집 실행

Python은 `uv run --no-project --python 3.12`, ffmpeg가 필요하다.

곡이나 라이저의 모양을 본다. 마지막 숫자는 초 단위 간격이고 생략하면 0.5초다. 긴 곡은 2초로 훑고 정점 근처는 0.5초로 다시 본다.

```bash
uv run --no-project --python 3.12 scripts/sound_mix.py scan assets/score.wav 2
```

각 층의 조, 계획 길이 초과 여부, 마스터 게인·페이드·덕킹 전 피크를 검사한다. 허용 범위는 `peak_db`와 `check`에서 읽는다. `PROBLEM`이 있으면 종료 코드 1이다. 지적된 조·구간·`gain_db`를 고쳐 다시 돌린다.

```bash
uv run --no-project --python 3.12 scripts/sound_mix.py check plan.json
```

역할별 stem, `master`의 목표 음량과 true peak에 맞춘 마스터, 영상이 있으면 합본 mp4를 만든다. stem에는 공통 게인만, 마스터에는 리미터까지 적용한다. 마스터가 허용 폭을 벗어나면 가장 큰 층을 조정해 다시 렌더한다.

```bash
uv run --no-project --python 3.12 scripts/sound_mix.py render plan.json --out out
```

렌더 뒤 `scan out/master.wav 1`로 감정 곡선이 계획대로인지 숫자로 본다. 정점 컷이 가장 크고, 정점 앞 침묵이 실제로 내려가 있어야 한다.

**Resolve 배치.** `scripts/resolve_place_stems.py`의 `TIMELINE_NAME`, `VIDEO`, `STEMS`를 채워 Resolve MCP `run_script`로 실행한다. `VIDEO`를 주면 영상만 넣은 새 타임라인에, `None`이면 현재 타임라인 사본에 역할별 stem을 더한다. 사본에 남은 원음과 새 stem이 같은 내용을 담으면 사용할 쪽만 켠다. 마스터와 stem도 동시에 재생하지 않는다.

**수정.** 기존 역할별 트랙의 음량만 바꾸면 승인한 판을 복제하고 해당 클립의 `AudioVolume`만 조정한다. 상대 dB는 기존 값에 더한다. 진폭을 p% 줄이면 `20 × log10(1 − p/100)` dB를 한 번만 더한다(100% 감쇠는 음소거). 소스·타이밍·덕킹을 바꾸면 계획을 고쳐 `check` 후 새 경로에 렌더한다. 이전 판의 미디어는 덮어쓰지 않는다. 사본의 조정 전후 값, 다른 역할의 유지 여부, 최종 렌더의 길이·음량·true peak를 확인한다.

## 7. 보고

- 장면 표(시각, 그림, 감정, 들어간 층)
- 층별 소스 이름·출처·조, `check` 결과(peak)
- 최종 렌더의 LUFS와 true peak, 결과 파일 경로와 타임라인 이름. 음량만 조절했다면 장면 표와 계획 검사 대신 변경한 역할과 전후 dB를 적는다.
- 가정한 것(분위기, 조를 모르는 소스)과 귀로 확인해 달라는 지점(정점 컷, 덕킹 구간)

## 하지 않는 것

- 곡 길이에 맞춰 그림을 바꾸지 않는다. 한 곡을 유지할 때는 장면 전환과 말 사이에서 음악이 자연스럽게 이어지는지 확인한다.
- 조가 다른 음정 있는 층을 섞지 않는다.
- 한 역할의 상대 음량만 바꿀 때 전체 믹스를 다시 정규화하지 않는다.
- 대사 정리(숨소리, 쉼)는 다루지 않는다. 대사는 정리된 상태로 받는다.
