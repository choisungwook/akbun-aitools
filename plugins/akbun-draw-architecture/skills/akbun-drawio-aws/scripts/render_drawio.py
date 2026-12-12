#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""layout spec YAML -> AWS reference-architecture style .drawio.

The spec says WHAT sits WHERE (nesting, row/column/grid order, docking,
overlays, edges, steps). This script only sizes, spaces, styles, routes
edges, places step badges and the legend, then reports collisions.

usage:
  uv run scripts/render_drawio.py spec.yaml [-o out.drawio]
  uv run scripts/render_drawio.py --selftest
"""
import argparse
import math
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

ICON = 48
ICON_CELL_W = 100
PAD = 14
PAD_TOP = 38
ROOT_GAP = 60
GROUP_GAP = 30
BAND_PAD = 16
BAND_TOP = 40
BADGE = 28
BODY_X = 40
BODY_Y = 140
LEGEND_W = 380
FONT = "fontFamily=Helvetica;"
EDGE_COLOR = "#545B64"
TEAL = "#007CBD"

# alias -> (shape name, fill color, service icon?)  service icons use resourceIcon
ICONS = {
    # general / external
    "users": ("users", "#232F3D", False), "user": ("user", "#232F3D", False),
    "client": ("client", "#232F3D", False), "mobile": ("mobile_client", "#232F3D", False),
    "server": ("traditional_server", "#7D8998", False), "servers": ("servers", "#7D8998", False),
    "datacenter": ("corporate_data_center", "#7D8998", False), "internet": ("internet_alt1", "#232F3D", False),
    "router": ("router", "#8C4FFF", False),
    # networking
    "route53": ("route_53", "#8C4FFF", True), "cloudfront": ("cloudfront", "#8C4FFF", True),
    "vpc": ("vpc", "#8C4FFF", True), "tgw": ("transit_gateway", "#8C4FFF", True),
    "dx": ("direct_connect", "#8C4FFF", True), "s2s_vpn": ("site_to_site_vpn", "#8C4FFF", True),
    "global_accelerator": ("global_accelerator", "#8C4FFF", True), "cloud_wan": ("cloud_wan", "#8C4FFF", True),
    "alb": ("application_load_balancer", "#8C4FFF", False), "nlb": ("network_load_balancer", "#8C4FFF", False),
    "gwlb": ("gateway_load_balancer", "#8C4FFF", False),
    "igw": ("internet_gateway", "#8C4FFF", False), "nat": ("nat_gateway", "#8C4FFF", False),
    "vgw": ("vpn_gateway", "#8C4FFF", False), "vpn": ("vpn_connection", "#8C4FFF", False),
    "client_vpn": ("client_vpn", "#8C4FFF", True),
    "cgw": ("customer_gateway", "#8C4FFF", False), "tgw_attachment": ("transit_gateway_attachment", "#8C4FFF", False),
    "endpoint": ("endpoints", "#8C4FFF", False), "network_firewall": ("network_firewall", "#DD344C", True),
    "resolver": ("route_53_resolver", "#8C4FFF", False),
    # compute / containers
    "ec2": ("ec2", "#ED7100", True), "instance": ("instance2", "#ED7100", False),
    "instances": ("instances", "#ED7100", False), "lambda": ("lambda", "#ED7100", True),
    "lambda_fn": ("lambda_function", "#ED7100", False), "autoscaling": ("auto_scaling2", "#ED7100", True),
    "fargate": ("fargate", "#ED7100", True), "ecs": ("ecs", "#ED7100", True),
    "eks": ("eks", "#ED7100", True), "ecr": ("ecr", "#ED7100", True), "container": ("container_1", "#ED7100", False),
    # database / storage
    "aurora": ("aurora", "#C925D1", True), "rds": ("rds", "#C925D1", True),
    "dynamodb": ("dynamodb", "#C925D1", True), "elasticache": ("elasticache", "#C925D1", True),
    "aurora_instance": ("aurora_instance", "#C925D1", False), "rds_instance": ("rds_instance", "#C925D1", False),
    "db_standby": ("db_instance_standby", "#C925D1", False), "db_replica": ("db_instance_read_replica", "#C925D1", False),
    "cache_node": ("cache_node", "#C925D1", False),
    "s3": ("s3", "#7AA116", True), "bucket": ("bucket", "#7AA116", False),
    "efs": ("elastic_file_system", "#7AA116", True), "backup": ("backup", "#7AA116", True),
    # integration / analytics
    "api_gateway": ("api_gateway", "#E7157B", True), "sqs": ("sqs", "#E7157B", True),
    "sns": ("sns", "#E7157B", True), "eventbridge": ("eventbridge", "#E7157B", True),
    "step_functions": ("step_functions", "#E7157B", True), "kinesis": ("kinesis_data_streams", "#8C4FFF", True),
    "athena": ("athena", "#8C4FFF", True), "glue": ("glue", "#8C4FFF", True),
    # management / governance
    "organizations": ("organizations", "#E7157B", True), "control_tower": ("control_tower", "#E7157B", True),
    "cloudtrail": ("cloudtrail", "#E7157B", True), "cloudwatch": ("cloudwatch_2", "#E7157B", True),
    "config": ("config", "#E7157B", True), "ssm": ("systems_manager", "#E7157B", True),
    "account": ("organizations_account", "#E7157B", False),
    "management_account": ("organizations_management_account", "#E7157B", False),
    "ou": ("organizations_organizational_unit", "#E7157B", False),
    # security
    "iam": ("identity_and_access_management", "#DD344C", True), "identity_center": ("single_sign_on", "#DD344C", True),
    "guardduty": ("guardduty", "#DD344C", True), "security_hub": ("security_hub", "#DD344C", True),
    "waf": ("waf", "#DD344C", True), "shield": ("shield", "#DD344C", True),
    "kms": ("key_management_service", "#DD344C", True), "secrets_manager": ("secrets_manager", "#DD344C", True),
    "cognito": ("cognito", "#DD344C", True), "firewall_manager": ("firewall_manager", "#DD344C", True),
    "directory_service": ("directory_service", "#DD344C", True),
}

_SHAPE_GROUP = ("points=[[0,0],[0.25,0],[0.5,0],[0.75,0],[1,0],[1,0.25],[1,0.5],[1,0.75],[1,1],[0.75,1],[0.5,1],"
                "[0.25,1],[0,1],[0,0.75],[0,0.5],[0,0.25]];outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;"
                "fontSize=13;fontStyle=1;shape=mxgraph.aws4.group;verticalAlign=top;align=left;spacingLeft=30;"
                "container=1;pointerEvents=0;collapsible=0;recursiveResize=0;")
_PLAIN_GROUP = ("rounded=0;whiteSpace=wrap;html=1;fontSize=13;fontStyle=1;verticalAlign=top;align=left;spacingLeft=10;"
                "spacingTop=4;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;")
GROUPS = {
    "aws_cloud": _SHAPE_GROUP + "grIcon=mxgraph.aws4.group_aws_cloud_alt;strokeColor=#232F3E;fillColor=none;fontColor=#232F3E;",
    "region": _SHAPE_GROUP + "grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;fillColor=none;fontColor=#00A4A6;dashed=1;",
    "vpc": _SHAPE_GROUP + "grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF;fillColor=none;fontColor=#8C4FFF;",
    "public_subnet": _SHAPE_GROUP + "grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#7AA116;fillColor=#F2F6E8;fontColor=#248814;",
    "private_subnet": _SHAPE_GROUP + "grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#00A4A6;fillColor=#E6F6F7;fontColor=#147EBA;",
    "account": _SHAPE_GROUP + "grIcon=mxgraph.aws4.group_account;strokeColor=#CD2264;fillColor=none;fontColor=#CD2264;",
    "corporate_dc": _SHAPE_GROUP + "grIcon=mxgraph.aws4.group_corporate_data_center;strokeColor=#7D8998;fillColor=none;fontColor=#5A6C86;",
    "asg": _SHAPE_GROUP + "grIcon=mxgraph.aws4.group_auto_scaling_group;strokeColor=#ED7100;fillColor=none;fontColor=#ED7100;dashed=1;",
    "ec2_contents": _SHAPE_GROUP + "grIcon=mxgraph.aws4.group_ec2_instance_contents;strokeColor=#ED7100;fillColor=none;fontColor=#ED7100;",
    "security_group": _PLAIN_GROUP + "fillColor=none;strokeColor=#DD3522;fontColor=#DD3522;",
    "az": _PLAIN_GROUP + "fillColor=none;strokeColor=#147EBA;fontColor=#147EBA;dashed=1;fontStyle=0;",
    "external": _PLAIN_GROUP + "rounded=1;arcSize=6;fillColor=#F5F5F5;strokeColor=light-dark(#666666,#D4D4D4);fontColor=#333333;",
    "generic": _PLAIN_GROUP + "fillColor=none;strokeColor=#879196;fontColor=#545B64;dashed=1;",
    "layout": _PLAIN_GROUP + "fillColor=none;strokeColor=none;",
}


class SpecError(Exception):
    pass


def text_w(s, size=12):
    w = 0.0
    for ch in str(s):
        if ord(ch) >= 0x1100:
            w += size
        elif ch.isupper() or ch in "mwMW":
            w += size * 0.68
        else:
            w += size * 0.55
    return w


class Box:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def r(self):
        return self.x + self.w

    @property
    def b(self):
        return self.y + self.h

    def hits(self, o, m=0):
        return self.x < o.r + m and o.x < self.r + m and self.y < o.b + m and o.y < self.b + m


class El:
    def __init__(self, spec, parent):
        self.spec, self.parent = spec, parent
        self.id = spec.get("id")
        self.children = []
        self.kind = "group" if "group" in spec else "empty" if spec.get("empty") else "icon"
        self.w = self.h = 0
        self.box = None
        self.bands = []
        self.mg = [0, 0, 0, 0]  # extra margin top, bottom, left, right: room an align_* needs to slide into


# ---------------------------------------------------------------- parse

def build(spec_list, parent, index, problems):
    out = []
    for i, s in enumerate(spec_list or []):
        if not isinstance(s, dict):
            raise SpecError(f"element must be a mapping: {s!r}")
        e = El(s, parent)
        if e.kind != "empty" and not e.id:
            e.id = s["id"] = f"auto-{len(index)}"
        if e.id:
            if e.id in index:
                raise SpecError(f"duplicate id: {e.id}")
            index[e.id] = e
        if e.kind == "group":
            if s["group"] not in GROUPS:
                raise SpecError(f"{e.id}: unknown group kind {s['group']!r}. one of {sorted(GROUPS)}")
            e.children = build(s.get("children"), e, index, problems)
        elif e.kind == "icon":
            icon = s.get("icon")
            if not icon:
                raise SpecError(f"{e.id}: needs icon, group or empty")
            if icon not in ICONS and not str(icon).startswith("aws4:"):
                raise SpecError(f"{e.id}: unknown icon {icon!r}. use an alias or aws4:<shape name>")
        out.append(e)
    return out


# ---------------------------------------------------------------- measure

def icon_size(s):
    lines = [s.get("label", "")] + ([s["sub"]] if s.get("sub") else [])
    if s.get("dock"):
        return ICON, ICON
    w = max([ICON_CELL_W] + [text_w(t) + 12 for t in lines])
    return math.ceil(w), ICON + 8 + 16 * len([t for t in lines if t])


def flow(e):
    return [c for c in e.children if not c.spec.get("dock")]


OVERLAY_HEAD = 30


def pads(e):
    s = e.spec
    top = PAD_TOP if s.get("label") else PAD
    if getattr(e, "holds_overlay", False):
        top += OVERLAY_HEAD
    return PAD, top, PAD, PAD


def grid_cells(e, kids):
    cols = int(e.spec.get("cols", 1))
    cells, r, c = [], 0, 0
    for k in kids:
        span = int(k.spec.get("span", 1))
        if span > cols:
            raise SpecError(f"{k.id}: span {span} > cols {cols} in {e.id}")
        if c + span > cols:
            r, c = r + 1, 0
        cells.append((k, r, c, span))
        c += span
        if c >= cols:
            r, c = r + 1, 0
    return cols, cells


def measure(e, root=False):
    s = e.spec
    if e.kind == "icon":
        e.w, e.h = icon_size(s)
        return
    if e.kind == "empty":
        e.w, e.h = int(s.get("w", 1)), int(s.get("h", 1))
        return
    for c in e.children:
        measure(c)
    kids = flow(e)
    gap = int(s.get("gap", ROOT_GAP if root else GROUP_GAP))
    layout = s.get("layout", "column")
    if layout == "grid":
        cols, cells = grid_cells(e, kids)
        bands = s.get("az_columns") or []
        cgap = max(gap, 2 * BAND_PAD + 20) if bands else gap
        rows = max((r for _, r, _, _ in cells), default=-1) + 1
        cw, rh = [0] * cols, [0] * rows
        for k, r, c, span in cells:
            rh[r] = max(rh[r], k.h)
            if span == 1:
                cw[c] = max(cw[c], k.w)
        for k, r, c, span in cells:
            if span > 1:
                have = sum(cw[c:c + span]) + cgap * (span - 1)
                if k.w > have:
                    extra = (k.w - have) / span
                    for j in range(c, c + span):
                        cw[j] += extra
        e.grid = (cols, cells, cw, rh, cgap, gap)
        cw_total = sum(cw) + cgap * (cols - 1) if cols else 0
        ch_total = sum(rh) + gap * (rows - 1) if rows else 0
        if bands:
            ch_total += BAND_TOP + BAND_PAD
            cw_total += 2 * BAND_PAD
    elif layout == "row":
        cw_total = sum(k.w for k in kids) + gap * max(len(kids) - 1, 0)
        ch_total = max((k.h + k.mg[0] + k.mg[1] for k in kids), default=0)
    elif layout == "column":
        cw_total = max((k.w + k.mg[2] + k.mg[3] for k in kids), default=0)
        ch_total = sum(k.h for k in kids) + gap * max(len(kids) - 1, 0)
    else:
        raise SpecError(f"{e.id}: layout must be row, column or grid")
    e.gap = gap
    if root:
        e.w, e.h = cw_total, ch_total
        return
    left, top, right, bottom = pads(e)
    min_w = text_w(s.get("label", ""), 13) + 60
    icons_here = [k for k in kids if k.kind == "icon"]
    if s.get("label") and icons_here and layout in ("row", "column"):
        # keep the first icon's centre right of the title text, so lines entering from above miss the title
        off = kids[0].w / 2 if layout == "row" else cw_total / 2
        e.shift = max(title_end(s) + ICON / 2 + 8 - off - left, 0)
        min_w = max(min_w, cw_total + e.shift + left + right)
    e.w = max(cw_total + left + right, min_w, int(s.get("min_w", 0)))
    e.h = max(ch_total + top + bottom, int(s.get("min_h", 0)))


# ---------------------------------------------------------------- place

def place(e, x, y, w, h, root=False):
    s = e.spec
    if e.kind == "icon":
        e.box = Box(x + (w - e.w) / 2, y + (h - e.h) / 2, e.w, e.h)
        return
    e.box = Box(x, y, w, h)
    e.bands = []
    if e.kind == "empty":
        return
    left, top, right, bottom = (0, 0, 0, 0) if root else pads(e)
    ix, iy, iw, ih = x + left, y + top, w - left - right, h - top - bottom
    kids = flow(e)
    layout = s.get("layout", "column")
    gap = e.gap
    shift = getattr(e, "shift", 0)
    if shift:
        # content centred in the part right of the title clearance, or in the whole box when it fits there anyway
        natural = sum(k.w for k in kids) + gap * max(len(kids) - 1, 0) if layout == "row" else max(k.w for k in kids)
        if (iw - natural) / 2 < shift:
            ix, iw = ix + shift, iw - shift
    if layout == "grid":
        cols, cells, cw, rh, cgap, rgap = e.grid
        bands = s.get("az_columns") or []
        if bands:
            ix, iw = ix + BAND_PAD, iw - 2 * BAND_PAD
            iy, ih = iy + BAND_TOP, ih - BAND_TOP - BAND_PAD
        extra_w = (iw - (sum(cw) + cgap * (cols - 1))) / max(cols, 1)
        extra_h = (ih - (sum(rh) + rgap * (len(rh) - 1))) / max(len(rh), 1) if rh else 0
        cw = [v + extra_w for v in cw]
        rh = [v + extra_h for v in rh]
        cx = [ix + sum(cw[:j]) + cgap * j for j in range(cols)]
        ry = [iy + sum(rh[:j]) + rgap * j for j in range(len(rh))]
        for k, r, c, span in cells:
            kw = sum(cw[c:c + span]) + cgap * (span - 1)
            place(k, cx[c], ry[r], kw, rh[r])
        e.col_x = [(cx[j], cw[j]) for j in range(cols)]
        e.row_y = [(ry[j], rh[j]) for j in range(len(rh))]
        for j, label in enumerate(bands):
            if label and j < cols:
                e.bands.append((label, Box(cx[j] - BAND_PAD, iy - BAND_TOP, cw[j] + 2 * BAND_PAD,
                                           ih + BAND_TOP + BAND_PAD)))
    elif layout == "row":
        used = sum(k.w for k in kids) + gap * max(len(kids) - 1, 0)
        cx = ix + max(iw - used, 0) / 2
        for k in kids:
            # every child keeps its natural height, centred on the row: a short box (on-prem, connection path)
            # no longer stretches to the tallest sibling
            place(k, cx, iy + (ih - k.h - k.mg[0] - k.mg[1]) / 2 + k.mg[0], k.w, k.h)
            cx += k.w + gap
    else:
        used = sum(k.h for k in kids) + gap * max(len(kids) - 1, 0)
        cy = iy + max(ih - used, 0) / 2
        for k in kids:
            ml, mr = k.mg[2], k.mg[3]
            kw = iw - ml - mr if k.kind == "group" and not root and k.spec["group"] != "external" else k.w
            kx = ix + (iw - kw - ml - mr) / 2 + ml
            place(k, kx, cy, kw, k.h)
            cy += k.h + gap
    for d in e.children:
        if d.spec.get("dock"):
            dock(e, d)


def shift_tree(e, dx, dy):
    e.box = Box(e.box.x + dx, e.box.y + dy, e.box.w, e.box.h)
    e.bands = [(label, Box(b.x + dx, b.y + dy, b.w, b.h)) for label, b in e.bands]
    if hasattr(e, "col_x"):
        e.col_x = [(x + dx, w) for x, w in e.col_x]
        e.row_y = [(y + dy, h) for y, h in e.row_y]
    for c in e.children:
        if c.box:
            shift_tree(c, dx, dy)


def align(root, index, problems):
    """align_x / align_y: slide an element along its parent's stacking axis so its centre lines up with another element.

    Only the free axis moves (column parent -> x, row parent -> y), so siblings never collide; the shift is clamped
    to the parent's inner box. Used to put an entry path (actor -> CloudFront -> IGW -> ALB) on one straight line.
    """
    short = []
    for e in list(index.values()):
        for axis in ("x", "y"):
            tid = e.spec.get(f"align_{axis}")
            if not tid:
                continue
            t = index.get(tid)
            if t is None:
                raise SpecError(f"{e.id}: align_{axis} target {tid!r} not found")
            p = e.parent
            playout = p.spec.get("layout", "column")
            side = e.spec.get("dock")
            if side:
                # a docked icon slides along its own border line
                if (axis == "x") != (side in ("top", "bottom")):
                    raise SpecError(f"{e.id}: dock {side} can only use align_{'x' if side in ('top', 'bottom') else 'y'}")
                tb = icon_box(t)
                want = (tb.x + tb.w / 2) - (e.box.x + e.box.w / 2) if axis == "x" else (tb.y + tb.h / 2) - (e.box.y + e.box.h / 2)
                lo = (p.box.x - e.box.x) if axis == "x" else (p.box.y - e.box.y)
                hi = (p.box.r - e.box.r) if axis == "x" else (p.box.b - e.box.b)
                shift_tree(e, min(max(want, lo), hi) if axis == "x" else 0, min(max(want, lo), hi) if axis == "y" else 0)
                continue
            if (axis == "x" and playout != "column") or (axis == "y" and playout != "row"):
                raise SpecError(f"{e.id}: align_{axis} needs a {'column' if axis == 'x' else 'row'} parent")
            tb, eb = icon_box(t), icon_box(e) if e.kind == "icon" else e.box
            if e.kind == "group":
                # a group lines up by the middle of its icons: a spoke column centres on its hub
                ibs = [icon_box(d) for d in descendants(e) if d.kind == "icon"]
                if ibs:
                    k = "x" if axis == "x" else "y"
                    cs = [getattr(b, k) + (b.w if k == "x" else b.h) / 2 for b in ibs]
                    c = (min(cs) + max(cs)) / 2
                    eb = Box(c - 1, c - 1, 2, 2)
                else:
                    eb = e.box
            want = (tb.x + tb.w / 2) - (eb.x + eb.w / 2) if axis == "x" else (tb.y + tb.h / 2) - (eb.y + eb.h / 2)
            if p is not root:
                lo = (p.box.x + PAD - e.box.x) if axis == "x" else (p.box.y + pads(p)[1] - e.box.y)
                hi = (p.box.r - PAD - e.box.r) if axis == "x" else (p.box.b - PAD - e.box.b)
                clamped = min(max(want, lo), hi)
                if abs(clamped - want) > 1:
                    # no room to slide: ask for margin on the side it must move into, the caller lays out again
                    d = want - clamped
                    j = (0 if d < 0 else 1) if axis == "y" else (2 if d < 0 else 3)
                    short.append((e, j, abs(d)))
                    problems.append(f"확인 필요: {e.id}를 {tid}와 한 줄로 맞추려면 부모 {p.id}가 좁습니다")
                want = clamped
            shift_tree(e, want if axis == "x" else 0, want if axis == "y" else 0)
    return short


def dock(g, d):
    side = d.spec["dock"]
    b = g.box
    if "col" in d.spec and hasattr(g, "col_x"):
        cxp, cwp = g.col_x[int(d.spec["col"])]
        cx = cxp + cwp / 2
    else:
        cx = b.x + b.w * float(d.spec.get("at", 0.5))
    if "row" in d.spec and hasattr(g, "row_y"):
        ryp, rhp = g.row_y[int(d.spec["row"])]
        cy = ryp + rhp / 2
    else:
        cy = b.y + b.h * float(d.spec.get("at", 0.5))
    pos = {"top": (cx, b.y), "bottom": (cx, b.b), "left": (b.x, cy), "right": (b.r, cy)}
    if side not in pos:
        raise SpecError(f"{d.id}: dock must be top, bottom, left or right")
    px, py = pos[side]
    d.box = Box(px - ICON / 2, py - ICON / 2, ICON, ICON)


# ---------------------------------------------------------------- geometry helpers

def icon_box(e):
    """48x48 shape box for an icon, the group box for a group."""
    if e.kind == "icon":
        b = e.box
        return Box(b.x + (b.w - ICON) / 2, b.y, ICON, ICON)
    return e.box


def label_box(e):
    if e.kind != "icon":
        return None
    s, b = e.spec, e.box
    lines = [t for t in (s.get("label"), s.get("sub")) if t]
    if not lines:
        return None
    tw = max(text_w(t) for t in lines)
    if s.get("dock"):
        return Box(b.r + 4, b.y + ICON / 2 - 8 * len(lines), tw, 16 * len(lines))
    return Box(b.x + b.w / 2 - tw / 2, b.y + ICON + 4, tw, 16 * len(lines))


def below_label(e):
    lb = label_box(e)
    return lb.b - icon_box(e).b + 4 if lb and not e.spec.get("dock") else 0


def overlaps(a, b, tol=4):
    """two axis-aligned segments run along the same line for more than tol px."""
    (ax1, ay1), (ax2, ay2) = a
    (bx1, by1), (bx2, by2) = b
    if ax1 == ax2 and bx1 == bx2 and abs(ax1 - bx1) < tol:
        lo, hi = max(min(ay1, ay2), min(by1, by2)), min(max(ay1, ay2), max(by1, by2))
        return hi - lo > tol
    if ay1 == ay2 and by1 == by2 and abs(ay1 - by1) < tol:
        lo, hi = max(min(ax1, ax2), min(bx1, bx2)), min(max(ax1, ax2), max(bx1, bx2))
        return hi - lo > tol
    return False


def seg_hits(p, q, box, m=2):
    x1, x2 = sorted((p[0], q[0]))
    y1, y2 = sorted((p[1], q[1]))
    return x1 < box.r - m and box.x + m < x2 + 0.001 and y1 < box.b - m and box.y + m < y2 + 0.001


SIDES = {"top": (0.5, 0), "bottom": (0.5, 1), "left": (0, 0.5), "right": (1, 0.5)}


def auto_sides(sb, tb):
    gap_v = max(tb.y - sb.b, sb.y - tb.b)
    gap_h = max(tb.x - sb.r, sb.x - tb.r)
    if gap_h > 0 and gap_h >= gap_v:
        return ("right", "left") if tb.x >= sb.r else ("left", "right")
    return ("bottom", "top") if tb.y >= sb.b else ("top", "bottom")


def side_point(b, side, f):
    return {"top": (b.x + b.w * f, b.y), "bottom": (b.x + b.w * f, b.b),
            "left": (b.x, b.y + b.h * f), "right": (b.r, b.y + b.h * f)}[side]


def route(p0, es, p3, en, mid):
    vert = ("top", "bottom")
    if es in vert and en in vert:
        if abs(p0[0] - p3[0]) < 1:
            return []
        y = p0[1] + (p3[1] - p0[1]) * mid if es != en else (max(p0[1], p3[1]) + 30 if es == "bottom" else min(p0[1], p3[1]) - 30)
        return [(p0[0], y), (p3[0], y)]
    if es not in vert and en not in vert:
        if abs(p0[1] - p3[1]) < 1:
            return []
        x = p0[0] + (p3[0] - p0[0]) * mid if es != en else (max(p0[0], p3[0]) + 30 if es == "right" else min(p0[0], p3[0]) - 30)
        return [(x, p0[1]), (x, p3[1])]
    if es in vert:
        return [(p0[0], p3[1])]
    return [(p3[0], p0[1])]


# ---------------------------------------------------------------- render

def render(spec):
    problems = []
    index = {}
    root_spec = {"id": "__root", "group": "generic", "layout": spec.get("layout", "column"),
                 "gap": spec.get("gap", ROOT_GAP), "children": spec.get("body", [])}
    if root_spec["layout"] == "grid":
        root_spec["cols"] = spec.get("cols", 1)
    root = El(root_spec, None)
    root.children = build(root_spec["children"], root, index, problems)
    for o in spec.get("overlays", []) or []:
        for m in o.get("over", []):
            if m in index and index[m].parent is not root:
                index[m].parent.holds_overlay = True
    # a centred sibling moves half as far as the added margin, so the gap closes over a few rounds
    for _ in range(12):
        measure(root, root=True)
        place(root, BODY_X, BODY_Y, root.w, root.h, root=True)
        tried = []
        short = align(root, index, tried)
        if not short:
            break
        for e, j, d in short:
            e.mg[j] += d
    problems += tried
    straighten(root, index, spec)

    icons = [e for e in index.values() if e.kind == "icon"]
    groups = [e for e in index.values() if e.kind == "group"]
    obstacles = [(e.id, icon_box(e)) for e in icons] + [(e.id, lb) for e in icons if (lb := label_box(e))]

    # overlays: dashed boxes drawn around members that the layout already placed
    overlays = []
    for o in spec.get("overlays", []) or []:
        members = [index.get(m) for m in o.get("over", [])]
        if not members or None in members:
            raise SpecError(f"overlay {o.get('id')}: unknown member in {o.get('over')}")
        if o.get("group", "generic") not in GROUPS:
            raise SpecError(f"overlay {o.get('id')}: unknown group kind {o.get('group')!r}")
        boxes = [m.box for m in members]
        pad = float(o.get("pad", 12))
        top = 26 if o.get("label") else pad
        b = Box(min(x.x for x in boxes) - pad, min(x.y for x in boxes) - top,
                0, 0)
        b.w = max(x.r for x in boxes) + pad - b.x
        b.h = max(x.b for x in boxes) + pad - b.y
        anc = lca(members)
        overlays.append((o, b, anc))
        member_ids = set(o["over"]) | {d.id for m in members for d in descendants(m)}
        for e in icons:
            if e.id not in member_ids and icon_box(e).hits(b):
                problems.append(f"확인 필요: overlay {o.get('id')} 상자가 {e.id}를 덮습니다")

    # an external actor reaches the system through one entry point
    for a in index.values():
        if a.kind == "group" and a.spec["group"] in ("external", "corporate_dc"):
            inside = {a.id} | {d.id for d in descendants(a)}
            outs = [ed for ed in spec.get("edges", []) or []
                    if ed.get("from") in inside and ed.get("to") not in inside and not ed.get("dashed")]
            if len(outs) > 1:
                problems.append(f"확인 필요: 외부 행위자 {a.id}에서 선 {len(outs)}개가 나갑니다. 첫 진입점 하나로 잇고 나머지는 진입점 뒤에서 갈라지게 하세요")

    # edges
    edges = []
    for i, ed in enumerate(spec.get("edges", []) or []):
        s, t = index.get(ed.get("from")), index.get(ed.get("to"))
        if s is None or t is None:
            raise SpecError(f"edge {i}: unknown from/to {ed.get('from')} -> {ed.get('to')}")
        sb, tb = icon_box(s), icon_box(t)
        es, en = auto_sides(sb, tb)
        # a docked icon sits on a boundary: reach it from the side the other end is on
        for node, other, which in ((t, s, "en"), (s, t, "es")):
            side = node.spec.get("dock")
            if side:
                inside = node.parent in ancestors(other)
                opposite = {"top": "bottom", "bottom": "top", "left": "right", "right": "left"}[side]
                facing = {"top": "bottom", "bottom": "top", "left": "right", "right": "left"}
                if which == "en":
                    en = opposite if inside else side
                    es = facing[en]
                else:
                    es = opposite if inside else side
                    en = facing[es]
        es, en = ed.get("exit", es), ed.get("entry", en)
        edges.append({"spec": ed, "s": s, "t": t, "sb": sb, "tb": tb, "es": es, "en": en, "id": ed.get("id", f"edge-{i}")})
    ports = {}
    for e in edges:
        ports.setdefault((e["s"].id, e["es"]), []).append((e, "s"))
        ports.setdefault((e["t"].id, e["en"]), []).append((e, "t"))
    for (_, side), lst in ports.items():
        horiz = side in ("top", "bottom")

        def other(item):
            e, end = item
            ob = e["tb"] if end == "s" else e["sb"]
            return ob.x + ob.w / 2 if horiz else ob.y + ob.h / 2
        lst.sort(key=other)
        for j, (e, end) in enumerate(lst):
            e["f" + end] = (j + 1) / (len(lst) + 1)
    used = []
    borders = []
    for g in groups:
        if g.spec["group"] == "layout":
            continue
        b_ = g.box
        borders.append((g, [((b_.x, b_.y), (b_.r, b_.y)), ((b_.x, b_.b), (b_.r, b_.b)), ((b_.x, b_.y), (b_.x, b_.b)), ((b_.r, b_.y), (b_.r, b_.b))]))
    for g in groups:
        for _, bb in g.bands:
            borders.append((g, [((bb.x, bb.y), (bb.r, bb.y)), ((bb.x, bb.b), (bb.r, bb.b)), ((bb.x, bb.y), (bb.x, bb.b)), ((bb.r, bb.y), (bb.r, bb.b))]))
    titles = [(g, Box(g.box.x + title_end(g.spec) - text_w(g.spec["label"], 13) - 2, g.box.y + 2, text_w(g.spec["label"], 13) + 4, 22))
              for g in groups if g.spec.get("label") and g.spec["group"] not in ("generic", "external", "security_group")]
    for e in edges:
        sb, tb, es, en = e["sb"], e["tb"], e["es"], e["en"]
        # straight line when the boxes overlap on the cross axis and each port is used once
        if {es, en} == {"top", "bottom"} and len(ports[(e["s"].id, es)]) == 1 and len(ports[(e["t"].id, en)]) == 1:
            lo, hi = max(sb.x, tb.x), min(sb.r, tb.r)
            if hi - lo > 8:
                xm = (lo + hi) / 2
                e["fs"], e["ft"] = (xm - sb.x) / sb.w, (xm - tb.x) / tb.w
        if {es, en} == {"left", "right"} and len(ports[(e["s"].id, es)]) == 1 and len(ports[(e["t"].id, en)]) == 1:
            lo, hi = max(sb.y, tb.y), min(sb.b, tb.b)
            if hi - lo > 8:
                ym = (lo + hi) / 2
                e["fs"], e["ft"] = (ym - sb.y) / sb.h, (ym - tb.y) / tb.h
        # an icon label hangs below the icon: leave and enter the bottom below the label
        e["ds"] = below_label(e["s"]) if es == "bottom" else 0
        e["dt"] = below_label(e["t"]) if en == "bottom" else 0
        p0, p3 = side_point(sb, es, e["fs"]), side_point(tb, en, e["ft"])
        e["p0"], e["p3"] = (p0[0], p0[1] + e["ds"]), (p3[0], p3[1] + e["dt"])
        skip = {e["s"].id, e["t"].id}
        ends = {id(x) for x in ancestors(e["s"]) + ancestors(e["t"])} | {id(e["s"]), id(e["t"])}

        def faults(path):
            segs = list(zip(path, path[1:]))
            out = [f"관계없는 경계 {g.id}를 가로지릅니다" for g in groups
                   if id(g) not in ends and g.spec["group"] != "layout" and any(seg_hits(p, q, g.box, 6) for p, q in segs)]
            out += [f"{oid}를 지납니다" for oid, ob in obstacles
                    if oid not in skip and any(seg_hits(p, q, ob) for p, q in segs)][:1]
            out += [f"{g.id}의 제목을 지납니다" for g, tb in titles if any(seg_hits(p, q, tb, 0) for p, q in segs)][:1]
            out += [f"{g.id} 경계선 위를 지납니다" for g, bs in borders if any(overlaps(sg, b_, 6) for sg in segs for b_ in bs)][:1]
            if any(overlaps(sg, u) for sg in segs for u in used):
                out.append("다른 선과 같은 통로를 겹쳐 지납니다")
            return out

        # a Z bend can sit anywhere between the ends: take the first height (or x) that crosses nothing
        mids = [float(e["spec"]["mid"])] if "mid" in e["spec"] else [0.5, 0.35, 0.65, 0.2, 0.8, 0.1, 0.9, 0.05, 0.95]
        best = None
        for mid in mids:
            pts = route(e["p0"], es, e["p3"], en, mid)
            path = [e["p0"]] + pts + [e["p3"]]
            f = faults(path)
            if best is None or len(f) < len(best[2]):
                best = (pts, path, f)
            if not f or len(pts) != 2:
                break
        e["pts"], path, f = best
        problems += [f"확인 필요: 선 {e['s'].id} -> {e['t'].id}이 {x}" for x in f]
        used += list(zip(path, path[1:]))
        e["path"] = path

    # edge labels sit at the middle of the path length
    for e in edges:
        text = e["spec"].get("label")
        if not text:
            continue
        path = e["path"]
        segs = [math.dist(path[j], path[j + 1]) for j in range(len(path) - 1)]
        half, j = sum(segs) / 2, 0
        while j < len(segs) - 1 and half > segs[j]:
            half -= segs[j]
            j += 1
        a, b = path[j], path[j + 1]
        f = half / segs[j] if segs[j] else 0
        mx, my = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        lw = text_w(text, 11) + 6
        obstacles.append((e["id"] + "-label", Box(mx - lw / 2, my - 8, lw, 16)))

    # a title crossed by an edge: plain boxes and overlays move the title, shape groups get a warning
    def strip(b, sp, where="left"):
        tw_ = text_w(sp["label"], 13)
        if where == "right":
            return Box(b.r - tw_ - 12, b.y + 2, tw_ + 4, 22)
        if where == "bottom":
            return Box(b.x + 8, b.b - 24, tw_ + 4, 22)
        return Box(b.x + title_end(sp) - tw_ - 2, b.y + 2, tw_ + 4, 22)

    def crossed(box):
        return any(seg_hits(e["path"][j], e["path"][j + 1], box, 0) for e in edges for j in range(len(e["path"]) - 1))
    titled = [(g.spec, g.box, g.id, g.spec["group"] in ("generic", "external", "security_group", "layout")) for g in groups if g.spec.get("label")]
    titled += [(o, ob, o.get("id"), True) for o, ob, _ in overlays if o.get("label")]
    for sp, b, gid, movable in titled:
        if not crossed(strip(b, sp)):
            continue
        where = next((w for w in ("right", "bottom") if movable and not crossed(strip(b, sp, w))), None)
        if where:
            sp["_title"] = where
        else:
            problems.append(f"확인 필요: 선이 {gid}의 제목을 지납니다")

    # step badges near the source end of each numbered edge
    badges = []
    taken = [b for _, b in obstacles]
    # group titles sit in the top-left strip of each group
    taken += [Box(g.box.x, g.box.y, text_w(g.spec.get("label", ""), 13) + 44, 30) for g in groups if g.spec.get("label")]
    for e in edges:
        n = e["spec"].get("step")
        if n is None:
            continue
        p0 = e["p0"]
        p1 = (e["pts"] + [e["p3"]])[0]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy) or 1
        ux, uy = dx / ln, dy / ln
        along = min(ln / 2, 34)
        # try the side the path turns toward first, so badges of sibling edges do not swap
        rest = e["pts"][1:] + [e["p3"]]
        turn = next(((q[0] - p1[0]) * -uy + (q[1] - p1[1]) * ux for q in rest if abs(q[0] - p1[0]) + abs(q[1] - p1[1]) > 1), 1)
        first = 1 if turn >= 0 else -1
        cands = []
        for off in (24, 44):
            for side in (first, -first):
                for a in (along, along + 26, 14, along + 52):
                    cx = p0[0] + ux * a + (-uy) * side * off
                    cy = p0[1] + uy * a + ux * side * off
                    cands.append(Box(cx - BADGE / 2, cy - BADGE / 2, BADGE, BADGE))
        pick = next((c for c in cands if not any(c.hits(t, 4) for t in taken)), None)
        if pick is None:
            pick = cands[0]
            problems.append(f"확인 필요: 배지 {n}이 다른 요소와 겹칩니다")
        taken.append(pick)
        badges.append((n, pick, e["id"]))

    # body bounds
    all_boxes = [e.box for e in index.values() if e.box] + [b for _, b, _ in overlays] + [b for _, b, _ in badges]
    all_boxes += [lb for e in icons if (lb := label_box(e))]
    for e in index.values():
        all_boxes += [b for _, b in e.bands]
    body_r = max(b.r for b in all_boxes)
    body_b = max(b.b for b in all_boxes)
    minx = min(b.x for b in all_boxes)
    if minx < 20:
        problems.append(f"확인 필요: 요소가 왼쪽 여백 밖({minx:.0f}px)으로 나갑니다")

    steps = spec.get("steps") or []
    step_ns = {n for n, _, _ in badges}
    for st in steps:
        if st.get("n") not in step_ns:
            problems.append(f"확인 필요: 범례 단계 {st.get('n')}에 해당하는 선이 없습니다")
    for n in sorted(step_ns - {st.get('n') for st in steps}):
        problems.append(f"확인 필요: 배지 {n}의 설명이 steps에 없습니다")
    legend = spec.get("legend", "auto")
    show_legend = bool(steps) and legend != "off"

    cells = []
    cid = iter(range(10 ** 6))
    total_r = body_r + (40 + LEGEND_W if show_legend else 0)

    # title block
    tw = total_r - BODY_X
    cells.append(vtx("title", spec.get("title", ""), FONT + "text;html=1;fontSize=30;fontStyle=1;align=left;verticalAlign=top;fontColor=#232F3E;", BODY_X, 24, tw, 42))
    if spec.get("subtitle"):
        cells.append(vtx("subtitle", spec["subtitle"], FONT + "text;html=1;fontSize=16;align=left;verticalAlign=top;fontColor=#545B64;whiteSpace=wrap;", BODY_X, 70, tw, 26))
    cells.append(f'<mxCell id="title-line" value="" style="endArrow=none;html=1;strokeColor=#FF9900;strokeWidth=3;" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="{BODY_X}" y="108" as="sourcePoint"/><mxPoint x="{total_r:.0f}" y="108" as="targetPoint"/></mxGeometry></mxCell>')

    def emit(e, parent_id, pb):
        if e.kind == "empty":
            return
        b = e.box if e.kind == "group" else icon_box(e)
        rx, ry = b.x - (pb.x if pb else 0), b.y - (pb.y if pb else 0)
        if e.kind == "group":
            cells.append(vtx(e.id, e.spec.get("label", ""), FONT + GROUPS[e.spec["group"]] + extra_style(e.spec), rx, ry, b.w, b.h, parent_id))
            for label, bb in e.bands:
                cells.append(vtx(f"{e.id}-az-{next(cid)}", label, FONT + GROUPS["az"], bb.x - b.x, bb.y - b.y, bb.w, bb.h, e.id))
            for c in flow(e):
                emit(c, e.id, b)
            for o, ob, anc in overlays:
                if anc is e:
                    cells.append(vtx(o.get("id", f"overlay-{next(cid)}"), o.get("label", ""), FONT + GROUPS[o.get("group", "generic")] + extra_style(o),
                                     ob.x - b.x, ob.y - b.y, ob.w, ob.h, e.id))
            for c in e.children:
                if c.spec.get("dock"):
                    emit(c, e.id, b)
        else:
            cells.append(vtx(e.id, icon_label(e.spec), icon_style(e.spec), rx, ry, ICON, ICON, parent_id))

    for o, ob, anc in overlays:
        if anc is root:
            cells.append(vtx(o.get("id", f"overlay-{next(cid)}"), o.get("label", ""), FONT + GROUPS[o.get("group", "generic")] + extra_style(o), ob.x, ob.y, ob.w, ob.h))
    for c in root.children:
        emit(c, "1", None)

    for e in edges:
        ed = e["spec"]
        fs, ft = e["fs"], e["ft"]
        ex, ey = {"top": (fs, 0), "bottom": (fs, 1), "left": (0, fs), "right": (1, fs)}[e["es"]]
        nx, ny = {"top": (ft, 0), "bottom": (ft, 1), "left": (0, ft), "right": (1, ft)}[e["en"]]
        style = (FONT + f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;endSize=4;startSize=4;strokeColor={EDGE_COLOR};strokeWidth=1.5;"
                 f"fontSize=11;fontColor=#232F3E;labelBackgroundColor=default;exitX={ex:.3f};exitY={ey:.3f};exitDx=0;exitDy={e['ds']:.0f};exitPerimeter=0;"
                 f"entryX={nx:.3f};entryY={ny:.3f};entryDx=0;entryDy={e['dt']:.0f};entryPerimeter=0;")
        if ed.get("dashed"):
            style += "dashed=1;"
        style += "startArrow=block;startFill=1;" if ed.get("both") else "startArrow=none;"
        pts = "".join(f'<mxPoint x="{x:.1f}" y="{y:.1f}"/>' for x, y in e["pts"])
        pts = f'<Array as="points">{pts}</Array>' if pts else ""
        cells.append(f'<mxCell id={quoteattr(e["id"])} value={quoteattr(ed.get("label", ""))} style={quoteattr(style)} edge="1" parent="1" source={quoteattr(e["s"].id)} target={quoteattr(e["t"].id)}><mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>')

    badge_style = FONT + f"rounded=1;whiteSpace=wrap;html=1;fillColor={TEAL};strokeColor=default;strokeWidth=2;fontColor=#FFFFFF;fontStyle=1;fontSize=16;arcSize=20;"
    for n, b, eid in badges:
        cells.append(vtx(f"badge-{eid}", str(n), badge_style, b.x, b.y, b.w, b.h))

    if show_legend:
        lx, ly = body_r + 40, BODY_Y
        tx_w = LEGEND_W - 70
        y = ly + 44
        entries = []
        for st in steps:
            title, text = st.get("title", ""), st.get("text", "")
            lines = (1 if title else 0) + max(1, math.ceil(text_w(text, 13) / tx_w)) if text else 1
            h = max(40, lines * 19 + 6)
            entries.append((st, y, h))
            y += h + 10
        if any(e["spec"].get("dashed") for e in edges):
            y += 6
            dash_note = spec.get("dashed_note", "점선: 비동기·대체·관리 경로")
            entries.append(({"note": dash_note}, y, 22))
            y += 32
        lh = max(y - ly, body_b - ly)
        cells.append(vtx("legend", spec.get("legend_title", "흐름"), FONT + "rounded=1;arcSize=2;whiteSpace=wrap;html=1;fillColor=light-dark(#EDF3FF,#305363);strokeColor=none;verticalAlign=top;align=left;spacingLeft=16;spacingTop=10;fontSize=16;fontStyle=1;fontColor=#232F3E;", lx, ly, LEGEND_W, lh))
        for st, yy, h in entries:
            if "note" in st:
                cells.append(vtx(f"legend-note-{next(cid)}", st["note"], FONT + "text;html=1;fontSize=12;fontStyle=2;align=left;verticalAlign=top;fontColor=#545B64;", lx + 16, yy, LEGEND_W - 32, h))
                continue
            cells.append(vtx(f"legend-badge-{st.get('n')}", str(st.get("n")), badge_style, lx + 16, yy, 32, 32))
            body = (f"<b>{escape(str(st.get('title', '')))}</b><br>" if st.get("title") else "") + escape(str(st.get("text", "")))
            cells.append(vtx(f"legend-text-{st.get('n')}", body, FONT + "text;html=1;fontSize=13;align=left;verticalAlign=top;whiteSpace=wrap;fontColor=light-dark(#000000,#FFFFFF);", lx + 58, yy - 2, tx_w, h))
        body_b = max(body_b, ly + lh)

    page_w, page_h = math.ceil(total_r + 40), math.ceil(body_b + 40)
    xml = ('<mxfile host="akbun-drawio-aws"><diagram name="Page-1" id="page-1">'
           f'<mxGraphModel dx="{page_w}" dy="{page_h}" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" '
           f'page="0" pageScale="1" pageWidth="{page_w}" pageHeight="{page_h}" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
           + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>\n")
    return xml, problems


def straighten(root, index, spec):
    """Arrange before routing: an edge whose ends are slightly off one line gets one end slid onto it.

    The moved element is the end icon or the highest ancestor below the two ends' common ancestor whose parent
    stacks the other way (column parent -> x, row parent -> y), clamped to the parent's inner box. Pairs already
    straight (spec align_* and earlier edges) are kept: a move that would pull one of their ends away is skipped.
    """
    pinned = []
    for e in index.values():
        for axis in ("x", "y"):
            if e.spec.get(f"align_{axis}") in index:
                pinned.append((e.id, e.spec[f"align_{axis}"]))

    def centre(e, axis):
        b = icon_box(e)
        return b.x + b.w / 2 if axis == "x" else b.y + b.h / 2

    for ed in spec.get("edges", []) or []:
        s, t = index.get(ed.get("from")), index.get(ed.get("to"))
        if s is None or t is None or s.kind != "icon" or t.kind != "icon" or "exit" in ed or "entry" in ed:
            continue
        docked = s if s.spec.get("dock") else t if t.spec.get("dock") else None
        if docked:
            # a docked icon is crossed through its border: slide it along that border onto the other end
            axis = "x" if docked.spec["dock"] in ("top", "bottom") else "y"
            other = t if docked is s else s
            want = centre(other, axis) - centre(docked, axis)
            p = docked.parent
            lo = (p.box.x - docked.box.x) if axis == "x" else (p.box.y - docked.box.y)
            hi = (p.box.r - docked.box.r) if axis == "x" else (p.box.b - docked.box.b)
            if 1 <= abs(want) <= 160 and lo <= want <= hi and not any((a == docked.id) != (b == docked.id) for a, b in pinned):
                shift_tree(docked, want if axis == "x" else 0, want if axis == "y" else 0)
            pinned.append((s.id, t.id))
            continue
        es, _ = auto_sides(icon_box(s), icon_box(t))
        axis = "x" if es in ("top", "bottom") else "y"
        off = centre(t, axis) - centre(s, axis)
        if abs(off) < 1:
            pinned.append((s.id, t.id))
            continue
        if abs(off) > 160:
            continue
        common = lca([s, t])
        for node, want in ((t, -off), (s, off)):
            el, done = node, False
            while el.parent is not None and el.parent is not common.parent and el is not common:
                p = el.parent
                playout = p.spec.get("layout", "column")
                if playout == ("column" if axis == "x" else "row"):
                    moved = {el.id} | {d.id for d in descendants(el)}
                    if not any((a in moved) != (b in moved) for a, b in pinned):
                        inner = 0 if p.parent is None else (PAD if axis == "x" else None)
                        if axis == "x":
                            lo = p.box.x + (inner or 0) - el.box.x
                            hi = p.box.r - (inner or 0) - el.box.r
                        else:
                            lo = p.box.y + (0 if p.parent is None else pads(p)[1]) - el.box.y
                            hi = p.box.b - (0 if p.parent is None else PAD) - el.box.b
                        if lo - 0.5 <= want <= hi + 0.5:
                            shift_tree(el, want if axis == "x" else 0, want if axis == "y" else 0)
                            done = True
                    break
                el = p
                if el is common:
                    break
            if done:
                pinned.append((s.id, t.id))
                break


def ancestors(e):
    out, p = [], e.parent
    while p is not None:
        out.append(p)
        p = p.parent
    return out


def descendants(e):
    out = []
    for c in e.children:
        out.append(c)
        out += descendants(c)
    return out


def lca(members):
    chains = []
    for m in members:
        chain, p = [], m.parent
        while p is not None:
            chain.append(p)
            p = p.parent
        chains.append(chain)
    for p in chains[0]:
        if all(p in c for c in chains[1:]):
            return p
    return chains[0][-1]


def title_end(s):
    """x offset, from the group's left edge, where its title text ends."""
    shaped = GROUPS.get(s.get("group", "generic"), "").find("shape=mxgraph.aws4.group") >= 0
    return (30 if shaped else 10) + text_w(s.get("label", ""), 13)


def extra_style(s):
    out = ""
    if s.get("color"):
        out += f"strokeColor={s['color']};fontColor={s['color']};"
    if s.get("solid"):
        out += "dashed=0;"
    if s.get("_title") == "right":
        out += "align=right;spacingRight=10;"
    if s.get("_title") == "bottom":
        out += "verticalAlign=bottom;spacingBottom=4;"
    return out


def icon_label(s):
    label = escape(str(s.get("label", "")))
    if s.get("sub"):
        label += f'<br><i><font style="color:#545B64">{escape(str(s["sub"]))}</font></i>'
    return label


def icon_style(s):
    icon = str(s["icon"])
    if icon.startswith("aws4:"):
        name, color, service = icon[5:], s.get("color", "#232F3D"), bool(s.get("service", True))
    else:
        name, color, service = ICONS[icon]
    color = s.get("color", color)
    st = FONT + ("sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;dashed=0;html=1;fontSize=12;fontStyle=0;aspect=fixed;pointerEvents=1;")
    if s.get("dock"):
        st += "labelPosition=right;verticalLabelPosition=middle;align=left;verticalAlign=middle;spacingLeft=4;labelBackgroundColor=default;"
    else:
        st += "verticalLabelPosition=bottom;verticalAlign=top;align=center;"
    if service:
        st += f"fillColor={color};strokeColor=#ffffff;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{name};"
    else:
        st += f"fillColor={color};strokeColor=none;shape=mxgraph.aws4.{name};"
    return st


def vtx(cid, value, style, x, y, w, h, parent="1"):
    return (f'<mxCell id={quoteattr(cid)} value={quoteattr(str(value))} style={quoteattr(style)} vertex="1" parent={quoteattr(parent)}>'
            f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>')


# ---------------------------------------------------------------- cli

def load(path):
    text = Path(path).read_text(encoding="utf-8")
    if path.endswith(".json"):
        import json
        return json.loads(text)
    import yaml
    return yaml.safe_load(text)


def selftest():
    import xml.etree.ElementTree as ET
    spec = {
        "title": "t", "subtitle": "s",
        "body": [
            {"id": "ext", "group": "external", "label": "Users", "layout": "row", "children": [{"id": "u", "icon": "users", "label": "Users"}]},
            {"id": "vpc", "group": "vpc", "label": "VPC", "layout": "grid", "cols": 3, "az_columns": ["AZ a", None, "AZ b"],
             "children": [
                 {"id": "igw", "icon": "igw", "label": "IGW", "dock": "top", "col": 1},
                 {"id": "pa", "group": "public_subnet", "label": "Public a", "children": [{"id": "na", "icon": "nat", "label": "NAT"}]},
                 {"id": "alb", "icon": "alb", "label": "ALB"},
                 {"id": "pb", "group": "public_subnet", "label": "Public b", "children": [{"id": "nb", "icon": "nat", "label": "NAT"}]},
                 {"id": "aa", "group": "private_subnet", "label": "App a", "children": [{"id": "ea", "icon": "instance", "label": "EC2"}]},
                 {"empty": True},
                 {"id": "ab", "group": "private_subnet", "label": "App b", "children": [{"id": "eb", "icon": "instance", "label": "EC2"}]},
             ]},
        ],
        "overlays": [{"id": "asg", "group": "asg", "label": "ASG", "over": ["ea", "eb"]}],
        "edges": [{"from": "u", "to": "igw", "step": 1}, {"from": "igw", "to": "alb", "step": 2},
                  {"from": "alb", "to": "ea"}, {"from": "alb", "to": "eb"}],
        "steps": [{"n": 1, "text": "a"}, {"n": 2, "text": "b"}],
    }
    xml, problems = render(spec)
    root = ET.fromstring(xml)
    ids = [c.get("id") for c in root.iter("mxCell")]
    assert len(ids) == len(set(ids)), "duplicate ids"
    cells = {c.get("id"): c for c in root.iter("mxCell")}
    for c in root.iter("mxCell"):
        if c.get("edge") == "1" and c.get("source"):
            assert c.get("source") in cells and c.get("target") in cells
    # tiers align: both private subnets share y, AZ bands exist, asg overlay emitted
    ya = cells["aa"].find("mxGeometry").get("y")
    yb = cells["ab"].find("mxGeometry").get("y")
    assert ya == yb, (ya, yb)
    assert sum(1 for i in ids if "-az-" in i) == 2
    assert "asg" in cells and "legend" in cells and "badge-edge-0" in cells
    # two edges leaving alb bottom use different exit points
    exits = [c.get("style").split("exitX=")[1].split(";")[0] for c in root.iter("mxCell") if c.get("source") == "alb"]
    assert len(set(exits)) == 2, exits
    # a crossing edge is reported
    bad = {"body": [{"id": "row", "group": "generic", "layout": "row", "children": [
        {"id": "a", "icon": "ec2", "label": "a"}, {"id": "b", "icon": "ec2", "label": "b"}, {"id": "c", "icon": "ec2", "label": "c"}]}],
        "edges": [{"from": "a", "to": "c"}]}
    _, pr = render(bad)
    assert any("b를 지납니다" in p for p in pr), pr
    try:
        render({"body": [{"id": "x", "icon": "nope"}]})
        raise AssertionError("unknown icon accepted")
    except SpecError:
        pass
    with tempfile.TemporaryDirectory() as d:
        Path(d, "x.drawio").write_text(xml)
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?")
    ap.add_argument("-o", "--output")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.spec:
        ap.error("spec path required")
    try:
        xml, problems = render(load(a.spec))
    except SpecError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    out = Path(a.output or Path(a.spec).with_suffix(".drawio"))
    out.write_text(xml, encoding="utf-8")
    print(out)
    for p in problems:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
