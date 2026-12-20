# 3장. 결과 내보내기

이 장은 jq 출력을 셸 변수, 줄 단위 도구, 스프레드시트, 파일 등 다음 단계가 받을 수 있는 형식으로 변환하는 방법을 다룹니다. 따옴표 없는 문자열, 한 줄 JSON, CSV·TSV 출력과 안전한 파일 덮어쓰기, 오류 메시지·종료 코드 해석을 포함합니다.

## 이 장의 내용

- 셸에서 쓸 문자열로 받기
- 한 줄에 하나씩 받기
- 표로 내보내기
- 파일로 저장하기
- 오류 메시지 읽기

## 이 장의 명령

| 명령·필터 | 하는 일 |
|---|---|
| `-r` | 문자열을 따옴표 없이 출력합니다 |
| `-c` | JSON 값 하나를 한 줄로 출력합니다 |
| `@csv` | 배열 하나를 CSV 한 행으로 바꿉니다 |
| `@tsv` | 배열 하나를 탭으로 나뉜 한 행으로 바꿉니다 |
| `join("<구분자>")` | 문자열 배열을 문자열 하나로 잇습니다 |

## 셸에서 쓸 문자열로 받기

jq는 문자열을 JSON 문법대로 따옴표를 붙여 출력합니다. 화면으로 볼 때는 괜찮지만, 셸 변수에 담으면 따옴표까지 값에 포함되어 `ssh "web-1"`처럼 엉뚱한 호스트 이름이 만들어집니다.

```text
ssh "web-1"
ssh "web-2"
ssh "batch-1"
```

`-r`을 붙이면 따옴표 없는 순수 문자열이 나와 셸 반복문에 그대로 넘길 수 있습니다.

```bash
for n in $(jq -r '.servers[].name' servers.json); do echo "ssh $n"; done
```

```text
ssh web-1
ssh web-2
ssh batch-1
```

셸에 값을 넘길 때는 `-r`을 늘 붙이는 편이 안전합니다.

> **중요:** `-r`을 붙이면 없는 값도 따옴표 없는 글자 `null`로 나와 진짜 호스트 이름과 구별되지 않습니다. `ssh null`이 실행되지 않도록 [1장. 값 꺼내기](01-read-values.md)의 '값이 없을 때 확인하기'대로 값이 있는지 먼저 확인해야 합니다.

## 한 줄에 하나씩 받기

`grep`, `wc -l`, 로그 파일처럼 줄 단위로 일하는 도구에 넘길 때는 객체 하나가 한 줄이어야 합니다. jq의 기본 출력은 필드마다 줄을 바꾸므로, 서버 세 대가 30줄로 펼쳐집니다. `-c`를 붙이면 객체 하나가 한 줄로 줄어듭니다.

```bash
jq -c '.servers[]' servers.json | wc -l
```

```text
       3
```

서버 하나가 한 줄로 나오므로 줄 수가 서버 수와 같습니다. 같은 명령에서 `-c`를 빼면 `30`이 나옵니다.

## 표로 내보내기

여러 서버의 값을 행과 열로 내보낼 때는 필드를 배열 하나로 모은 뒤 `@csv`나 `@tsv`에 넘깁니다. 결과를 열어 볼 도구에 따라 형식을 고릅니다.

### 스프레드시트로 열 때

엑셀이나 구글 시트에서 열 파일이라면 `@csv`를 씁니다. 문자열을 큰따옴표로 감싸 주므로 값 안에 쉼표가 있어도 열이 밀리지 않습니다. 첫 행에 머리글 배열을 두고, 이어서 서버마다 한 행을 만듭니다.

```bash
jq -r '["name","region","cpu"], (.servers[] | [.name, .region, .cpu]) | @csv' servers.json
```

```text
"name","region","cpu"
"web-1","ap-northeast-2",72
"web-2","ap-northeast-2",0
"batch-1","us-east-1",91
```

머리글 한 행과 서버 세 행이 CSV로 나옵니다. `-r`을 빼면 행 전체가 다시 따옴표로 감싸지고 안쪽 따옴표마다 `\`가 붙어, 스프레드시트가 열을 나누지 못합니다.

배열 안에 다시 배열이 들어 있으면 한 칸에 담을 수 없어 아래 오류가 납니다.

```text
jq: error (at servers.json:8): array (["web","prod"]) is not valid in a csv row
```

> **팁:** 태그처럼 배열인 필드는 `(.tags | join(" "))`로 문자열 하나로 이은 뒤 넣으면 됩니다. `web-1`의 칸에는 `"web prod"`가 들어갑니다.

### 셸에서 열을 나눠 읽을 때

결과를 `while read` 같은 셸 반복문에서 열별 변수로 나눠 받아야 한다면 `@tsv`가 알맞습니다. 값에 따옴표를 붙이지 않고 탭으로만 나누므로 셸이 그대로 읽습니다.

```bash
jq -r '.servers[] | [.name, .region, .cpu] | @tsv' servers.json |
  while IFS=$'\t' read -r name region cpu; do echo "$name -> $cpu"; done
```

```text
web-1 -> 72
web-2 -> 0
batch-1 -> 91
```

서버마다 `name`, `region`, `cpu` 변수에 값이 나뉘어 담깁니다.

## 파일로 저장하기

결과를 나중에 다시 쓰거나 다른 사람에게 넘길 때는 셸의 `>`로 파일에 저장합니다. 원본 파일을 수정해 그대로 덮어쓸 때는 순서를 지켜야 안전합니다.

### 새 파일로 저장하기

입력 파일은 그대로 두고 결과만 따로 저장하려면 출력을 `>`로 새 파일 이름에 보냅니다.

```bash
jq -r '.servers[] | [.name, .region, .cpu] | @csv' servers.json > servers.csv
```

화면에는 아무것도 나오지 않고, `servers.csv`에 앞 절의 CSV 세 행이 저장됩니다.

### 원본 파일을 수정해 덮어쓰기

설정 파일의 값 하나를 바꿔 같은 파일에 다시 써야 할 때는 임시 파일을 거칩니다. jq에는 파일을 그 자리에서 바로 고치는 옵션이 없기 때문입니다. 결과를 임시 파일에 쓰고, 성공했을 때만 원래 파일로 옮깁니다. 아래는 첫 서버의 CPU 값을 50으로 바꿉니다.

```bash
jq '.servers[0].cpu = 50' servers.json > servers.tmp && mv servers.tmp servers.json
```

화면에는 아무것도 나오지 않고, `servers.json`의 첫 서버 `cpu`가 `50`으로 바뀝니다. 필터에 오류가 있으면 `&&` 뒤가 실행되지 않아 원래 파일은 그대로 남고, 빈 `servers.tmp`만 생깁니다. 남은 빈 파일은 지워 둡니다.

> **중요:** `jq '...' servers.json > servers.json`처럼 입력과 같은 파일로 바로 보내면 안 됩니다. 셸이 jq를 실행하기 전에 파일을 먼저 비우므로, jq는 빈 입력을 읽고 오류 없이 종료 코드 0으로 끝나며 파일은 0바이트가 됩니다. 버전 관리 밖의 파일이면 되살릴 수 없습니다.

## 오류 메시지 읽기

jq가 실패하면 첫 줄과 종료 코드로 어디서 막혔는지 알 수 있습니다. 스크립트에서는 종료 코드로 갈래를 나누는 편이 안전합니다. 아래는 jq 1.7.1에서 직접 확인한 메시지입니다.

| 종료 코드 | 첫 줄 | 원인 | 고치는 곳 |
|---|---|---|---|
| 2 | `jq: error: Could not open file nofile.json: No such file or directory` | 입력 파일이 없습니다 | 파일 이름과 현재 폴더 |
| 3 | `jq: error: running/0 is not defined at <top-level>, line 1:` | 필터 문법이 틀렸습니다 | 필터와 따옴표 |
| 3 | `jq: error: syntax error, unexpected end of file (Unix shell quoting issues?) at <top-level>, line 1:` | 필터가 중간에 끊겼습니다 | 닫는 괄호와 따옴표 |
| 5 | `jq: parse error: Invalid numeric literal at line 1, column 5` | 입력이 올바른 JSON이 아닙니다 | 입력을 만든 앞 명령 |
| 5 | `jq: error (at servers.json:8): Cannot index string with string "first"` | 값의 종류와 맞지 않는 필터를 썼습니다 | 필터 경로. `jq .`로 구조를 다시 봅니다 |

> **참고:** 종료 코드 3이면 jq가 필터를 해석하다 멈춘 것이므로 입력은 보지 않고 필터만 고치면 됩니다. 5는 입력이 깨졌거나 필터가 입력 구조와 맞지 않을 때 나오므로 `jq .`로 입력부터 펼쳐 보는 것이 좋습니다. 따옴표 오류는 [2장. 골라내고 모양 바꾸기](02-filter-and-reshape.md)의 '조건으로 골라내기'에서 다룹니다.
