---
name: akbun-drawio-db
description: >
  AWS VPC draw.io 다이어그램의 subnet에 DB(Aurora, RDS, ElastiCache, MemoryDB, DocumentDB)를 cluster와 단독 instance로 구분해 놓고, DynamoDB, S3, Secrets Manager 같은 regional 서비스는 VPC 아래에 그려 `.drawio`로 만들고 PNG로 export한다.
  VPC topology YAML에 `databases`를 더해 스크립트로 생성한다. 같은 YAML에 ELB와 Auto Scaling group이 있으면 함께 그린다.
  Trigger on: "VPC에 RDS 그려줘", "draw.io Aurora cluster 다이어그램", "subnet에 ElastiCache 배치", "drawio db".
disable-model-invocation: true
---

# draw.io로 VPC subnet에 DB 그리기

## 핵심 원칙

- cluster와 instance는 모양으로 구분한다. cluster는 instance가 있는 AZ 전체에 걸친 실선 상자 하나이고, 왼쪽 위에 서비스 icon, 가운데 위에 이름, 안에 AZ마다 instance icon과 역할(Writer, Reader, Primary, Replica)이 있다. cluster가 아닌 DB는 상자 없이 instance icon과 이름만 있고, `role`이 있으면 이름 뒤 괄호에 붙는다.
- cluster인지 아닌지는 짐작하지 않는다. `cluster` 값이 없으면 스크립트가 `FAIL`을 낸다. Aurora, MemoryDB, DocumentDB는 항상 cluster다.
- DynamoDB는 subnet에 놓지 않는다. VPC에 속하지 않는 regional 서비스라 VPC 아래에 icon으로 그린다. `subnet_tier`나 `instances`를 적으면 `FAIL`이다. S3, Secrets Manager, CloudWatch log group도 같은 줄에 놓이며 `../akbun-drawio-vpc/README.md`의 `regional_services`에 적는다. Region 경계(`diagram.region`)가 있으면 VPC와 경계 사이에 들어간다.
- 좌표는 손으로 쓰지 않는다. topology YAML을 쓰고 `scripts/generate_drawio.py`가 계산한다. VPC 배치는 `../akbun-drawio-vpc/`, ELB와 Auto Scaling group 배치는 `../akbun-drawio-elb-asg/`의 스크립트를 불러 쓴다.
- DB로 가는 연결선은 그리지 않는다. 어느 tier의 어느 subnet에 무엇이 있는지가 이 그림의 내용이다.
- 결과를 고칠 때는 `.drawio`가 아니라 YAML을 고쳐 다시 생성한다. draw.io에서 손으로 옮길 때를 위해 cluster의 instance와 서비스 icon은 상자의 자식이라 상자를 옮기면 함께 움직인다.

## 입력

VPC 부분의 YAML 형식과 필수 값은 `../akbun-drawio-vpc/README.md`를 따른다. VPC 정보가 없으면 그 값부터 받는다. 그 위에 VPC마다 `databases` 목록을 더한다. `load_balancers`, `auto_scaling_groups`를 같이 적으면 `../akbun-drawio-elb-asg/SKILL.md`의 형식대로 함께 그린다.

| 필드 | 필수 | 설명 |
|---|---|---|
| `databases[].id` | O | VPC 안에서 고유. load balancer, Auto Scaling group의 id와도 겹치지 않는다 |
| `databases[].engine` | O | `aurora`, `rds`, `elasticache`(Redis, Valkey), `memcached`, `memorydb`, `documentdb`, `dynamodb` |
| `databases[].cluster` | O | `true`면 cluster 상자, `false`면 icon만. `dynamodb`에는 쓰지 않는다 |
| `databases[].subnet_tier` | O | DB가 놓일 tier 행. `dynamodb`에는 쓰지 않는다 |
| `databases[].instances[].az` | O | instance가 있는 AZ id. 그 AZ에 해당 tier의 subnet이 있어야 한다. `dynamodb`에는 쓰지 않는다 |
| `databases[].instances[].role` | | cluster에서는 instance icon label(`Writer`, `Reader`). 단독 instance에서는 이름 뒤 괄호(`Report DB (Standby)`) |
| `databases[].name` | | cluster 상자 label 또는 단독 instance label. 없으면 id |

사용자가 주지 않은 값은 묻는다. engine, cluster 여부, 놓일 subnet tier, instance가 있는 AZ와 개수는 임의로 채우지 않는다. `cluster`는 이렇게 정한다.

| 구성 | `cluster` |
|---|---|
| Aurora, MemoryDB, DocumentDB | `true` (instance가 하나여도) |
| RDS Multi-AZ DB cluster(writer 1 + reader 2) | `true` |
| RDS 단일 instance, Multi-AZ instance(standby), read replica | `false`. standby와 replica는 `instances`에 더하고 `role`에 적는다 |
| ElastiCache replication group, cluster mode | `true` |
| ElastiCache node 하나 | `false` |

## 배치

- DB는 자기 tier 행 안에서 YAML 순서대로 위에서 아래로 선다. 같은 tier에 Auto Scaling group이 있으면 그 아래에 선다.
- tier 행 높이는 DB 수만큼 늘어난다. 한 AZ에 instance가 여럿이면 그 subnet 안에 가로로 나란히 선다.
- regional 서비스는 VPC 아래에 왼쪽부터 `regional_services` 순서대로 서고, DynamoDB가 그 뒤에 선다. 선은 긋지 않는다.

## 작업 순서

1. VPC topology를 확정한다(`../akbun-drawio-vpc/README.md`의 필수 값).
2. DB 정보를 확정하고 `<name>.yaml`에 쓴다. `examples/`가 견본이다.
3. `scripts/generate_drawio.py`로 `.drawio`를 만든다. `FAIL`이면 빠진 값을 묻는다.
4. `확인 필요` 줄을 사용자에게 알린다. public tier에 놓인 DB, cluster가 아닌데 여러 개인 instance, 항상 cluster인 engine의 `cluster: false`, 한 AZ에 4개 이상인 instance가 나온다. 선이 DB를 지난다는 줄은 ELB 쪽 `lane`과 순서를 바꿔 없앤다.
5. `../akbun-drawio-vpc/scripts/validate_drawio_xml.py --workload`로 검증한다.
6. `../akbun-drawio-vpc/scripts/export_drawio.sh`로 PNG를 export하고 열어서 cluster 상자와 label이 다른 도형을 가리지 않는지 눈으로 확인한다.

## 빠른 실행

skill 디렉터리에서 예제를 `.drawio`로 만든다. `uv`가 없으면 YAML을 JSON으로 바꿔 `python3`으로 실행한다.

```bash
uv run scripts/generate_drawio.py examples/az2-cluster-and-instance.yaml -o /tmp/db.drawio
```

VPC 규칙과 workload cell을 함께 검증한다.

```bash
python3 ../akbun-drawio-vpc/scripts/validate_drawio_xml.py --workload /tmp/db.drawio
```

PNG로 export한다.

```bash
bash ../akbun-drawio-vpc/scripts/export_drawio.sh /tmp/db.drawio png /tmp/db.drawio.png
```

스크립트를 고친 뒤에는 selftest를 돌린다.

```bash
uv run scripts/generate_drawio.py --selftest
```

## 산출물

- 입력: `<name>.yaml`
- 원본: `<name>.drawio`
- export: `<name>.drawio.png`
- 최종 보고에는 export PNG 경로, DB마다 cluster 여부와 그렇게 정한 근거 한 줄, 실행한 검증 명령, 남은 `확인 필요` 항목을 포함한다.
