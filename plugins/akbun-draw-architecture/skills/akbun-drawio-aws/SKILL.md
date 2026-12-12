---
name: akbun-drawio-aws
description: >
  AWS 아키텍처를 AWS 공식 Reference Architecture 스타일(공식 group 아이콘, 제목·부제, 번호 배지와 오른쪽 범례, 외부 행위자 상자)의 `.drawio`로 그리고 PNG로 export한다.
  배치는 고정 템플릿이 아니다. 사용자 요청, codebase(Terraform·CloudFormation·CDK), 읽기 전용 AWS CLI 조회 결과로 아키텍처를 파악한 뒤 무엇을 어느 경계·줄·열에 둘지 이 skill이 판단해 layout spec YAML로 쓰고, 스크립트는 크기·간격·스타일·선 경로·배지·범례를 계산하고 겹침을 검사한다.
  3-tier, EKS·ECS, serverless, multi-account landing zone, Transit Gateway·Site-to-Site VPN·Direct Connect hybrid network, multi-region을 같은 방식으로 그린다.
  Trigger on: "AWS 아키텍처 그려줘", "draw.io AWS architecture", "AWS reference architecture 스타일로", "landing zone 그려줘", "TGW VPN DX 다이어그램", "EKS 아키텍처 drawio", "이 terraform으로 아키텍처 그려줘".
disable-model-invocation: true
---

# AWS 아키텍처를 판단해서 draw.io로 그리기

## 역할 나누기

- 이 skill(당신)이 정하는 것: 무엇을 그릴지, 어떤 경계에 넣을지, 경계 안에서 줄(row)·열(column)·격자(grid) 중 무엇으로 어떤 순서로 놓을지, 어느 아이콘을 경계선에 붙일지(dock), 무엇을 겹침 상자(overlay)로 묶을지, 어떤 선에 번호를 붙일지.
- `scripts/render_drawio.py`가 정하는 것: 크기, 간격, AWS 공식 스타일, 선이 나가고 들어오는 자리와 꺾는 위치, 배지 자리, 범례, 제목 블록, 그리고 겹침 검사.
- 좌표를 손으로 쓰지 않는다. `.drawio`를 손으로 고치지 않는다. 고칠 때는 spec을 고쳐 다시 렌더한다.
- 한 아키텍처 유형에 한 배치를 외워서 쓰지 않는다. 아래 판단 순서를 매번 처음부터 밟는다. 같은 3-tier라도 외부 진입점, 주 흐름, 경계 수가 다르면 배치가 달라진다.

## 1. 아키텍처 파악

입력은 셋 중 있는 것을 모두 쓴다. 출처가 서로 다르면 사용자에게 어느 쪽이 맞는지 묻는다.

| 입력 | 하는 일 |
|---|---|
| 사용자 요청 | 서비스, 계정, 리전, 연결, 흐름을 목록으로 옮긴다. 빠진 경계(어느 계정·VPC·subnet에 있는지)는 묻는다 |
| codebase | `resource "aws_`, `AWS::`, `new .*(ec2\|eks\|rds\|lambda)` 같은 패턴으로 IaC를 찾는다. VPC·subnet·SG·LB·target group·IAM 관계와 `depends_on`, 참조로 연결을 뽑는다 |
| AWS CLI | 읽기 전용 명령만 쓴다(`describe-*`, `list-*`, `get-*`). 예: `aws ec2 describe-vpcs`, `describe-subnets`, `describe-transit-gateway-attachments`, `aws elbv2 describe-load-balancers`, `aws eks list-clusters`, `aws organizations list-accounts`. 생성·수정·삭제 명령은 쓰지 않는다. 계정 ID, ARN, 공인 IP는 그림에 넣지 않는다 |

codebase나 CLI에서 뽑은 구성은 그리기 전에 한 번 요약해 사용자 확인을 받는다. 요약은 경계 목록, 경계별 리소스, 주 흐름 한 줄이다.

그리지 않는 것: 사용자가 말하지 않은 IAM, KMS, CloudTrail, CloudWatch 같은 공통 서비스. 사용자가 원하면 "보조 서비스" 묶음으로 넣고 선은 긋지 않는다.

## 2. 제목과 부제

그리기 전에 이 그림이 답할 질문과 주 흐름을 정하고, 둘을 보고서 문서의 글제목처럼 문어체 명사구로 옮긴다.

1. 제목: 질문을 명사구로. `~ 구성`, `~ 구조`, `~ 경로`, `~ 아키텍처`로 끝낸다. 예: 질문 "주문 API는 어떻게 생겼나" → `서버리스 주문 API 구성`, "본사는 어떻게 VPC에 닿나" → `본사-AWS 하이브리드 연결 구조`. 의문문, 구어체(`~나`, `~까`), 영어 제목은 쓰지 않는다(서비스 이름은 원문).
2. 부제: 주 흐름을 시작점에서 끝까지 한 줄 명사구로. 예: `CloudFront와 ALB를 거쳐 웹 서버가 Aurora에 주문을 저장하는 구조`. 번호 배지 1, 2, 3…은 이 흐름을 따른다.

범례 문장은 보고서식 명사형 종결(`~함`, `~됨`, `~음`)로 쓰고 마침표를 찍지 않는다. 예: `ALB가 두 AZ의 웹 서버로 요청을 분산함`. 제목·부제·범례 모두 `~한다`, `~합니다`로 끝내지 않는다.

주 흐름이 둘 이상이면(예: 사용자 경로와 운영자 경로) 그림을 나눌지 사용자에게 묻는다. 물을 수 없으면 한 그림에 넣고 번호는 사용자 경로부터, 보조 경로는 그다음 번호로 잇는다.

## 3. 배치 판단

### 3.1 경계부터 정한다

경계는 실제로 존재하는 것만 그린다: AWS Cloud, Organizations, OU, account, Region, VPC, AZ, subnet, 온프레미스 데이터센터. 논리 묶음(Auto Scaling group, EKS cluster, Aurora cluster, "동기 경로")은 경계가 아니라 overlay로 그린다. overlay는 형제 배치를 바꾸지 않고 이미 놓인 아이콘을 감싼다(멤버를 담은 경계의 위 여백만 overlay 제목만큼 늘어난다).

경계 안 중첩 순서: AWS Cloud → (Organizations → OU →) account → Region → VPC → subnet → 아이콘. 그리는 데 필요 없는 층은 건너뛴다(계정이 하나면 account 경계 없음). OU는 `generic` 점선 경계다.

subnet은 기본으로 tier마다 상자 하나다. 상자 이름에 AZ 수를 적고(`Public subnet ×2 AZ`), AZ마다 복제된 리소스는 아이콘 하나에 부제로 적는다(`Auto Scaling ×2 AZ`, `writer + reader`, `primary + standby`). AZ 열(grid의 `az_columns`)로 펼쳐 subnet·리소스를 AZ마다 그리는 것은 사용자가 AZ별 그림을 원하거나, 그림의 질문이 AZ 장애·subnet 라우팅일 때뿐이다(`three-tier-web-az.yaml`). 펼친 그림에서 ALB·NLB는 AZ 사이 통로 열에 하나, 리소스가 없는 subnet은 그리지 않는다. AZ 장애가 질문이면 장애 AZ 이름에 `(장애)`를 붙이고, 그 AZ의 아이콘을 빨간 `generic` overlay(`color: "#DD344C"`)로 묶고, 넘어가는 경로(failover, standby 승격)를 점선으로 긋는다.

subnet 안에 두는 것: VPC에 ENI를 두는 리소스(EC2, ECS task, EKS node, ALB·NLB, NAT, RDS, Aurora, ElastiCache, VPC 안 Lambda). VPC 밖 Region 안: S3, DynamoDB, EFS(mount target은 그리지 않음), ECR, EKS control plane, Secrets Manager, CloudWatch 같은 regional 서비스. Client VPN endpoint는 VPC 경계선에 dock한다(3.3). AWS Cloud 안 Region 밖: CloudFront, Route 53, Global Accelerator 같은 전역 서비스.

### 3.2 주 방향을 고른다

주 흐름이 가장 많이 지나는 경계의 모양으로 방향을 고른다. 아래 표는 출발점이지 정답이 아니다.

| 아키텍처의 성격 | 주 방향과 구조 |
|---|---|
| 사용자 → 진입점 → 계산 → 데이터가 한 VPC 안에서 층을 이룸(3-tier, EKS, ECS) | 위 → 아래. 외부 행위자를 맨 위, VPC는 `column`으로 tier별 subnet 상자를 위에서 아래로(public → app → data). AZ별로 펼칠 때만 `grid`로 행 = tier, 열 = AZ에 AZ 사이 빈 통로 열 |
| 단계가 차례로 이어지는 처리(serverless API, 데이터 파이프라인, CI/CD) | 왼쪽 → 오른쪽. 같은 단계 묶음은 한 행. 분기는 아래 행으로 내리고, 갈라지는 아이콘 바로 아래 열에 둔다 |
| 조직 구조(Organizations, landing zone) | 위 → 아래 나무. 관리 계정을 맨 위, OU를 한 행, 각 OU 안에 계정을 세로로. OU 순서는 계정 사이 선이 이웃끼리만 이어지게 정한다 |
| 허브와 스포크(TGW, hybrid network) | 왼쪽 → 오른쪽. 온프레미스 → 연결 경로(DX, VPN) → 허브 계정(TGW) → 스포크 계정들. 허브는 가운데, 스포크는 허브 옆 한 열에 세로로. 스포크가 셋 이상 홀수면 스포크 묶음에 `align_y: <허브>`를 걸어 가운데 스포크를 허브와 일직선으로 둔다(사용자가 계정을 말하지 않았으면 account 경계 없이 `generic` 묶음 하나). egress·inspection VPC는 허브 계정 안 TGW 아래. egress VPC의 IGW는 아래 경계선에 dock하고, 인터넷 상자는 AWS Cloud 아래에 두어 IGW에 `align_x`로 맞춘다 |
| 같은 구성을 여러 곳에 복제(multi-region, multi-AZ DR) | 복제본을 나란히 한 행(`group: layout`으로 감싼다). 전역 서비스(Route 53, CloudFront)를 복제본 위 가운데. 복제 선은 같은 높이의 아이콘끼리 가로로 |

### 3.3 진입점은 한 줄로

CloudFront, API Gateway, ALB, NLB, Global Accelerator처럼 바깥 요청을 받는 엔드포인트는 그림에서 가장 먼저 읽히는 부분이다. 여기가 복잡하면 그림 전체가 복잡해 보인다.

- 진입 경로는 외부 행위자 → 진입점 → (관문) → 첫 처리 단계까지 이웃끼리만 잇는 일직선 사슬이다. 사슬의 요소마다 `align_x`(위→아래 그림) 또는 `align_y`(왼→오른쪽 그림)로 마지막 진입점에 맞춰 한 선 위에 세운다.
- 외부 행위자는 흐름이 들어오는 쪽 바깥에 두고, 첫 진입점 하나에만 실선을 긋는다. 인터넷·SaaS·본사처럼 사람이 아닌 바깥 끝점도 `external` 상자다. 운영자 같은 보조 행위자는 주 행위자와 다른 면(옆)에 두고 자기 진입점(EKS API, Client VPN)으로 들어간다. 최상위가 위→아래면 주 행위자 아래에 `group: layout`의 `row`를 두고 그 안에 [AWS Cloud, 보조 행위자]를 넣는다(`eks-platform.yaml`). 로그인(Cognito), DNS(Route 53)처럼 사용자가 먼저 들르는 곳은 따로 선을 긋지 않는다. 진입점이 그것을 부르는 선으로 그리거나(API Gateway → Cognito) 진입점 부제로 적는다(`WAF · Route 53 alias`).
- 진입점 앞에 붙는 보호·이름 서비스(WAF, Shield, ACM, Route 53)는 사용자가 따로 묻지 않으면 아이콘으로 그리지 않고 진입점 부제로 접는다.
- 진입점은 역할마다 아이콘 하나다. ALB·NLB는 public subnet 상자 안의 아이콘 하나다(AZ별로 펼친 그림에서만 AZ 사이 통로 열). 갈라짐은 진입점 다음에서 시작한다.
- 경계를 드나드는 관문(IGW, VGW, Client VPN endpoint, TGW attachment가 VPC를 대표할 때)은 그 경계선에 `dock`한다. 바깥에서 들어오는 쪽 면을 고르고 `align_x`·`align_y`로 사슬의 다음 아이콘에 맞춘다. 그림의 질문이 네트워크가 아니면 IGW·NAT는 빼고 진입점에서 바로 잇는다.

### 3.4 순서와 정렬

- 형제 순서는 주 흐름 순서다. 선이 이웃끼리만 이어지게 놓으면 선이 다른 상자를 지나지 않는다.
- 여러 경계에 걸쳐 같은 역할이 같은 높이에 있어야 하면(리전별 tier, AZ별로 펼친 tier) `grid`나 같은 순서의 `column`을 쓴다.
- regional 서비스는 VPC 옆 한 열에 모은다. 그 열은 VPC에서 선이 나가는 쪽에 붙인다.
- 한 subnet에 아이콘이 둘 이상이면 `layout: row`로 주 흐름 아이콘을 먼저 놓는다. 아래 tier subnet(아이콘 하나, `column`)의 아이콘은 `align_x`로 그 아이콘 밑에 세운다. `align_x`는 `column` 부모 안에서만, `align_y`는 `row` 부모 안에서만 쓸 수 있다(dock은 면 방향만 따른다).
- 비어 있는 자리는 `{empty: true}`로 grid 칸을 비운다. 선이 지나갈 통로가 필요할 때 쓴다.

### 3.5 선과 번호

- 선은 꺾이지 않는 일직선이 먼저다. 렌더러는 두 끝이 160px 안으로 어긋난 선을 보면 한쪽 끝(또는 그 상자)을 밀어 자동으로 일직선으로 맞춘다. 더 멀리 어긋난 주 흐름은 `align_x`·`align_y`로 맞춘다. 맞출 자리가 없으면 렌더러가 여백을 늘려 다시 배치한다.
- 선은 주 흐름과 사용자가 말한 연결만 긋는다. 출발과 도착의 역할이 같은 선이 여럿이면(웹 서버 두 대 → writer) 하나만 긋는다. 도착이 서로 다르면(TGW → prod·stage·dev) 모두 긋는다. VPC 전체를 가리킬 때는 선 끝을 경계 id로 둔다.
- 실선은 요청·데이터 경로, 점선(`dashed: true`)은 비동기, 복제, 백업·대체 경로, 관리 경로다.
- 번호(`step`)는 주 흐름의 단계마다 하나. 같은 단계의 선이 여럿이면 첫 선에만 붙인다. 범례 `steps`에 번호마다 제목과 한 문장을 쓴다.
- 선의 출입 면은 스크립트가 고른다. 결과가 어색할 때만 `exit`, `entry`(top·bottom·left·right)를 쓴다.

## 4. spec 작성

형식은 `references/spec-format.md`다. 예시는 `examples/`에 성격이 다른 아키텍처마다 하나씩 있다. 예시는 형식을 보는 견본이다. 배치는 3절 판단으로 새로 정한다.

| 예시 | 보여 주는 판단 |
|---|---|
| `three-tier-web.yaml` | 위→아래 진입 사슬(사용자 → CloudFront → IGW → ALB) 한 줄, tier별 subnet 상자, 복제는 부제 |
| `three-tier-web-az.yaml` | 같은 구성을 AZ별로 펼친 그림. AZ grid와 통로 열, overlay(ASG, Aurora cluster) |
| `eks-platform.yaml` | 진입 사슬 한 줄, 운영자는 보조 행위자로 옆에서 `align_y` |
| `serverless-api.yaml` | 왼→오른쪽, 진입점 API Gateway 하나와 Cognito를 진입점이 부르는 선으로, 분기를 갈라지는 아이콘 아래 열로 |
| `landing-zone.yaml` | 조직 나무, OU 순서를 선이 이웃끼리 이어지게 |
| `hybrid-network.yaml` | 허브와 스포크, 연결 경로 열, 주·백업 경로 실선·점선 |
| `multi-region-dr.yaml` | 복제본 나란히, 전역 서비스 위, 같은 높이 복제 선 |

## 5. 렌더와 검사 반복

spec에서 `.drawio`를 만든다. 경고 줄은 `확인 필요:`로 시작한다.

```bash
uv run scripts/render_drawio.py spec.yaml -o out.drawio
```

`FAIL`은 spec 오류(모르는 아이콘, 없는 id, 중복 id)다. 고치고 다시 돌린다. `확인 필요` 줄은 배치 판단을 다시 하라는 신호다. 스크립트가 꺾는 위치, 출입 자리, 배지 자리, 제목 위치를 이미 바꿔 본 뒤에 남은 것이라 spec의 배치를 바꿔야 없어진다.

| 경고 | 먼저 바꿀 것 |
|---|---|
| 선이 관계없는 경계를 가로지릅니다 | 두 끝을 이웃하게 형제 순서를 바꾼다. 안 되면 외부 행위자나 regional 서비스 열을 흐름 쪽으로 옮긴다 |
| 선이 아이콘을 지납니다 | 가운데 아이콘을 다른 행·열로 옮기거나 `empty` 칸으로 통로를 연다 |
| 같은 통로를 겹쳐 지납니다 | 두 선 중 의미가 겹치는 선을 지우거나 한쪽 끝을 다른 면으로 `exit`·`entry` |
| 경계선 위를 지납니다, 제목을 지납니다 | 끝 아이콘을 경계 안쪽으로 한 칸 옮기거나 경계 순서를 바꾼다 |
| 외부 행위자에서 선 N개가 나갑니다 | 3.3대로 첫 진입점 하나만 남기고 나머지는 진입점이 부르는 선이나 부제로 바꾼다 |
| 한 줄로 맞추려면 부모가 좁습니다 | 맞출 대상을 부모 안쪽으로 옮기거나 `align_*`을 사슬의 다른 요소에 건다 |
| overlay 상자가 다른 아이콘을 덮습니다 | 덮인 아이콘을 다른 행으로 옮기거나 overlay 멤버를 같은 행으로 모은다 |
| 배지가 다른 요소와 겹칩니다 | 그 선의 출발 아이콘 주변에 빈 칸을 두거나 그룹 `gap`을 넓힌다 |

경고가 0줄이 될 때까지 반복한다. 렌더 6번(YAML 오류·`FAIL`은 세지 않음) 안에 0줄이 안 되거나 구조상 없앨 수 없으면(예: 허브에 스포크가 5개 이상) 경고가 가장 적었던 배치를 고르고 남은 줄을 최종 보고에 옮긴다.

## 6. export와 눈 확인

`.drawio`를 PNG로 export한다.

```bash
bash ../akbun-drawio-vpc/scripts/export_drawio.sh out.drawio png out.png
```

draw.io Desktop이 필요하다(없으면 `DRAWIO_CLI`에 CLI 경로). PNG를 열어 아래를 본다. 스크립트가 못 보는 것들이다.

1. 제목이 그림의 질문을 담은 보고서식 명사구이고, 부제가 주 흐름 한 줄 명사구다.
2. 번호를 1부터 따라가면 주 흐름이 끊기지 않고 읽힌다.
3. 시선이 주 방향(위→아래 또는 왼→오른쪽)으로 한 번 흐르고, 되돌아오는 선이 없다.
4. 경계 이름에 계정 ID, ARN, 공인 IP가 없다.
5. 빈 상자, 너무 넓은 빈자리가 없다. 있으면 그 경계의 `layout`이나 형제 순서를 바꾼다.

## 산출물

- `<name>.yaml`(layout spec), `<name>.drawio`, `<name>.png`
- 최종 보고: PNG 경로, 실행한 명령, 남은 `확인 필요` 줄, 1절에서 사용자 확인 없이 추정한 것
