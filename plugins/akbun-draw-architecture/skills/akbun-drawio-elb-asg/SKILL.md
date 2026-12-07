---
name: akbun-drawio-elb-asg
description: >
  AWS VPC draw.io 다이어그램 위에 ELB(ALB, NLB, NLB -> ALB), Auto Scaling group, EC2와 연결선을 얹어 `.drawio`로 만들고 PNG로 export한다.
  VPC topology YAML에 `load_balancers`, `auto_scaling_groups`를 더해 스크립트로 생성하고, 선이 겹치면 통로(lane)와 순서를 바꿔 다시 생성한다.
  Trigger on: "VPC에 ALB ASG 그려줘", "draw.io ELB Auto Scaling group", "NLB ALB EC2 다이어그램", "drawio elb asg".
disable-model-invocation: true
---

# draw.io로 VPC 위에 ELB와 Auto Scaling group 그리기

## 핵심 원칙

- 그리는 것은 ELB icon(ALB, NLB), Auto Scaling group, 그 안의 EC2 icon, 연결선(IGW -> ELB, ELB -> ELB, ELB -> Auto Scaling group, Auto Scaling group -> 다음 ELB)이다. AWS Cloud 경계는 그리지 않는다. Region 경계와 S3 같은 regional 서비스는 `../akbun-drawio-vpc/README.md`의 `diagram.region`, `regional_services`로 그린다.
- 좌표는 손으로 쓰지 않는다. topology YAML을 쓰고 `scripts/generate_drawio.py`가 계산한다. VPC, AZ, subnet, IGW, NAT 좌표는 같은 plugin의 `../akbun-drawio-vpc/scripts/generate_drawio.py`가 계산하고 이 skill의 스크립트가 그것을 불러 쓴다.
- 배치는 고정하지 않는다. ELB마다 어느 통로(`lane`)에 세울지, 어느 tier 높이에 둘지(`subnet_tier`), 목록 순서를 상황에 맞게 정한다. 판단 기준은 "선이 다른 요소를 지나지 않는가" 하나다.
- 생성 스크립트가 `확인 필요: ... 선 ...이 ...를 지납니다`를 출력하면 완료가 아니다. `lane`이나 순서를 바꿔 그 줄이 없어질 때까지 다시 생성한다. 구조상 없앨 수 없으면 가장 적은 배치를 고르고 남은 줄을 최종 보고에 옮긴다.
- 결과를 고칠 때는 `.drawio`가 아니라 YAML을 고쳐 다시 생성한다. draw.io에서 손으로 옮길 때를 위해 EC2는 Auto Scaling group의 자식이고, 선은 양 끝 도형에 붙어 있어 도형을 옮기면 따라온다.

## 입력

VPC 부분의 YAML 형식과 필수 값은 `../akbun-drawio-vpc/README.md`를 따른다. VPC 정보가 없으면 그 값부터 받는다. 그 위에 VPC마다 아래 두 목록을 더한다.

| 필드 | 필수 | 설명 |
|---|---|---|
| `load_balancers[].id` | O | VPC 안에서 고유. `auto_scaling_groups`의 id와도 겹치지 않는다 |
| `load_balancers[].type` | O | `alb` 또는 `nlb` |
| `load_balancers[].scheme` | O | `internet-facing`이면 IGW에서 선을 긋는다. `internal`이면 긋지 않는다 |
| `load_balancers[].subnet_tier` | O | icon을 세울 tier 행 |
| `load_balancers[].targets` | | 선을 그을 대상 id 목록. Auto Scaling group 또는 다른 load balancer(NLB -> ALB만). 없으면 선 없이 그리고 `확인 필요`를 낸다 |
| `load_balancers[].lane` | | icon을 세울 통로. `left`, `right`, 또는 숫자 `k`(k번째 AZ와 그다음 AZ 사이). 기본은 IGW가 서는 통로 |
| `load_balancers[].name` | | icon label. 없으면 id |
| `auto_scaling_groups[].id`, `subnet_tier` | O | 그 tier의 subnet이 있는 모든 AZ에 걸친 점선 상자 하나와 AZ마다 EC2 icon 1개 |
| `auto_scaling_groups[].targets` | | 이 group이 호출하는 다음 단계 load balancer id 목록. 상자에서 그 ELB로 선을 긋는다 |
| `auto_scaling_groups[].name`, `instance_label` | | 상자 label, EC2 icon label(기본 `EC2`) |

사용자가 주지 않은 값은 묻는다. ELB 개수와 종류, scheme, 각 ELB가 가리키는 대상, Auto Scaling group 개수와 각자 놓일 subnet tier는 임의로 채우지 않는다. `lane`과 목록 순서는 묻지 않고 아래 기준으로 정한다.

## 배치 판단

스크립트는 다음처럼 놓는다.

- AZ 사이 통로의 ELB는 자기 tier 행 안에서 위에서 아래로 선다. 같은 tier의 Auto Scaling group을 가리키는 ELB는 그 상자 바로 위에 서고, 나머지는 행 맨 위에 YAML 순서대로 선다.
- `left`, `right` 통로의 ELB는 같은 tier의 Auto Scaling group을 가리키면 그 상자 옆 가운데 높이에 서서 가로 직선으로 들어간다.
- 같은 통로 위아래로 이어지는 연결은 세로 직선이다. 통로가 다르면 한 번 꺾는다.
- tier 행 높이는 그 행에 선 ELB와 Auto Scaling group 수만큼 늘어난다.

`lane`은 이렇게 고른다.

| 상황 | 배치 |
|---|---|
| IGW -> ELB -> Auto Scaling group 사슬이 하나 | 전부 기본 통로. `lane`을 쓰지 않는다 |
| NLB -> ALB -> Auto Scaling group | NLB, ALB를 같은 tier에 이 순서로 적고 기본 통로에 둔다 |
| 3-tier처럼 한 사슬이 이어짐(ELB -> group -> 내부 ELB -> group) | 내부 ELB를 자기 대상과 같은 `subnet_tier`에 두고 전부 기본 통로. 앞 group의 `targets`에 내부 ELB를 적는다 |
| 서로 이어지지 않는 사슬이 둘 이상이고 Auto Scaling group이 서로 다른 tier | 첫 사슬은 기본 통로, 아래 tier를 가리키는 사슬의 ELB는 자기 대상과 같은 `subnet_tier`에 두고 `left`나 `right` |
| internet-facing ELB가 둘 이상 | 하나만 기본 통로, 나머지는 다른 통로. IGW에서 가는 선은 subnet 위쪽을 가로질러 내려온다 |
| 한 ELB가 Auto Scaling group 여럿을 가리킴 | 대상들을 위아래로 이웃하게 순서를 잡는다. 아래 대상으로 가는 선이 위 상자를 지나면 ELB를 `left`나 `right`로 옮긴다 |

## 작업 순서

1. VPC topology를 확정한다(`../akbun-drawio-vpc/README.md`의 필수 값).
2. ELB와 Auto Scaling group 정보를 확정하고 `<name>.yaml`에 쓴다. `examples/`가 견본이다.
3. `scripts/generate_drawio.py`로 `.drawio`를 만든다. `FAIL`이면 빠진 값을 묻는다.
4. `확인 필요` 줄 가운데 선·icon 겹침은 `lane`과 순서를 바꿔 없애고 다시 생성한다. NLB -> ALB가 아닌 load balancer 연결, IGW 없는 internet-facing처럼 구성 자체에 대한 줄은 사용자에게 알린다.
5. `../akbun-drawio-vpc/scripts/validate_drawio_xml.py --workload`로 검증한다.
6. `../akbun-drawio-vpc/scripts/export_drawio.sh`로 PNG를 export하고 열어서 선이 label이나 다른 도형을 가리지 않는지 눈으로 확인한다.

## 빠른 실행

skill 디렉터리에서 예제를 `.drawio`로 만든다. `uv`가 없으면 YAML을 JSON으로 바꿔 `python3`으로 실행한다.

```bash
uv run scripts/generate_drawio.py examples/az3-nlb-alb-two-asg.yaml -o /tmp/elb-asg.drawio
```

VPC 규칙과 workload cell을 함께 검증한다.

```bash
python3 ../akbun-drawio-vpc/scripts/validate_drawio_xml.py --workload /tmp/elb-asg.drawio
```

PNG로 export한다.

```bash
bash ../akbun-drawio-vpc/scripts/export_drawio.sh /tmp/elb-asg.drawio png /tmp/elb-asg.drawio.png
```

스크립트를 고친 뒤에는 selftest를 돌린다.

```bash
uv run scripts/generate_drawio.py --selftest
```

## 산출물

- 입력: `<name>.yaml`
- 원본: `<name>.drawio`
- export: `<name>.drawio.png`
- 최종 보고에는 export PNG 경로, 고른 `lane`과 그 이유 한 줄, 실행한 검증 명령, 남은 `확인 필요` 항목을 포함한다.
