#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""VPC topology YAML/JSON + load_balancers/auto_scaling_groups -> .drawio.

VPC, AZ, subnet 좌표는 ../akbun-drawio-vpc/scripts/generate_drawio.py가 계산하고,
이 스크립트는 그 위에 ELB, Auto Scaling group, EC2, 연결선을 얹는다.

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
from xml.sax.saxutils import quoteattr

def load_script(skill):
  """같은 plugin의 다른 skill 스크립트를 이름이 겹치지 않게 불러온다."""
  scripts = Path(__file__).resolve().parents[2] / skill / "scripts"
  sys.path.append(str(scripts))
  spec = importlib.util.spec_from_file_location(skill.replace("-", "_"), scripts / "generate_drawio.py")
  module = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(module)
  return module


vpcgen = load_script("akbun-drawio-vpc")
ICON, TopologyError, cell, need, slug = vpcgen.ICON, vpcgen.TopologyError, vpcgen.cell, vpcgen.need, vpcgen.slug

HALF = ICON / 2
LABEL_H = 20
SLOT_H = 84
SLOT_TOP = 8
HEADER = 34
NAT_HEADER = 116
BAND_H = 128
BAND_GAP = 14
BAND_INSET = 12
BAND_BOTTOM = 14
EC2_Y = 52
IGW_RUN_Y = 56

ICON_STYLE = vpcgen.STYLE["icon"]
ELB_SHAPE = {"alb": "application_load_balancer", "nlb": "network_load_balancer"}
ASG_STYLE = "sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=12;fontStyle=0;shape=mxgraph.aws4.groupCenter;grIcon=mxgraph.aws4.group_auto_scaling_group;grStroke=1;strokeColor=#ED7100;fillColor=none;verticalAlign=top;align=center;fontColor=#ED7100;dashed=1;spacingTop=25;container=1;collapsible=0;recursiveResize=0;pointerEvents=0;"
EC2_STYLE = ICON_STYLE.replace("fillColor=#8C4FFF", "fillColor=#ED7100") + "instance2;"
EDGE_STYLE = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeColor=#232F3E;strokeWidth=1.5;"


def lane_of(value, n, default):
  if value is None:
    return default
  if value == "left":
    return 0
  if value == "right":
    return n
  if isinstance(value, int) and not isinstance(value, bool) and 1 <= value < n:
    return value
  raise TopologyError(f"lane은 left, right 또는 1~{n - 1}(AZ 사이 통로 번호)이어야 합니다: {value!r}")


def plan_vpc(vpc):
  """좌표 없이 정할 수 있는 것(통로, tier 행 안의 세로 순서, 행 높이)을 정한다."""
  where = f"vpc {slug(vpc['id'])}"
  warnings = []
  n = len(vpc["azs"])
  igw = vpc["internet_gateway"]["enabled"]
  default_lane = max(n // 2, 1)
  tier_names = [str(tier["name"]) for tier in vpc["subnet_tiers"]]
  elbs = vpc.get("load_balancers") or []
  asgs = vpc.get("auto_scaling_groups") or []

  ids = [slug(need(item, "id", f"{where} load_balancers/auto_scaling_groups")) for item in elbs + asgs]
  if len(set(ids)) != len(ids):
    raise TopologyError(f"{where}: load_balancers와 auto_scaling_groups의 id가 중복됩니다")
  asg_ids = {slug(asg["id"]) for asg in asgs}
  elb_by_id = {slug(elb["id"]): elb for elb in elbs}

  for asg in asgs:
    if need(asg, "subnet_tier", f"{where} asg {asg['id']}") not in tier_names:
      raise TopologyError(f"{where} asg {asg['id']}: subnet_tier '{asg['subnet_tier']}'가 이 VPC에 없습니다")
    asg["_targets"] = [slug(target) for target in asg.get("targets") or []]
    for target in asg["_targets"]:
      if target not in elb_by_id:
        raise TopologyError(f"{where} asg {asg['id']}: target '{target}'가 이 VPC의 load_balancers에 없습니다")
  for elb in elbs:
    ewhere = f"{where} elb {elb['id']}"
    if need(elb, "type", ewhere) not in ELB_SHAPE:
      raise TopologyError(f"{ewhere}: type은 alb 또는 nlb여야 합니다")
    if need(elb, "scheme", ewhere) not in ("internet-facing", "internal"):
      raise TopologyError(f"{ewhere}: scheme은 internet-facing 또는 internal이어야 합니다")
    if need(elb, "subnet_tier", ewhere) not in tier_names:
      raise TopologyError(f"{ewhere}: subnet_tier '{elb['subnet_tier']}'가 이 VPC에 없습니다")
    try:
      elb["_lane"] = lane_of(elb.get("lane"), n, default_lane)
    except TopologyError as exc:
      raise TopologyError(f"{ewhere}: {exc}")
    targets = [slug(target) for target in elb.get("targets") or []]
    for target in targets:
      if target not in ids or target == slug(elb["id"]):
        raise TopologyError(f"{ewhere}: target '{target}'가 이 VPC의 load_balancers/auto_scaling_groups에 없습니다")
      if elb["type"] == "alb" and target in elb_by_id:
        warnings.append(f"{ewhere}: ALB는 다른 load balancer를 target으로 둘 수 없습니다. NLB -> ALB 순서인지 확인하세요")
    if not targets:
      warnings.append(f"{ewhere}: targets가 없습니다")
    if elb["scheme"] == "internet-facing" and not igw:
      warnings.append(f"{ewhere}: internet-facing인데 이 VPC에 IGW가 없습니다")
    if elb["scheme"] == "internet-facing" and "public" not in elb["subnet_tier"].lower():
      warnings.append(f"{ewhere}: internet-facing인데 public tier가 아닙니다")
    elb["_targets"] = targets

  rows = {}
  for tier in vpc["subnet_tiers"]:
    name = str(tier["name"])
    tier_asgs = [asg for asg in asgs + (vpc.get("_bands") or []) if asg["subnet_tier"] == name]
    tier_asg_ids = [slug(asg["id"]) for asg in tier_asgs]
    band_h = {slug(asg["id"]): asg.get("_band_height", BAND_H) for asg in tier_asgs}
    tier_elbs = [elb for elb in elbs if elb["subnet_tier"] == name]
    if not tier_asgs and not tier_elbs:
      continue

    def above(elb):
      """같은 tier의 ASG를 가리키면 그 ASG band 바로 위에 선다."""
      return next((target for target in elb["_targets"] if target in tier_asg_ids), None)

    gap_elbs = [elb for elb in tier_elbs if 0 < elb["_lane"] < n]
    side_elbs = [elb for elb in tier_elbs if not 0 < elb["_lane"] < n]
    has_nat = vpc["nat_gateway"]["enabled"] and vpcgen.is_public(tier)
    offsets = {}
    y = SLOT_TOP
    for elb in gap_elbs:
      if above(elb) is None:
        offsets[slug(elb["id"])] = y
        y += SLOT_H
    for asg_id in tier_asg_ids:
      for elb in gap_elbs:
        if above(elb) == asg_id:
          offsets[slug(elb["id"])] = y
          y += SLOT_H
      y = max(y, NAT_HEADER if has_nat else HEADER)
      offsets[asg_id] = y
      y += band_h[asg_id] + BAND_GAP
    free_side = {}
    for elb in side_elbs:
      if above(elb) is None:
        free_side.setdefault(elb["_lane"], []).append(elb)
    stack = max([len(group) for group in free_side.values()] + [0])
    height = max(vpcgen.SUBNET_H, y - BAND_GAP + BAND_BOTTOM if tier_asgs else y + SLOT_TOP, 2 * SLOT_TOP + stack * SLOT_H)

    # band가 없는 행의 ELB는 행 세로 가운데에 모은다.
    if not tier_asgs and gap_elbs:
      shift = (height - len(gap_elbs) * SLOT_H) / 2 - SLOT_TOP
      for elb in gap_elbs:
        offsets[slug(elb["id"])] += shift
    for elb in side_elbs:
      target = above(elb)
      if target is not None:
        offsets[slug(elb["id"])] = offsets[target] + BAND_H / 2 - HALF
    for group in free_side.values():
      start = (height - len(group) * SLOT_H) / 2 if not tier_asgs else SLOT_TOP
      for index, elb in enumerate(group):
        offsets[slug(elb["id"])] = start + index * SLOT_H
    rows[name] = offsets
    tier["_height"] = height

  vpc["_lanes"] = sorted({elb["_lane"] for elb in elbs})
  return rows, warnings


def edge(cid, parent, source, target, points, exit_xy, entry_xy):
  style = EDGE_STYLE + f"exitX={exit_xy[0]:g};exitY={exit_xy[1]:g};exitDx=0;exitDy=0;entryX={entry_xy[0]:g};entryY={entry_xy[1]:g};entryDx=0;entryDy=0;"
  inner = "".join(f'<mxPoint x="{x:g}" y="{y:g}"/>' for x, y in points[1:-1])
  array = f'<Array as="points">{inner}</Array>' if inner else ""
  return (
    f'        <mxCell id="{cid}" style="{style}" edge="1" parent="{parent}" source="{source}" target="{target}">\n'
    f'          <mxGeometry relative="1" as="geometry">{array}</mxGeometry>\n'
    f"        </mxCell>"
  )


def crosses(a, b, rect):
  """축에 평행한 선분 a-b가 사각형 (x, y, w, h) 안쪽을 지나는가."""
  x, y, w, h = rect
  left, right = sorted((a[0], b[0]))
  top, bottom = sorted((a[1], b[1]))
  return left < x + w - 1 and right > x + 1 and top < y + h - 1 and bottom > y + 1


def overlay(vpc, geo, rows, warnings):
  """geo(VPC 원점 기준 좌표) 위에 ELB, ASG band, EC2, 연결선 cell을 만든다."""
  vid = geo["vid"]
  parent = f"grp-vpc-{vid}"
  where = f"vpc {vid}"
  tiers = vpc["subnet_tiers"]
  row_top = {str(tier["name"]): top for tier, top in zip(tiers, geo["row_tops"])}
  subnet_x = [x + vpcgen.AZ_PAD for x in geo["az_x"]]
  subnet_w = geo["subnet_w"]
  elbs = vpc.get("load_balancers") or []
  asgs = vpc.get("auto_scaling_groups") or []

  bands = {}
  band_cells = []
  for asg in asgs:
    aid = slug(asg["id"])
    tier = next(tier for tier in tiers if str(tier["name"]) == asg["subnet_tier"])
    az_index = sorted({geo["az_ids"].index(slug(subnet["az"])) for subnet in tier["subnets"]})
    x = subnet_x[az_index[0]] + BAND_INSET
    w = subnet_x[az_index[-1]] + subnet_w - BAND_INSET - x
    y = row_top[asg["subnet_tier"]] + rows[asg["subnet_tier"]][aid]
    bands[aid] = (x, y, w, BAND_H)
    band_cells.append(cell(f"grp-asg-{vid}-{aid}", asg.get("name", asg["id"]), ASG_STYLE, parent, x, y, w, BAND_H))
    for index in az_index:
      ec2_x = subnet_x[index] + subnet_w / 2 - HALF - x
      band_cells.append(cell(f"svc-ec2-{vid}-{aid}-{geo['az_ids'][index]}", asg.get("instance_label", "EC2"), EC2_STYLE, f"grp-asg-{vid}-{aid}", ec2_x, EC2_Y, ICON, ICON))

  centers = {}
  elb_cells = []
  for elb in elbs:
    eid = slug(elb["id"])
    cx = geo["lane_x"][elb["_lane"]]
    cy = row_top[elb["subnet_tier"]] + rows[elb["subnet_tier"]][eid] + HALF
    centers[eid] = (cx, cy)
    style = ICON_STYLE + ELB_SHAPE[elb["type"]] + ";labelBackgroundColor=#FFFFFF;"
    elb_cells.append(cell(f"svc-elb-{vid}-{eid}", elb.get("name", elb["id"]), style, parent, cx - HALF, cy - HALF, ICON, ICON))

  def icon_route(start, end):
    """icon 중심 start에서 icon 중심 end까지. 같은 통로면 세로 직선, 아니면 한 번 꺾는다."""
    (sx, sy), (tx, ty) = start, end
    if sx == tx:
      down = 1 if ty > sy else -1
      return [(sx, sy + down * HALF), (tx, ty - down * HALF)], (0.5, (down + 1) / 2), (0.5, (1 - down) / 2)
    side = 1 if tx > sx else -1
    if sy == ty:
      return [(sx + side * HALF, sy), (tx - side * HALF, ty)], ((side + 1) / 2, 0.5), ((1 - side) / 2, 0.5)
    down = 1 if ty > sy else -1
    return [(sx, sy + down * HALF), (sx, ty), (tx - side * HALF, ty)], (0.5, (down + 1) / 2), ((1 - side) / 2, 0.5)

  def band_route(start, band):
    """icon 중심 start에서 ASG band까지. band 위·아래 통로면 세로 직선, 옆 여백이면 옆면으로 들어간다."""
    (sx, sy), (bx, by, bw, bh) = start, band
    if bx <= sx <= bx + bw:
      down = 1 if by > sy else -1
      return [(sx, sy + down * HALF), (sx, by if down == 1 else by + bh)], (0.5, (down + 1) / 2), ((sx - bx) / bw, (1 - down) / 2)
    side = 1 if bx > sx else -1
    edge_x = bx if side == 1 else bx + bw
    mid = by + bh / 2
    if abs(sy - mid) < 1:
      return [(sx + side * HALF, sy), (edge_x, mid)], ((side + 1) / 2, 0.5), ((1 - side) / 2, 0.5)
    down = 1 if mid > sy else -1
    return [(sx, sy + down * HALF), (sx, mid), (edge_x, mid)], (0.5, (down + 1) / 2), ((1 - side) / 2, 0.5)

  def from_band(band, end):
    """ASG band에서 icon 중심 end까지. band_route를 뒤집어 쓴다."""
    points, exit_xy, entry_xy = band_route(end, band)
    return points[::-1], entry_xy, exit_xy

  edges = []
  igw_center = (geo["lane_x"][geo["igw_lane"]], 0) if geo["igw_lane"] is not None else None
  for elb in elbs:
    eid = slug(elb["id"])
    if elb["scheme"] == "internet-facing" and igw_center:
      (sx, _), (tx, ty) = igw_center, centers[eid]
      if sx == tx:
        points = [(sx, HALF), (tx, ty - HALF)]
      else:
        points = [(sx, HALF), (sx, IGW_RUN_Y), (tx, IGW_RUN_Y), (tx, ty - HALF)]
      edges.append((f"igw-{eid}", f"svc-igw-{vid}", f"svc-elb-{vid}-{eid}", points, (0.5, 1), (0.5, 0), {"igw", eid}))
    for target in elb["_targets"]:
      if target in bands:
        points, exit_xy, entry_xy = band_route(centers[eid], bands[target])
        edges.append((f"{eid}-{target}", f"svc-elb-{vid}-{eid}", f"grp-asg-{vid}-{target}", points, exit_xy, entry_xy, {eid, target}))
      else:
        points, exit_xy, entry_xy = icon_route(centers[eid], centers[target])
        edges.append((f"{eid}-{target}", f"svc-elb-{vid}-{eid}", f"svc-elb-{vid}-{target}", points, exit_xy, entry_xy, {eid, target}))

  for asg in asgs:
    aid = slug(asg["id"])
    for target in asg["_targets"]:
      points, exit_xy, entry_xy = from_band(bands[aid], centers[target])
      edges.append((f"{aid}-{target}", f"grp-asg-{vid}-{aid}", f"svc-elb-{vid}-{target}", points, exit_xy, entry_xy, {aid, target}))

  # 선이 다른 요소를 지나는 곳을 센다. AI는 이 목록을 보고 lane과 순서를 바꿔 다시 생성한다.
  obstacles = {eid: (cx - HALF, cy - HALF, ICON, ICON + LABEL_H) for eid, (cx, cy) in centers.items()}
  obstacles.update(bands)
  segments = []
  for name, _, _, points, _, _, ends in edges:
    for a, b in zip(points, points[1:]):
      for other, rect in obstacles.items():
        if other not in ends and crosses(a, b, rect):
          warnings.append(f"{where}: 선 {name}이 {other}를 지납니다. lane이나 순서를 바꾸세요")
      for other_name, c, d, other_ends in segments:
        vertical, other_vertical = a[0] == b[0], c[0] == d[0]
        if vertical != other_vertical and not ends & other_ends:
          h1, h2, v1, v2 = (c, d, a, b) if vertical else (a, b, c, d)
          if min(h1[0], h2[0]) < v1[0] < max(h1[0], h2[0]) and min(v1[1], v2[1]) < h1[1] < max(v1[1], v2[1]):
            warnings.append(f"{where}: 선 {name}과 {other_name}이 교차합니다. lane이나 순서를 바꾸세요")
      segments.append((name, a, b, ends))
  ids = list(centers)
  for index, first in enumerate(ids):
    for second in ids[index + 1:]:
      if abs(centers[first][0] - centers[second][0]) < ICON and abs(centers[first][1] - centers[second][1]) < ICON + LABEL_H:
        warnings.append(f"{where}: {first}와 {second} icon이 겹칩니다. lane을 나누세요")

  edge_cells = [edge(f"edge-{vid}-{name}", parent, source, target, points, exit_xy, entry_xy) for name, source, target, points, exit_xy, entry_xy, _ in edges]
  return edge_cells + band_cells + elb_cells


def generate(topology, extra=None):
  """(xml, warnings)를 돌려준다. extra(vpc, geo, rows, warnings) -> cell 목록은 다른 스크립트가 같은 행 계획 위에 얹는 확장점이다."""
  topology = copy.deepcopy(topology)
  warnings = vpcgen.check_topology(topology)
  plans = {}
  for vpc in topology["vpcs"]:
    rows, plan_warnings = plan_vpc(vpc)
    plans[slug(vpc["id"])] = rows
    warnings += plan_warnings
  overlay_warnings = []
  def cells(vpc, geo):
    rows = plans[geo["vid"]]
    return overlay(vpc, geo, rows, overlay_warnings) + (extra(vpc, geo, rows, overlay_warnings) if extra else [])

  xml, _ = vpcgen.generate(topology, extra=cells)
  return xml, warnings + overlay_warnings


def selftest():
  import validate_drawio_xml as validator

  def vpc(az_ids, tiers, elbs, asgs, igw=True, nat=False):
    counter = iter(range(1, 250))
    return {
      "id": "v", "name": "V", "cidr": "10.0.0.0/16", "azs": [{"id": az} for az in az_ids],
      "internet_gateway": {"enabled": igw}, "nat_gateway": {"enabled": nat},
      "subnet_tiers": [{"name": name, "subnets": [{"az": az, "cidr": f"10.0.{next(counter)}.0/24"} for az in az_ids]} for name in tiers],
      "load_balancers": elbs, "auto_scaling_groups": asgs,
    }

  def elb(eid, tier, targets, kind="alb", scheme="internet-facing", lane=None):
    return {"id": eid, "type": kind, "scheme": scheme, "subnet_tier": tier, "targets": targets, **({"lane": lane} if lane else {})}

  def run(item):
    xml, warnings = generate({"vpcs": [item]})
    with tempfile.NamedTemporaryFile("w", suffix=".drawio", delete=False) as handle:
      handle.write(xml)
    validator.validate_file(handle.name, workload=True)
    return xml, warnings

  # AZ 2개, ALB -> ASG: 선 2개(IGW -> ALB, ALB -> ASG), EC2는 AZ마다 1개, 겹침 없음.
  xml, warnings = run(vpc("ab", ["public", "app"], [elb("alb", "public", ["web"])], [{"id": "web", "subnet_tier": "app"}], nat=True))
  assert xml.count('edge="1"') == 2 and xml.count('id="svc-ec2-') == 2 and not warnings, warnings

  # 3-tier 한 축: ALB -> web ASG -> internal ALB -> api ASG. 선 4개, 겹침 없음.
  xml, warnings = run(vpc("ab", ["public", "web", "api"], [elb("alb", "public", ["web"]), elb("int", "api", ["api"], scheme="internal")],
                          [{"id": "web", "subnet_tier": "web", "targets": ["int"]}, {"id": "api", "subnet_tier": "api"}]))
  assert xml.count('edge="1"') == 4 and not warnings, warnings

  # AZ 3개, NLB -> ALB -> ASG와 internal ALB -> 두 번째 ASG(왼쪽 여백): 겹침 없음.
  xml, warnings = run(vpc("abc", ["public", "app", "api"], [
    elb("nlb", "public", ["alb"], kind="nlb"), elb("alb", "public", ["web"], scheme="internal"),
    elb("int", "api", ["api"], scheme="internal", lane="left"),
  ], [{"id": "web", "subnet_tier": "app"}, {"id": "api", "subnet_tier": "api"}]))
  assert xml.count('edge="1"') == 4 and xml.count('id="svc-ec2-') == 6 and not warnings, warnings

  # 같은 통로에 사슬 2개를 세우면 겹침을 알린다.
  _, warnings = run(vpc("ab", ["public", "app"], [elb("a", "public", ["one"]), elb("b", "public", ["two"])], [{"id": "one", "subnet_tier": "app"}, {"id": "two", "subnet_tier": "app"}]))
  assert any("지납니다" in warning for warning in warnings), warnings

  # ALB -> NLB, IGW 없는 internet-facing은 확인 필요. 없는 target과 잘못된 lane은 실패.
  _, warnings = run(vpc("ab", ["public"], [elb("alb", "public", ["nlb"]), elb("nlb", "public", ["g"], kind="nlb", scheme="internal")], [{"id": "g", "subnet_tier": "public"}], igw=False))
  assert sum("ALB는" in w or "IGW가 없습니다" in w for w in warnings) >= 2, warnings
  for broken in (elb("x", "public", ["nope"]), elb("x", "public", [], lane=5)):
    try:
      generate({"vpcs": [vpc("ab", ["public"], [broken], [])]})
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
  output = Path(args.output or f"{(topology.get('diagram') or {}).get('output_name', 'aws-elb-asg')}.drawio")
  output.write_text(xml, encoding="utf-8")
  for warning in warnings:
    print(f"확인 필요: {warning}")
  print(output)


if __name__ == "__main__":
  main()
