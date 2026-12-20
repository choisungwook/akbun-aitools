# 2장. 골라내고 모양 바꾸기

서버 수백 대의 목록에서 지금 켜져 있는 것만, 그중에서도 이름과 CPU 사용률만 보고 싶은 때가 있습니다. 이 장을 마치면 조건에 맞는 항목만 골라내고, 필요한 필드만 남긴 새 JSON을 만들고, 개수를 세거나 정렬할 수 있습니다. 예시는 모두 [1장. 값 꺼내기](01-read-values.md)의 `servers.json`을 씁니다.

## 이 장의 내용

- 기초 정리
- 조건으로 골라내기
- 필요한 필드만 남기기
- 개수 세고 정렬하기

## 이 장의 명령

| 명령·필터 | 하는 일 |
|---|---|
| `select(<조건>)` | 조건이 참인 값만 통과시킵니다 |
| `--arg <이름> <값>` | 셸의 값을 문자열 변수 `$이름`으로 넘깁니다 |
| `--argjson <이름> <값>` | 셸의 값을 숫자·JSON 변수 `$이름`으로 넘깁니다 |
| `{필드, 필드}` | 고른 필드만 담은 새 객체를 만듭니다 |
| `map(<필터>)` | 배열의 원소마다 필터를 적용한 새 배열을 만듭니다 |
| `sort_by(.필드)` | 필드 값 순서로 배열을 정렬합니다 |

## 기초 정리

처음 쓰는 경우를 위해 이 장의 필터가 공통으로 쓰는 `|`(파이프)를 먼저 정리합니다. 이미 아는 경우 다음 절로 넘어가도 됩니다.

필터 안의 `|`는 셸의 파이프처럼 왼쪽 결과를 오른쪽 필터에 넘깁니다. `.servers[] | select(...) | .name`은 서버를 하나씩 꺼내고(`.servers[]`), 조건에 맞는 서버만 남기고(`select`), 남은 서버의 이름을 꺼내라는 뜻입니다. 왼쪽부터 읽으면 됩니다.

## 조건으로 골라내기

배열에서 조건에 맞는 원소만 남길 때는 `select`를 씁니다. 조건 값을 어디서 가져오는지에 따라 방법이 나뉩니다.

### 조건 값을 필터에 직접 쓰기

찾을 값이 정해져 있을 때 씁니다. 필터 하나로 끝나므로 손이 가장 덜 갑니다.

조건 값을 직접 써서 골라내려면:

1. 상태가 `running`인 서버의 이름을 꺼냅니다.

   ```bash
   jq '.servers[] | select(.status == "running") | .name' servers.json
   ```

   ```text
   "web-1"
   "batch-1"
   ```

2. 조건 여러 개는 `and`, `or`로 묶습니다.

   ```bash
   jq '.servers[] | select(.status == "running" and .cpu > 80) | .name' servers.json
   ```

   ```text
   "batch-1"
   ```

조건이 참인 서버만 남고, 나머지는 출력에서 빠집니다.

필터를 큰따옴표로 감싸면 셸이 `"running"`의 따옴표를 먼저 지워 jq에는 `running`만 넘어갑니다. 그러면 아래 오류가 납니다.

```text
jq: error: running/0 is not defined at <top-level>, line 1:
.servers[] | select(.status == running) | .name
jq: 1 compile error
```

> **중요:** `... is not defined` 오류가 나면 필터 전체를 작은따옴표로 감쌌는지부터 확인하십시오. 셸 변수를 필터에 넣으려고 큰따옴표를 쓰고 싶다면 다음 방법을 쓰십시오.

### 셸 변수 값을 조건으로 쓰기

스크립트에서 찾을 값이 실행할 때마다 바뀔 때 씁니다. 값을 필터 문자열에 끼워 넣지 않고 변수로 넘기므로 따옴표가 꼬이지 않습니다.

셸 변수 값으로 골라내려면:

1. 문자열 값은 `--arg`로 넘기고, 필터에서는 `$이름`으로 씁니다.

   ```bash
   jq --arg s running '.servers[] | select(.status == $s) | .name' servers.json
   ```

   ```text
   "web-1"
   "batch-1"
   ```

2. 숫자 값은 `--argjson`으로 넘깁니다.

   ```bash
   jq --argjson limit 80 '.servers[] | select(.cpu > $limit) | {name, cpu}' servers.json
   ```

   ```text
   {
     "name": "batch-1",
     "cpu": 91
   }
   ```

`$s`, `$limit` 자리에 넘긴 값이 들어가 앞 방법과 같은 결과가 나옵니다. 실제 스크립트에서는 `running`, `80` 자리에 `"$STATUS"`, `"$LIMIT"` 같은 셸 변수를 씁니다.

> **중요:** 숫자를 `--arg`로 넘기면 문자열 `"80"`이 되어 숫자와의 비교가 늘 거짓이 됩니다. 이때 jq는 오류 없이 아무것도 출력하지 않고 종료 코드 0으로 끝나므로, 결과가 비어 있으면 `--arg`와 `--argjson`을 바꿔 쓰지 않았는지 확인하십시오.

## 필요한 필드만 남기기

다른 사람에게 보여 주거나 다음 명령에 넘길 때는 필요한 필드만 남기는 것이 좋습니다. 필드가 적을수록 읽는 쪽이 헤매지 않습니다.

### 서버 하나씩 새 객체로 만들기

결과를 한 줄에 하나씩 다룰 때 씁니다. `{name, cpu}`는 `{name: .name, cpu: .cpu}`를 줄인 것입니다.

새 객체를 만들려면:

1. 꺼낸 서버마다 남길 필드를 중괄호 안에 적습니다. 이름을 바꾸려면 `새이름: .필드`로 씁니다.

   ```bash
   jq -c '.servers[] | {server: .name, load: .cpu}' servers.json
   ```

   ```text
   {"server":"web-1","load":72}
   {"server":"web-2","load":0}
   {"server":"batch-1","load":91}
   ```

서버마다 고른 필드만 든 객체가 하나씩 나옵니다. `-c`는 객체를 한 줄로 보여 주는 옵션이며 [3장. 결과 내보내기](03-output.md)에서 다룹니다.

### 배열 모양을 유지한 채 바꾸기

결과를 다시 JSON 배열 하나로 받아야 할 때 씁니다. API에 다시 보내거나 파일로 저장하는 경우가 그렇습니다.

배열 모양을 유지하려면:

1. `.servers[]` 대신 `.servers | map(...)`을 씁니다.

   ```bash
   jq '.servers | map({name, region})' servers.json
   ```

   ```text
   [
     {
       "name": "web-1",
       "region": "ap-northeast-2"
     },
     {
       "name": "web-2",
       "region": "ap-northeast-2"
     },
     {
       "name": "batch-1",
       "region": "us-east-1"
     }
   ]
   ```

대괄호로 감싼 배열 하나가 나옵니다. `map` 안에 `select`를 넣으면 골라낸 결과도 배열로 받습니다.

## 개수 세고 정렬하기

골라낸 결과가 몇 개인지, 어느 서버가 가장 바쁜지는 매일 확인하게 되는 값입니다. 둘 다 배열 하나를 받아 동작하므로 먼저 결과를 배열로 묶습니다.

개수를 세고 정렬하려면:

1. 켜져 있는 서버 수를 셉니다. `map(select(...))`로 배열을 유지한 뒤 `length`로 셉니다.

   ```bash
   jq '.servers | map(select(.status == "running")) | length' servers.json
   ```

   ```text
   2
   ```

2. CPU 사용률이 높은 순서로 이름을 늘어놓습니다. `sort_by`는 작은 값부터 정렬하므로 `reverse`로 뒤집습니다.

   ```bash
   jq '.servers | sort_by(.cpu) | reverse | map(.name)' servers.json
   ```

   ```text
   [
     "batch-1",
     "web-1",
     "web-2"
   ]
   ```

첫 명령은 숫자 하나를, 둘째 명령은 바쁜 서버부터 놓인 이름 배열을 출력합니다.

> **참고:** `.servers[] | select(...) | length`처럼 배열로 묶지 않고 `length`를 쓰면 서버 수가 아니라 서버 객체마다 필드 수가 나옵니다. 숫자가 예상과 다르면 `length` 앞이 배열인지 확인하십시오.
