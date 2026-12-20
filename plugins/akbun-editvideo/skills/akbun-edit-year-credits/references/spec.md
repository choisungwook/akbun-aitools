# year-credits spec

spec은 JSON 객체 하나다. 경로는 spec 파일이 있는 폴더 기준 상대 경로 또는 절대 경로다.

| 키 | 형식 | 뜻 |
|---|---|---|
| `timeline` | 문자열, 필수 | 새로 만들 타임라인 이름. 같은 이름이 있으면 `build`가 멈춘다 |
| `header` | 문자열 | 머리말 한 줄(16자 이하). 출력 가능한 ASCII만 있으면 Oswald Bold, 다른 글자(한글, `→` 같은 기호)가 하나라도 있으면 Pretendard Bold |
| `seconds` | 숫자 | 전체 길이(초). 없으면 자산 수 × `motion.cut_seconds` |
| `assets` | 배열, 필수 | 파일 경로 문자열, 또는 `{"path": 경로, "in": 시작 초}`. 영상은 `in`부터 컷 길이만큼 쓴다 |
| `credits` | 배열의 배열, 필수 | 문단 목록. 문단은 줄 문자열 목록이고 빈 줄은 넣지 않는다(문단 사이 빈 줄은 스크립트가 넣음) |

## 계산

- 프레임: 전체 = round(`seconds` × fps). 컷 = 전체 ÷ 자산 수의 몫이고, 나머지 프레임은 앞 컷부터 1프레임씩 더한다.
- 줄 폭(px) = em × (한글 자모·음절과 U+3000~U+9FFF(CJK 문장부호·가나·한자) 1 + 공백 0.5 + 그 밖의 글자 0.6의 합), em = `em_px_per_size` × `size`. 글 영역 폭 이하여야 한다.
- 줄 간격(px) = `pitch_px_per_size` × `size` × `line_spacing`. 두 계수는 1920×1080에서 NanumMyeongjoOTF를 렌더해 잰 값이다.
- 스크롤: 첫 줄 윗선이 글 영역 아래 끝에서 출발해, 마지막 줄 가운데가 화면 세로 가운데(540px)에 닿을 때까지 일정한 속도로 오른다. 걸리는 시간 = 전체 − `hold_seconds`. 속도(px/s) = 이동 거리 ÷ 걸리는 시간이고 `max_scroll_px_per_s` 이하여야 한다.
- 움직임은 키프레임이 아니라 `comp.RenderStart` 기준 표현식이다. 클립 앞을 잘라도 처음부터 다시 오른다.
