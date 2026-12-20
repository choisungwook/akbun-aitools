# 2장. 골라내고 모양 바꾸기

이 장은 배열에서 조건에 맞는 항목만 추려 내고, 필요한 필드만 남긴 새 JSON 구조를 만들고, 항목 수를 세거나 정렬하는 방법을 다룹니다. 예시는 모두 [1장. 값 꺼내기](01-read-values.md)의 `servers.json`을 씁니다.

## 이 장의 내용

- 파이프(`|`) 동작 원리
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

## 파이프(`|`) 동작 원리

이 장의 필터는 모두 `|`(파이프)로 단계를 연결합니다. 필터 안의 `|`는 셸 파이프처럼 왼쪽 결과를 오른쪽 필터에 넘깁니다. `.servers[] | select(...) | .name`은 서버를 하나씩 꺼내고(`.servers[]`), 조건에 맞는 서버만 남긴 뒤(`select`), 남은 서버의 이름을 꺼내는 순서로 동작합니다.

## 조건으로 골라내기

배열에서 조건에 맞는 원소만 남길 때는 `select`를 씁니다. 조건 값을 필터에 고정해 쓸지, 셸 변수에서 받아 올지에 따라 방법이 달라집니다.

### 조건 값을 필터에 직접 쓰기

찾을 값이 정해져 있다면 필터 안에 바로 적는 편이 손이 가장 덜 갑니다.

- **단일 조건:** 상태가 `running`인 서버의 이름을 꺼냅니다.

  ```bash
  jq '.servers[] | select(.status == "running") | .name' servers.json
  ```

  ```text
  "web-1"
  "batch-1"
  ```

- **복합 조건:** 조건이 여러 개면 `and`, `or`로 묶습니다.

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

> **중요:** `... is not defined` 오류가 나면 필터 전체를 작은따옴표로 감쌌는지부터 확인해야 합니다. 셸 변수를 필터에 넣어야 한다면 큰따옴표로 바꾸지 말고 다음 방법을 씁니다.

### 셸 변수 값을 조건으로 쓰기

스크립트에서 찾을 값이 실행할 때마다 바뀐다면 필터 문자열에 값을 끼워 넣지 말고 옵션으로 넘깁니다. 따옴표가 꼬이는 문제를 막을 수 있습니다.

- **문자열 변수(`--arg`):** 값을 넘긴 뒤 필터에서 `$이름`으로 씁니다.

  ```bash
  jq --arg s running '.servers[] | select(.status == $s) | .name' servers.json
  ```

  ```text
  "web-1"
  "batch-1"
  ```

- **숫자·JSON 변수(`--argjson`):** 숫자 비교에 쓸 값은 `--argjson`으로 넘깁니다.

  ```bash
  jq --argjson limit 80 '.servers[] | select(.cpu > $limit) | {name, cpu}' servers.json
  ```

  ```text
  {
    "name": "batch-1",
    "cpu": 91
  }
  ```

`$s`, `$limit` 자리에 넘긴 값이 들어가 앞 방법과 같은 결과가 나옵니다. 실제 스크립트에서는 `running`, `80` 자리에 `"$STATUS"`, `"$LIMIT"` 같은 셸 변수를 넣으면 됩니다.

> **중요:** 숫자를 `--arg`로 넘기면 문자열 `"80"`이 되어 숫자와의 비교가 늘 거짓이 됩니다. 이때 jq는 오류 없이 아무것도 출력하지 않고 종료 코드 0으로 끝나므로, 결과가 비어 있다면 `--arg`와 `--argjson`을 바꿔 쓰지 않았는지 확인해야 합니다.

## 필요한 필드만 남기기

다른 사람에게 공유하거나 다음 명령에 넘길 때는 필요한 필드만 추려 두는 것이 좋습니다. 필드가 적을수록 읽는 쪽이 헤매지 않습니다.

### 서버 하나씩 새 객체로 만들기

결과를 한 줄에 하나씩 다루고 싶다면 꺼낸 서버마다 남길 필드를 중괄호 안에 적습니다. `{name, cpu}`는 `{name: .name, cpu: .cpu}`를 줄인 표기이고, 필드 이름을 바꾸고 싶으면 `새이름: .필드`로 씁니다.

```bash
jq -c '.servers[] | {server: .name, load: .cpu}' servers.json
```

```text
{"server":"web-1","load":72}
{"server":"web-2","load":0}
{"server":"batch-1","load":91}
```

서버마다 고른 필드만 담긴 객체가 한 줄씩 나옵니다. `-c`는 객체를 한 줄로 출력하는 옵션이며 [3장. 결과 내보내기](03-output.md)에서 다룹니다.

### 배열 모양을 유지한 채 바꾸기

API에 다시 보내거나 JSON 파일로 저장하려면 결과가 여전히 배열 하나여야 합니다. 이때는 `.servers[]` 대신 `.servers | map(...)`을 씁니다.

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

대괄호로 감싼 배열 하나가 유지됩니다. `map` 안에 `select`를 넣으면 조건으로 골라낸 결과도 배열로 받을 수 있습니다.

## 개수 세고 정렬하기

골라낸 항목이 몇 개인지, 어느 서버가 가장 바쁜지는 운영 중에 자주 확인하는 값입니다. 둘 다 배열 하나를 받아 동작하므로 먼저 결과를 배열로 묶어 둡니다.

- **개수 세기:** `map(select(...))`로 배열을 유지한 뒤 `length`로 셉니다.

  ```bash
  jq '.servers | map(select(.status == "running")) | length' servers.json
  ```

  ```text
  2
  ```

- **내림차순 정렬:** `sort_by`는 작은 값부터 정렬하므로 `reverse`로 뒤집습니다.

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

첫 명령은 조건에 맞는 서버 수를, 둘째 명령은 CPU 사용률이 높은 서버부터 놓인 이름 배열을 출력합니다.

> **참고:** `.servers[] | select(...) | length`처럼 배열로 묶지 않고 `length`를 쓰면 서버 수가 아니라 서버 객체마다 들어 있는 필드 수가 나옵니다. 숫자가 예상과 다르면 `length` 앞이 배열인지부터 확인합니다.
