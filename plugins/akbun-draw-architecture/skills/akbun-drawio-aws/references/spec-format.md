# layout spec 형식

`scripts/render_drawio.py`가 읽는 YAML(또는 JSON) 형식이다. 좌표와 크기는 없다. 무엇을 어디에 어떤 순서로 둘지만 쓴다.

## 최상위

| 키 | 필수 | 설명 |
|---|---|---|
| `title` | O | 그림의 질문을 담은 보고서식 명사구(`~ 구성`, `~ 구조`). 30px 굵게 |
| `subtitle` | | 주 흐름 한 줄 명사구(`~하는 구조`), 마침표 없음. 16px |
| `layout` | | 최상위 요소 배치. `column`(기본, 위→아래), `row`(왼→오른쪽), `grid` |
| `gap` | | 최상위 요소 사이 간격 px. 기본 60 |
| `body` | O | 요소 목록 |
| `overlays` | | 이미 놓인 아이콘을 감싸는 상자 목록 |
| `edges` | | 선 목록 |
| `steps` | | 범례. `{n, title, text}` 목록. `text`는 `~함`·`~됨` 종결, 마침표 없음. 번호마다 `edges`의 `step`이 있어야 한다 |
| `legend` | | `off`면 범례를 그리지 않는다. `steps`가 비어도 범례는 없다 |
| `legend_title`, `dashed_note` | | 범례 제목(기본 `흐름`), 점선 설명 줄(점선이 있을 때만 나온다) |

## 요소

요소는 셋 중 하나다. `id`는 전체에서 고유하다.

아이콘은 `icon`을 가진다.

| 키 | 설명 |
|---|---|
| `icon` | 아래 별칭 또는 `aws4:<draw.io shape 이름>`. 별칭에 없는 서비스는 `aws4:`와 `color`를 쓰고, sub-resource 모양이면 `service: false` |
| `label`, `sub` | 아이콘 아래 이름과 기울임 부제. 부제는 역할이나 규모(`6 tasks`, `CDN + WAF`) |
| `dock` | `top`·`bottom`·`left`·`right`. 부모 경계선 위에 아이콘 중심을 둔다. 배치 흐름에서 빠지므로 grid 칸을 차지하지 않는다. 라벨은 아이콘 오른쪽 |
| `col`, `row` | dock 위치. 부모가 grid면 그 열 가운데(`top`·`bottom`) 또는 그 행 가운데(`left`·`right`) |
| `at` | dock 위치. grid가 아닐 때 경계선 길이의 비율(기본 0.5). 다른 아이콘에 맞출 때는 `align_x`(top·bottom dock)·`align_y`(left·right dock)가 낫다 |
| `span` | grid에서 가로로 차지하는 칸 수 |
| `align_x`, `align_y` | 다른 요소 id. 부모가 쌓는 방향과 수직으로만 밀어 그 요소 중심과 한 선에 맞춘다(`align_x`는 `column` 부모, `align_y`는 `row` 부모, 아니면 `FAIL`. dock 아이콘은 부모와 무관하게 top·bottom이면 `align_x`, left·right면 `align_y`). 경계에도 쓴다. 경계는 안 아이콘들의 가운데(맨 앞과 맨 끝 아이콘 중심의 중간)를 기준으로 맞춘다. 맞출 자리가 없으면 렌더러가 그쪽 여백을 늘려 다시 배치한다. 대상은 부모가 달라도 된다. 진입 사슬을 일직선으로 세울 때 쓴다 |

경계는 `group`을 가진다.

| 키 | 설명 |
|---|---|
| `group` | `aws_cloud`, `region`, `vpc`, `public_subnet`, `private_subnet`, `account`, `corporate_dc`, `asg`, `ec2_contents`, `security_group`, `external`(사용자·클라이언트 상자), `generic`(점선, OU·논리 묶음), `layout`(테두리 없음, 배치용) |
| `label` | 경계 이름. VPC는 이름과 CIDR을 한 줄로. tier별 subnet은 `Public subnet ×2 AZ`처럼 CIDR 없이, AZ별로 펼친 subnet은 이름과 CIDR |
| `layout` | `column`(기본), `row`, `grid` |
| `cols` | grid 열 수. 자식은 왼쪽 위부터 행 우선으로 채운다 |
| `az_columns` | grid 열마다 AZ 점선 상자 이름. 통로 열은 `null` |
| `gap` | 자식 사이 간격 px. 기본 30 |
| `color`, `solid` | `generic` 테두리·글자 색, 실선 여부 |
| `min_w`, `min_h` | 최소 크기 px |

빈 칸은 `{empty: true}`다. grid 칸을 비워 선이 지나갈 통로를 만든다.

## overlay

Auto Scaling group처럼 이미 놓인 아이콘들을 감싸는 overlay 예시다.

```yaml
overlays:
  - {id: asg, group: asg, label: Auto Scaling group, over: [web-a, web-b]}
```

`over`의 아이콘들을 `pad`(기본 12px)만큼 띄워 감싼다. `group`은 경계 종류와 같고 `color`, `solid`를 쓸 수 있다. 멤버를 담은 경계는 overlay 제목 자리만큼 위 여백이 늘어난다.

## 선

| 키 | 설명 |
|---|---|
| `from`, `to` | 아이콘 또는 경계 id |
| `label` | 선 가운데 11px 글자. 2~3단어 |
| `step` | 번호 배지. 출발 쪽에 놓인다 |
| `dashed` | 점선. 비동기, 복제, 백업·대체, 관리 경로 |
| `both` | 양방향 화살표 |
| `exit`, `entry` | 출입 면 강제. 기본은 두 상자의 상대 위치로 고른다 |
| `mid` | Z자 선의 꺾는 위치(0~1). 기본은 아무것도 지나지 않는 위치를 찾는다 |

## 아이콘 별칭

| 분류 | 별칭 |
|---|---|
| 외부 | `users`, `user`, `client`, `mobile`, `server`, `servers`, `datacenter`, `internet`, `router` |
| 네트워크 | `route53`, `cloudfront`, `vpc`, `tgw`, `tgw_attachment`, `dx`, `s2s_vpn`, `vpn`, `client_vpn`, `vgw`, `cgw`, `global_accelerator`, `cloud_wan`, `alb`, `nlb`, `gwlb`, `igw`, `nat`, `endpoint`, `network_firewall`, `resolver` |
| 계산·컨테이너 | `ec2`, `instance`, `instances`, `lambda`, `lambda_fn`, `autoscaling`, `fargate`, `ecs`, `eks`, `ecr`, `container` |
| 데이터 | `aurora`, `rds`, `dynamodb`, `elasticache`, `aurora_instance`, `rds_instance`, `db_standby`, `db_replica`, `cache_node`, `s3`, `bucket`, `efs`, `backup` |
| 연동·분석 | `api_gateway`, `sqs`, `sns`, `eventbridge`, `step_functions`, `kinesis`, `athena`, `glue` |
| 관리 | `organizations`, `control_tower`, `cloudtrail`, `cloudwatch`, `config`, `ssm`, `account`, `management_account`, `ou` |
| 보안 | `iam`, `identity_center`, `guardduty`, `security_hub`, `waf`, `shield`, `kms`, `secrets_manager`, `cognito`, `firewall_manager`, `directory_service` |

서비스 아이콘은 AWS 분류 색 사각형(`resourceIcon`), `alb`·`nat`·`instance` 같은 sub-resource는 선 모양 아이콘이다. 같은 그림에서 서비스와 그 안의 자원을 구분할 때 이 차이를 쓴다(예: VPC 안 노드는 `instance`, VPC 밖 서비스는 `ec2`가 아니라 `eks`).
