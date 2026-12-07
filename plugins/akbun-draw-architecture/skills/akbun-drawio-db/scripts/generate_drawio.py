#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""VPC topology YAML/JSON + databases -> .drawio.

VPC 좌표는 ../akbun-drawio-vpc, tier 행 안의 세로 순서와 ELB·Auto Scaling group은
../akbun-drawio-elb-asg의 스크립트가 맡고, 이 스크립트는 DB cluster 상자와 instance icon을 얹는다.

usage:
  uv run scripts/generate_drawio.py topology.yaml [-o out.drawio]
  uv run scripts/generate_drawio.py --selftest
"""
import argparse
import copy
import importlib.util
import sys
import tempfile
from pathlib import Path

def load_script(skill):
  """같은 plugin의 다른 skill 스크립트를 이름이 겹치지 않게 불러온다."""
  scripts = Path(__file__).resolve().parents[2] / skill / "scripts"
  sys.path.append(str(scripts))
  spec = importlib.util.spec_from_file_location(skill.replace("-", "_"), scripts / "generate_drawio.py")
  module = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(module)
  return module


elbgen = load_script("akbun-drawio-elb-asg")
vpcgen = elbgen.vpcgen
BAND_INSET, ICON, TopologyError, cell, need, slug = elbgen.BAND_INSET, elbgen.ICON, elbgen.TopologyError, elbgen.cell, elbgen.need, elbgen.slug

HALF = ICON / 2
COLOR = "#C925D1"
CLUSTER_H = 112
CLUSTER_ICON_Y = 36
INSTANCE_H = 76
BADGE = 24

# engine -> (instance icon, cluster 상자에 붙는 서비스 icon, cluster 여부가 정해져 있으면 그 값)
ENGINES = {
  "aurora": ("aurora_instance", "aurora", True),
  "rds": ("rds_instance", "rds", None),
  "elasticache": ("elasticache_for_redis", "elasticache", None),
  "memcached": ("elasticache_for_memcached", "elasticache", None),
  "memorydb": ("memorydb_for_redis", "memorydb_for_redis", True),
  "documentdb": ("documentdb_with_mongodb_compatibility", "documentdb_with_mongodb_compatibility", True),
}
# VPC 밖 regional 서비스. subnet에 놓지 않고 topology의 regional_services로 넘긴다.
REGIONAL = ("dynamodb",)

INSTANCE_STYLE = vpcgen.STYLE["icon"].replace("fillColor=#8C4FFF", f"fillColor={COLOR}")
BADGE_STYLE = f"sketch=0;points=[];outlineConnect=0;fillColor={COLOR};strokeColor=#ffffff;dashed=0;html=1;aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4."
CLUSTER_STYLE = f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor=none;strokeColor={COLOR};strokeWidth=1.5;fontColor={COLOR};fontSize=12;fontStyle=1;verticalAlign=top;align=center;spacingTop=4;container=1;collapsible=0;recursiveResize=0;pointerEvents=0;"


def plan_vpc(vpc):
  """입력을 검사하고, elb-asg 행 계획에 끼울 band를 정한다."""
  where = f"vpc {slug(vpc['id'])}"
  warnings = []
  az_ids = [slug(az["id"]) for az in vpc["azs"]]
  tiers = {str(tier["name"]): tier for tier in vpc["subnet_tiers"]}
  seen = {slug(item["id"]) for item in (vpc.get("load_balancers") or []) + (vpc.get("auto_scaling_groups") or []) if item.get("id")}
  bands = []
  for db in vpc.get("databases") or []:
    did = slug(need(db, "id", f"{where} databases"))
    dwhere = f"{where} db {did}"
    if did in seen:
      raise TopologyError(f"{dwhere}: id가 이 VPC의 다른 리소스와 중복됩니다")
    seen.add(did)
    engine = need(db, "engine", dwhere)
    if engine in REGIONAL:
      if db.get("subnet_tier") or db.get("instances"):
        raise TopologyError(f"{dwhere}: {engine}는 VPC 밖 regional 서비스라 subnet_tier, instances를 둘 수 없습니다")
      continue
    if engine not in ENGINES:
      raise TopologyError(f"{dwhere}: engine은 {sorted(ENGINES) + sorted(REGIONAL)} 중 하나여야 합니다")
    if not isinstance(db.get("cluster"), bool):
      raise TopologyError(f"{dwhere}: 'cluster'는 true/false여야 합니다")
    fixed = ENGINES[engine][2]
    if fixed is not None and db["cluster"] != fixed:
      warnings.append(f"{dwhere}: {engine}는 항상 cluster입니다. cluster: true인지 확인하세요")
    tier_name = need(db, "subnet_tier", dwhere)
    if tier_name not in tiers:
      raise TopologyError(f"{dwhere}: subnet_tier '{tier_name}'가 이 VPC에 없습니다")
    if vpcgen.is_public(tiers[tier_name]):
      warnings.append(f"{dwhere}: DB가 public tier에 있습니다")
    tier_azs = {slug(subnet["az"]) for subnet in tiers[tier_name]["subnets"]}
    for instance in need(db, "instances", dwhere):
      az = slug(need(instance, "az", f"{dwhere} instance"))
      if az not in az_ids:
        raise TopologyError(f"{dwhere}: az '{az}'가 이 VPC의 azs에 없습니다")
      if az not in tier_azs:
        raise TopologyError(f"{dwhere}: az '{az}'에는 tier '{tier_name}'의 subnet이 없습니다")
    if not db["cluster"] and len(db["instances"]) > 1:
      warnings.append(f"{dwhere}: cluster가 아닌데 instance가 {len(db['instances'])}개입니다. 상자 없이 icon만 그립니다. Multi-AZ standby나 read replica면 role에 적으세요")
    bands.append({"id": did, "subnet_tier": tier_name, "_band_height": CLUSTER_H if db["cluster"] else INSTANCE_H})
  vpc["_bands"] = bands
  return warnings


def overlay(vpc, geo, rows, _warnings):
  """elb-asg가 정한 행 위치(rows) 위에 DB cell을 만든다. 좌표는 VPC 원점 기준."""
  vid = geo["vid"]
  parent = f"grp-vpc-{vid}"
  row_top = {str(tier["name"]): top for tier, top in zip(vpc["subnet_tiers"], geo["row_tops"])}
  subnet_x = [x + vpcgen.AZ_PAD for x in geo["az_x"]]
  subnet_w = geo["subnet_w"]
  out = []
  for db in vpc.get("databases") or []:
    did = slug(db["id"])
    name = db.get("name", db["id"])
    icon, badge, _ = ENGINES[db["engine"]]
    top = row_top[db["subnet_tier"]] + rows[db["subnet_tier"]][did]
    by_az = {}
    for instance in db["instances"]:
      by_az.setdefault(geo["az_ids"].index(slug(instance["az"])), []).append(instance)
    # 한 AZ에 instance가 여럿이면 그 subnet 안에 가로로 고르게 놓는다.
    spots = []
    for index, group in sorted(by_az.items()):
      for order, instance in enumerate(group):
        spots.append((subnet_x[index] + subnet_w * (order + 1) / (len(group) + 1) - HALF, instance))
    # cluster면 instance는 상자의 자식이라 상자 원점 기준, 아니면 VPC 원점 기준 좌표다.
    box_parent, x0, icon_y = parent, 0, top + 4
    if db["cluster"]:
      x0 = subnet_x[min(by_az)] + BAND_INSET
      width = subnet_x[max(by_az)] + subnet_w - BAND_INSET - x0
      box_parent, icon_y = f"grp-db-{vid}-{did}", CLUSTER_ICON_Y
      out.append(cell(box_parent, name, CLUSTER_STYLE, parent, x0, top, width, CLUSTER_H))
      out.append(cell(f"svc-db-{vid}-{did}-badge", "", BADGE_STYLE + badge + ";", box_parent, 8, 8, BADGE, BADGE))
    for number, (x, instance) in enumerate(spots, 1):
      label = instance.get("role") or instance.get("name") or ("" if db["cluster"] else name)
      out.append(cell(f"svc-db-{vid}-{did}-{number}", label, INSTANCE_STYLE + icon + ";", box_parent, x - x0, icon_y, ICON, ICON))
  return out


def generate(topology):
  """(xml, warnings)를 돌려준다. YAML에 load_balancers, auto_scaling_groups가 있으면 함께 그린다."""
  topology = copy.deepcopy(topology)
  vpcgen.check_topology(topology)
  warnings = []
  for vpc in topology["vpcs"]:
    warnings += plan_vpc(vpc)
    databases = vpc.get("databases") or []
    topology.setdefault("regional_services", []).extend(
      {"id": db["id"], "type": db["engine"], "name": db.get("name", db["id"])} for db in databases if db["engine"] in REGIONAL)
    vpc["databases"] = [db for db in databases if db["engine"] not in REGIONAL]
  xml, base_warnings = elbgen.generate(topology, extra=overlay)
  return xml, base_warnings + warnings


def selftest():
  import validate_drawio_xml as validator

  def vpc(az_ids, tiers, databases, **more):
    counter = iter(range(1, 250))
    return {
      "id": "v", "name": "V", "cidr": "10.0.0.0/16", "azs": [{"id": az} for az in az_ids],
      "internet_gateway": {"enabled": True}, "nat_gateway": {"enabled": False},
      "subnet_tiers": [{"name": name, "subnets": [{"az": az, "cidr": f"10.0.{next(counter)}.0/24"} for az in az_ids]} for name in tiers],
      "databases": databases, **more,
    }

  def run(item):
    xml, warnings = generate({"vpcs": [item]})
    with tempfile.NamedTemporaryFile("w", suffix=".drawio", delete=False) as handle:
      handle.write(xml)
    validator.validate_file(handle.name, workload=True)
    return xml, warnings

  aurora = {"id": "orders", "engine": "aurora", "cluster": True, "subnet_tier": "db", "instances": [{"az": "a", "role": "Writer"}, {"az": "b", "role": "Reader"}]}
  single = {"id": "report", "engine": "rds", "cluster": False, "subnet_tier": "db", "instances": [{"az": "a"}]}
  table = {"id": "sessions", "engine": "dynamodb"}

  # cluster는 상자 1개 + badge 1개 + instance 2개, 단독 instance는 상자 없이 icon 1개, DynamoDB는 VPC 아래 regional icon 1개.
  xml, warnings = run(vpc("ab", ["public", "db"], [aurora, single, table]))
  assert xml.count('id="grp-db-') == 1 and xml.count('id="svc-db-v-orders-') == 3 and xml.count('id="svc-db-v-report-') == 1, xml
  assert xml.count('id="svc-regional-sessions"') == 1 and not warnings, warnings

  # ELB·ASG와 같은 YAML에서 함께 그린다. DB band는 같은 tier의 ASG 아래에 선다.
  xml, warnings = run(vpc("abc", ["public", "app"], [dict(aurora, subnet_tier="app")],
    load_balancers=[{"id": "alb", "type": "alb", "scheme": "internet-facing", "subnet_tier": "public", "targets": ["web"]}],
    auto_scaling_groups=[{"id": "web", "subnet_tier": "app"}]))
  assert xml.count('id="grp-asg-') == 1 and xml.count('id="grp-db-') == 1 and not warnings, warnings

  # 확인 필요: Aurora인데 cluster false, cluster가 아닌데 instance 2개, public tier.
  _, warnings = run(vpc("ab", ["public"], [dict(aurora, cluster=False, subnet_tier="public")]))
  assert len(warnings) == 3, warnings

  # 실패: DynamoDB를 subnet에, 없는 engine, subnet이 없는 AZ, cluster 값 누락.
  uneven = vpc("ab", ["db"], [dict(single, instances=[{"az": "b"}])])
  uneven["subnet_tiers"][0]["subnets"].pop()
  bad = [vpc("ab", ["db"], [dict(table, subnet_tier="db")]), vpc("ab", ["db"], [dict(single, engine="oracle")]), uneven,
         vpc("ab", ["db"], [{k: v for k, v in single.items() if k != "cluster"}])]
  for item in bad:
    try:
      generate({"vpcs": [item]})
      raise AssertionError("must fail")
    except TopologyError:
      pass
  print("OK: selftest passed")


def main():
  parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  parser.add_argument("topology", nargs="?", help="topology .yaml 또는 .json")
  parser.add_argument("-o", "--output", help="기본값: <diagram.output_name>.drawio")
  parser.add_argument("--selftest", action="store_true")
  args = parser.parse_args()
  if args.selftest:
    return selftest()
  if not args.topology:
    parser.error("topology 파일이 필요합니다")
  topology = vpcgen.load(args.topology)
  try:
    xml, warnings = generate(topology)
  except TopologyError as exc:
    print(f"FAIL: {exc}", file=sys.stderr)
    raise SystemExit(1)
  output = Path(args.output or f"{(topology.get('diagram') or {}).get('output_name', 'aws-db')}.drawio")
  output.write_text(xml, encoding="utf-8")
  for warning in warnings:
    print(f"확인 필요: {warning}")
  print(output)


if __name__ == "__main__":
  main()
