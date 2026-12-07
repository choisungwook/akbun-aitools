# AWS VPC Subnet Diagram Input

## Interview

그리기 전에 묻는 질문이다.

```text
다이어그램을 그리기 전에 VPC 정보를 확인해야 합니다.

1. VPC는 몇 개입니까?
2. 각 VPC의 이름과 CIDR은 무엇입니까? 모르면 10.x 대역으로 제안할까요?
3. 각 VPC의 AZ는 몇 개입니까?
4. 각 VPC의 subnet tier별 개수는 어떻게 됩니까? 예: public 2, application 2, db 2
5. subnet CIDR은 직접 지정하시겠습니까, 기본값으로 제안할까요?
6. IGW를 그릴까요? VPC별 yes/no로 알려주세요.
7. NAT GW를 그릴까요? yes이면 public subnet마다 1개(기본), AZ마다 1개, VPC에 1개 중에서 골라 주세요.
```

## YAML

YAML을 주면 interview 없이 그린다. VPC, AZ, tier, subnet은 개수 제한이 없고 VPC마다 구성이 달라도 된다.

| 필드 | 필수 | 설명 |
|---|---|---|
| `diagram.title` | | 그림 제목 |
| `diagram.output_name` | | 출력 파일 이름. 기본 `aws-vpc` |
| `diagram.vpc_columns` | | 여러 VPC를 놓는 열 수. 기본 `1`(세로로 쌓음) |
| `diagram.region` | | Region 이름. 주면 VPC와 regional 서비스를 감싸는 Region 경계를 그린다 |
| `regional_services[].id`, `type` | | VPC에 속하지 않는 서비스. VPC 아래에 왼쪽부터 icon으로 놓고(폭을 넘으면 줄바꿈) 선은 긋지 않는다. `type`은 `s3`, `dynamodb`, `secrets_manager`, `kms`, `cloudwatch`, `cloudwatch_logs`, `sqs`, `sns`, `ecr`, `ssm`. `name`은 icon label |
| `vpcs[].id`, `name`, `cidr` | O | VPC id는 그림 안에서 고유. id는 영문 소문자·숫자·하이픈. CIDR은 IPv4 |
| `vpcs[].azs[].id` | O | subnet의 `az`가 가리키는 값. `name`은 AZ label |
| `vpcs[].internet_gateway.enabled` | O | `true`/`false` |
| `vpcs[].nat_gateway.enabled` | O | `true`/`false` |
| `vpcs[].nat_gateway.placement` | | `per_public_subnet`(기본), `per_az`, `single` |
| `vpcs[].subnet_tiers[].name` | O | `public`이 들어 있으면 public subnet |
| `subnet_tiers[].subnets[].az`, `cidr` | O | 한 tier가 같은 AZ에 subnet을 여러 개 가져도 된다 |
| `subnet_tiers[].subnets[].name` | | 없으면 tier 이름과 AZ id로 만든다 |

예제:

| 파일 | 상황 |
|---|---|
| [examples/single-vpc.yaml](./examples/single-vpc.yaml) | VPC 1개, AZ 2개, public/application/db |
| [examples/multi-vpc.yaml](./examples/multi-vpc.yaml) | VPC 2개를 세로로, 두 번째 VPC는 IGW·NAT 없이 private만 |
| [examples/uneven-subnets.yaml](./examples/uneven-subnets.yaml) | AZ 3개와 1개인 VPC를 2열로, 한 AZ에 subnet 2개, 일부 AZ에만 있는 tier, NAT 1개 |

예제 하나를 PNG까지 만드는 명령이다.

```bash
uv run scripts/generate_drawio.py examples/uneven-subnets.yaml -o /tmp/uneven-subnets.drawio && python3 scripts/validate_drawio_xml.py /tmp/uneven-subnets.drawio && bash scripts/export_drawio.sh /tmp/uneven-subnets.drawio png /tmp/uneven-subnets.png
```

## 참고자료

- https://www.drawio.com/doc/faq/ai-drawio-generation
