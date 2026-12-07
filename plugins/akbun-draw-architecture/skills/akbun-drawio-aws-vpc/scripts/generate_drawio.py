#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""topology YAML/JSON -> AWS VPC subnet foundation .drawio.

usage:
  uv run scripts/generate_drawio.py topology.yaml [-o out.drawio]
  uv run scripts/generate_drawio.py --selftest
"""
import argparse
import ipaddress
import json
import re
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import quoteattr

ICON = 48
SUBNET_H = 125
SUBNET_BASE_W = {1: 410, 2: 410, 3: 320}
SUBNET_MIN_W = 260
STACK_GAP = 20
ROW_GAP = 30
AZ_PAD = 30
AZ_OVERHANG = 40
AZ_GAP = 40
IGW_GAP = 110
VPC_PAD_X = 40
VPC_TOP = 70
VPC_BOTTOM = 30
PAGE_X = 60
PAGE_Y = 135
VPC_GAP_X = 80
VPC_GAP_Y = 40

GROUP = "sketch=0;outlineConnect=0;fontSize=10;fontStyle=1;container=1;collapsible=0;recursiveResize=0;shape=mxgraph.aws4.group;verticalAlign=top;align=left;spacingLeft=36;spacingTop=8;whiteSpace=wrap;html=1;pointerEvents=0;"
STYLE = {
  "title": "text;html=1;align=left;verticalAlign=middle;resizable=0;points=[];autosize=0;fontSize=18;fontStyle=1;fontColor=#232F3E;",
  "vpc": GROUP.replace("spacingLeft=36", f"spacingLeft={VPC_PAD_X + 8}") + "grIcon=mxgraph.aws4.group_vpc2;fontColor=#248814;strokeColor=#248814;fillColor=none;",
  "az": "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#879196;strokeWidth=1;dashed=1;dashPattern=6 4;fontColor=#545B64;fontSize=12;fontStyle=1;verticalAlign=top;align=left;spacingLeft=12;spacingTop=8;container=1;collapsible=0;recursiveResize=0;pointerEvents=0;",
  "public": GROUP + "grIcon=mxgraph.aws4.group_security_group;grStroke=0;fontColor=#248814;strokeColor=#7AA116;fillColor=#F2F6E8;",
  "private": GROUP + "grIcon=mxgraph.aws4.group_security_group;grStroke=0;fontColor=#147EBA;strokeColor=#00A4A6;fillColor=#E6F6F7;",
  "icon": "sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor=#8C4FFF;strokeColor=none;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=12;fontStyle=0;aspect=fixed;pointerEvents=1;shape=mxgraph.aws4.",
}
NAT_PLACEMENTS = ("per_public_subnet", "per_az", "single")


class TopologyError(Exception):
  pass


def slug(text):
  return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def need(mapping, key, where):
  if not isinstance(mapping, dict) or mapping.get(key) in (None, "", []):
    raise TopologyError(f"{where}: '{key}' 값이 없습니다")
  return mapping[key]


def network(cidr, where, warnings):
  try:
    net = ipaddress.ip_network(str(cidr), strict=False)
  except ValueError:
    raise TopologyError(f"{where}: CIDR 형식이 아닙니다: {cidr!r}")
  if str(net) != str(cidr):
    warnings.append(f"{where}: CIDR {cidr}에 host bit가 있습니다. 네트워크 주소는 {net}")
  return net


def is_public(tier):
  return "public" in str(tier["name"]).lower()


def label_width(text):
  # ponytail: fontSize=10 bold 글자당 5.5px 어림값. 한글처럼 넓은 글자는 wrap에 맡긴다.
  return 36 + 5.5 * len(text) + 14


def check_topology(topology):
  """필수 값이 빠지면 TopologyError, 그려도 되지만 확인이 필요한 것은 warnings로 돌려준다."""
  warnings = []
  vpcs = need(topology, "vpcs", "topology")
  seen_vpc = set()
  vpc_nets = []
  for vpc in vpcs:
    vid = slug(need(vpc, "id", "vpc"))
    where = f"vpc {vid}"
    if vid in seen_vpc:
      raise TopologyError(f"{where}: id가 중복됩니다")
    seen_vpc.add(vid)
    need(vpc, "name", where)
    vnet = network(need(vpc, "cidr", where), where, warnings)
    for other_id, other_net in vpc_nets:
      if vnet.overlaps(other_net):
        warnings.append(f"{where}: CIDR이 vpc {other_id}와 겹칩니다")
    vpc_nets.append((vid, vnet))

    az_ids = [slug(need(az, "id", f"{where} az")) for az in need(vpc, "azs", where)]
    if len(set(az_ids)) != len(az_ids):
      raise TopologyError(f"{where}: az id가 중복됩니다")
    for key in ("internet_gateway", "nat_gateway"):
      if not isinstance(need(vpc, key, where).get("enabled"), bool):
        raise TopologyError(f"{where}: '{key}.enabled'는 true/false여야 합니다")
    placement = vpc["nat_gateway"].get("placement", "per_public_subnet")
    if placement not in NAT_PLACEMENTS:
      raise TopologyError(f"{where}: nat_gateway.placement는 {NAT_PLACEMENTS} 중 하나여야 합니다")

    subnet_nets = []
    has_public = False
    for tier in need(vpc, "subnet_tiers", where):
      tname = need(tier, "name", f"{where} tier")
      has_public = has_public or is_public(tier)
      used_azs = set()
      for subnet in need(tier, "subnets", f"{where} tier {tname}"):
        swhere = f"{where} tier {tname} subnet {subnet.get('name', '?')}"
        az = slug(need(subnet, "az", swhere))
        if az not in az_ids:
          raise TopologyError(f"{swhere}: az '{az}'가 이 VPC의 azs에 없습니다")
        used_azs.add(az)
        snet = network(need(subnet, "cidr", swhere), swhere, warnings)
        if snet.version != vnet.version or not snet.subnet_of(vnet):
          warnings.append(f"{swhere}: CIDR {snet}이 VPC CIDR {vnet} 밖입니다")
        for other_where, other_net in subnet_nets:
          if snet.overlaps(other_net):
            warnings.append(f"{swhere}: CIDR이 {other_where}와 겹칩니다")
        subnet_nets.append((swhere, snet))
      missing = [az for az in az_ids if az not in used_azs]
      if missing:
        warnings.append(f"{where} tier {tname}: az {', '.join(missing)}에 subnet이 없습니다")
    if has_public and not vpc["internet_gateway"]["enabled"]:
      warnings.append(f"{where}: public subnet이 있는데 IGW가 없습니다")
    if vpc["nat_gateway"]["enabled"] and not has_public:
      warnings.append(f"{where}: NAT GW를 켰지만 public subnet이 없어 그리지 않습니다")
  return warnings


def cell(cid, value, style, parent, x, y, w, h):
  return (
    f'        <mxCell id="{cid}" value={quoteattr(str(value))} style="{style}" vertex="1" parent="{parent}">\n'
    f'          <mxGeometry x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" as="geometry"/>\n'
    f"        </mxCell>"
  )


def layout_vpc(vpc):
  """VPC 하나를 (width, height, cells(x, y))로 만든다. 좌표는 VPC 원점 기준."""
  vid = slug(vpc["id"])
  azs = vpc["azs"]
  az_ids = [slug(az["id"]) for az in azs]
  tiers = vpc["subnet_tiers"]
  igw = vpc["internet_gateway"]["enabled"]
  nat = vpc["nat_gateway"]["enabled"]
  placement = vpc["nat_gateway"].get("placement", "per_public_subnet")

  labels = []
  for tier in tiers:
    for subnet in tier["subnets"]:
      name = subnet.get("name") or f"{tier.get('label', tier['name'])} {str(subnet['az']).upper()}"
      labels.append(f"{name} {subnet['cidr']}")
  subnet_w = max([SUBNET_BASE_W.get(len(azs), SUBNET_MIN_W)] + [label_width(text) for text in labels])
  subnet_w = 10 * round(subnet_w / 10 + 0.49)
  az_w = subnet_w + 2 * AZ_PAD

  # tier가 한 AZ에 subnet을 여러 개 가지면 그 tier 행 전체가 그만큼 높아진다.
  row_tops = []
  y = VPC_TOP
  for tier in tiers:
    per_az = max(sum(1 for s in tier["subnets"] if slug(s["az"]) == az) for az in az_ids)
    row_tops.append(y)
    y += per_az * SUBNET_H + (per_az - 1) * STACK_GAP + ROW_GAP
  height = y - ROW_GAP + VPC_BOTTOM

  # IGW는 VPC 리소스라 AZ 안에 두지 않는다. IGW가 서는 통로만 넓히고(AZ가 1개면 오른쪽 끝) 나머지는 좁게 둔다.
  n = len(azs)
  igw_after = max(n // 2, 1) - 1
  az_x = [VPC_PAD_X]
  for index in range(n - 1):
    az_x.append(az_x[-1] + az_w + (IGW_GAP if igw and index == igw_after else AZ_GAP))
  width = az_x[-1] + az_w + (IGW_GAP if igw and n == 1 else VPC_PAD_X)

  def build(x0, y0):
    out = [cell(f"grp-vpc-{vid}", f"{vpc['name']} {vpc['cidr']}", STYLE["vpc"], "1", x0, y0, width, height)]
    if igw:
      igw_x = az_x[igw_after] + az_w + (IGW_GAP - ICON) / 2
      out.append(cell(f"svc-igw-{vid}", "Internet Gateway", STYLE["icon"] + "internet_gateway;", f"grp-vpc-{vid}", igw_x, -ICON / 2, ICON, ICON))
    for index, az in enumerate(azs):
      out.append(cell(
        f"grp-az-{vid}-{az_ids[index]}", az.get("name", f"Availability Zone {str(az['id']).upper()}"), STYLE["az"],
        f"grp-vpc-{vid}", az_x[index], -AZ_OVERHANG, az_w, height + 2 * AZ_OVERHANG,
      ))
    nat_done = set()
    label_iter = iter(labels)
    for tier, top in zip(tiers, row_tops):
      kind = "public" if is_public(tier) else "private"
      stacked = {}
      for index, subnet in enumerate(tier["subnets"]):
        az = slug(subnet["az"])
        order = stacked.get(az, 0)
        stacked[az] = order + 1
        sid = f"{vid}-{slug(tier['name'])}-{index + 1}"
        out.append(cell(
          f"grp-subnet-{sid}", next(label_iter), STYLE[kind], f"grp-az-{vid}-{az}",
          AZ_PAD, AZ_OVERHANG + top + order * (SUBNET_H + STACK_GAP), subnet_w, SUBNET_H,
        ))
        nat_key = {"per_public_subnet": sid, "per_az": az, "single": "vpc"}[placement]
        if nat and kind == "public" and nat_key not in nat_done:
          nat_done.add(nat_key)
          out.append(cell(f"svc-nat-{sid}", "NAT Gateway", STYLE["icon"] + "nat_gateway;", f"grp-subnet-{sid}", (subnet_w - ICON) / 2, 42, ICON, ICON))
    return out

  return width, height, build


def generate(topology):
  """(xml, warnings)를 돌려준다. 여러 VPC는 diagram.vpc_columns 열 격자로 놓는다(기본 1열)."""
  warnings = check_topology(topology)
  diagram = topology.get("diagram") or {}
  columns = max(int(diagram.get("vpc_columns", 1)), 1)
  boxes = [layout_vpc(vpc) for vpc in topology["vpcs"]]
  rows = [boxes[i:i + columns] for i in range(0, len(boxes), columns)]
  col_w = [max(row[c][0] for row in rows if c < len(row)) for c in range(min(columns, len(boxes)))]

  cells = []
  title = diagram.get("title")
  if title:
    cells.append(cell("txt-title", title, STYLE["title"], "1", PAGE_X, 45, 900, 32))
  y = PAGE_Y if title else AZ_OVERHANG + 20
  for row in rows:
    x = PAGE_X
    for c, (width, height, build) in enumerate(row):
      cells.extend(build(x, y))
      x += col_w[c] + VPC_GAP_X
    y += max(box[1] for box in row) + 2 * AZ_OVERHANG + VPC_GAP_Y
  page_w = PAGE_X * 2 + sum(col_w) + VPC_GAP_X * (len(col_w) - 1)
  body = "\n".join(cells)
  xml = (
    '<mxfile host="Electron" type="device">\n'
    f'  <diagram id="aws-vpc-subnet-foundation" name={quoteattr(str(title or "AWS VPC"))}>\n'
    f'    <mxGraphModel dx="0" dy="0" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{page_w:g}" pageHeight="{y:g}" math="0" shadow="0">\n'
    "      <root>\n"
    '        <mxCell id="0"/>\n'
    '        <mxCell id="1" parent="0"/>\n'
    f"{body}\n"
    "      </root>\n"
    "    </mxGraphModel>\n"
    "  </diagram>\n"
    "</mxfile>\n"
  )
  return xml, warnings


def load(path):
  text = Path(path).read_text(encoding="utf-8")
  if str(path).endswith(".json"):
    return json.loads(text)
  import yaml
  return yaml.safe_load(text)


def selftest():
  sys.path.insert(0, str(Path(__file__).parent))
  import validate_drawio_xml as validator

  def vpc(vid, cidr, az_ids, tiers, igw=True, nat=True, placement="per_public_subnet"):
    base = cidr.rsplit(".", 2)[0]
    counter = iter(range(1, 250))
    return {
      "id": vid, "name": vid.upper(), "cidr": cidr,
      "azs": [{"id": az} for az in az_ids],
      "internet_gateway": {"enabled": igw},
      "nat_gateway": {"enabled": nat, "placement": placement},
      "subnet_tiers": [
        {"name": name, "subnets": [{"az": az, "cidr": f"{base}.{next(counter)}.0/24"} for az in tier_azs]}
        for name, tier_azs in tiers
      ],
    }

  def run(topology):
    xml, warnings = generate(topology)
    with tempfile.NamedTemporaryFile("w", suffix=".drawio", delete=False) as handle:
      handle.write(xml)
    validator.validate_file(handle.name)
    return xml, warnings

  # 최소: VPC 1, AZ 1, tier 1. IGW는 AZ 오른쪽 통로에 선다.
  xml, warnings = run({"vpcs": [vpc("one", "10.0.0.0/16", "a", [("public", "a")])]})
  assert xml.count("svc-nat-") == 1 and not warnings, warnings

  # VPC 3개(2열 격자), AZ 1~4개, 한 AZ에 subnet 여러 개, 일부 AZ에만 있는 tier, NAT 배치 세 가지.
  xml, warnings = run({"diagram": {"title": "t", "vpc_columns": 2}, "vpcs": [
    vpc("svc", "10.0.0.0/16", "abc", [("public", "aabbcc"), ("app", "abc"), ("db", "ab")], placement="per_az"),
    vpc("net", "10.1.0.0/16", "abcd", [("public", "abcd"), ("private", "abcd")], placement="single"),
    vpc("iso", "10.2.0.0/16", "a", [("private", "aaa")], igw=False, nat=False),
  ]})
  assert xml.count('id="grp-vpc-') == 3 and xml.count('id="svc-igw-') == 2
  assert xml.count('id="svc-nat-svc-') == 3 and xml.count('id="svc-nat-net-') == 1
  assert any("tier db" in w and "az c" in w for w in warnings), warnings

  # 확인 필요: public인데 IGW 없음, VPC 밖 subnet CIDR, 겹치는 VPC CIDR.
  bad = vpc("b", "10.0.0.0/16", "a", [("public", "a")], igw=False)
  bad["subnet_tiers"][0]["subnets"][0]["cidr"] = "192.168.0.0/24"
  _, warnings = run({"vpcs": [vpc("a", "10.0.0.0/16", "a", [("private", "a")], igw=False, nat=False), bad]})
  assert len(warnings) == 3, warnings

  # 필수 값이 빠지면 그리지 않는다.
  broken = vpc("x", "10.0.0.0/16", "a", [("public", "a")])
  del broken["nat_gateway"]
  try:
    generate({"vpcs": [broken]})
    raise AssertionError("missing nat_gateway must fail")
  except TopologyError:
    pass

  # validator가 겹친 subnet을 실제로 잡는지: 한 AZ에 쌓인 두 번째 subnet을 첫 번째 위로 옮긴다.
  xml, _ = generate({"vpcs": [vpc("o", "10.0.0.0/16", "a", [("private", "aa")], igw=False, nat=False)]})
  overlapped = xml.replace(f'y="{AZ_OVERHANG + VPC_TOP + SUBNET_H + STACK_GAP}"', f'y="{AZ_OVERHANG + VPC_TOP + 10}"')
  assert overlapped != xml
  with tempfile.NamedTemporaryFile("w", suffix=".drawio", delete=False) as handle:
    handle.write(overlapped)
  try:
    validator.validate_file(handle.name)
    raise AssertionError("overlapping subnets must fail validation")
  except SystemExit:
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
  topology = load(args.topology)
  try:
    xml, warnings = generate(topology)
  except TopologyError as exc:
    print(f"FAIL: {exc}", file=sys.stderr)
    raise SystemExit(1)
  output = Path(args.output or f"{(topology.get('diagram') or {}).get('output_name', 'aws-vpc')}.drawio")
  output.write_text(xml, encoding="utf-8")
  for warning in warnings:
    print(f"확인 필요: {warning}")
  print(output)


if __name__ == "__main__":
  main()
