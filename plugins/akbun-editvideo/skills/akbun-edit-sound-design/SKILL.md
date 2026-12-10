---
name: akbun-edit-sound-design
description: 편집된 영상의 사운드를 설계하고 직접 편집한다. 장면마다 감정 흐름을 정하고, 같은 조(key)의 음악 조각·패드·라이저·히트와 붐·우쉬·앰비언스·폴리·침묵을 층으로 쌓는 계획(plan.json)을 세운 뒤, 레벨·조 검사를 거쳐 역할별 stem과 -14 LUFS 마스터, 영상 합본을 만들고 DaVinci Resolve에는 역할별 오디오 트랙으로 올린다. 시작할 때 사운드 소스를 어디서 구할지(Epidemic Sound MCP, 로컬 라이브러리 등)와 어느 도구로 편집할지 반드시 묻는다. "이 영상 사운드 디자인 해줘", "효과음·음악 깔아줘", "사운드 편집 계획 세워줘" 요청에 사용한다. 사용자가 직접 호출할 때만 실행한다.
disable-model-invocation: true
---

# akbun-edit-sound-design

노래 한 곡을 처음부터 끝까지 까는 편집은 곡이 이야기의 속도를 정해 버린다. 이 skill은 반대로 그림이 소리를 정한다. 장면마다 무엇을 느끼게 할지 먼저 정하고, 같은 조의 음악 조각과 음색 효과음을 이어 붙여 그 흐름을 만든다.

## 무엇을 정할 때 어느 파일

| 정할 것 | 파일 |
|---|---|
| 역할 목록과 쓰임, 역할별 레벨 범위, 조 규칙, 덕킹 깊이, 마스터 목표 음량, 검사 허용 폭 | `references/rules.json` (숫자·역할 규칙의 원천은 여기 한 곳) |
| 계획 검사, 음악 모양 보기, stem·마스터·합본 렌더 | `scripts/sound_mix.py` |
| Resolve에 역할별 트랙으로 올리기 | `scripts/resolve_place_stems.py` |

## 1. 먼저 묻기

작업 전에 두 가지를 한 번에 묻는다. 지금 세션에 연결된 도구를 확인해 선택지로 보여 주고, 연결돼 있어도 사용자가 고르기 전에는 시작하지 않는다.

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
5. **효과음 타이밍.** 역할별 `use`에 적힌 자리에 놓는다. 라이저 정점은 `scan`으로 찾는다.
6. **덕킹.** 대사가 있으면 그 구간 `score`·`pad`·`ambience`에 `rules.json`의 `duck.under_dialogue_db` 깊이로, 정점 앞 침묵은 `duck.silence_before_peak_db` 깊이로 `duck`을 건다.
7. 장면 표와 층 목록을 사용자에게 보여 주고 확인받은 뒤 소스를 받는다.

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

Python은 `uv run --python 3.12`, ffmpeg가 필요하다.

곡이나 라이저의 모양을 본다. 마지막 숫자는 초 단위 간격이고 생략하면 0.5초다. 긴 곡은 2초로 훑고 정점 근처는 0.5초로 다시 본다.

```bash
uv run --python 3.12 scripts/sound_mix.py scan assets/score.wav 2
```

계획의 레벨·조·길이를 검사한다. 레벨은 `peak_db` 범위에 `check`의 허용 폭을 더해 본다(위로 넘치는 쪽을 더 엄격히). `PROBLEM`이 하나라도 있으면 종료 코드 1이다. 제안된 dB만큼 `gain_db`를 고쳐 다시 돌린다.

```bash
uv run --python 3.12 scripts/sound_mix.py check plan.json
```

역할별 stem, `master` 목표 음량·true peak에 맞춘 마스터(192kHz에서 리미터를 걸어 true peak를 잡는다), 영상이 있으면 합본 mp4를 만든다. 마스터가 허용 폭을 벗어나면 `PROBLEM`을 찍으니 가장 큰 층(히트, 붐)을 낮춰 다시 렌더한다. stem은 마스터와 같은 이득을 받아 Resolve에서 다 켜면 마스터와 같은 소리가 난다(리미터만 빠짐).

```bash
uv run --python 3.12 scripts/sound_mix.py render plan.json --out out
```

렌더 뒤 `scan out/master.wav 1`로 감정 곡선이 계획대로인지 숫자로 본다. 정점 컷이 가장 크고, 정점 앞 침묵이 실제로 내려가 있어야 한다.

**Resolve로 편집할 때**: `scripts/resolve_place_stems.py`의 파라미터(`TIMELINE_NAME`, `VIDEO`, `STEMS`)를 채워 Resolve MCP `run_script`로 실행한다. `VIDEO`를 주면 그 그림으로 새 타임라인을, `None`이면 현재 타임라인을 복제한 사본에 stem 트랙을 더한다. 원본 타임라인은 고치지 않는다. 사본에는 원래 오디오 트랙이 남으므로, 영상 원본 소리를 층으로 쓴 역할(`dialogue` 등)은 `STEMS`에서 빼서 두 번 들리지 않게 한다. 같은 경로로 다시 렌더한 stem은 미디어 풀의 기존 클립을 다시 쓴다. 트랙 이름은 역할 이름이고, Fairlight에서 역할별 페이더로 다듬는다.

수정 요청은 plan.json을 고쳐 `check`→`render`를 다시 돌린다. Resolve에는 이름 끝 번호를 올린 새 타임라인(`v2`)으로 다시 올린다.

## 7. 보고

- 장면 표(시각, 그림, 감정, 들어간 층)
- 층별 소스 이름·출처·조, `check` 결과(peak)
- 마스터 LUFS와 true peak, 결과 파일 경로(stem 폴더, master.wav, master.mp4, Resolve 타임라인 이름)
- 가정한 것(분위기, 조를 모르는 소스)과 귀로 확인해 달라는 지점(정점 컷, 덕킹 구간)

## 하지 않는 것

- 노래 한 곡을 처음부터 끝까지 그대로 깔지 않는다. 쓰면 그 이유를 계획 `note`에 적는다.
- 조가 다른 음정 있는 층을 섞지 않는다.
- Resolve에서 클립 단위 배치·볼륨 오토메이션은 하지 않는다. 층 단위 조정은 plan.json에서, 최종 미세 조정은 사용자가 Fairlight에서 한다.
- 대사 정리(숨소리, 쉼)는 다루지 않는다. 대사는 정리된 상태로 받는다.
