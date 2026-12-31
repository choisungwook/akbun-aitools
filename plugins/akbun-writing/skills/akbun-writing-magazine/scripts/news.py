import json
import re
import sys
from collections import Counter
from datetime import date, datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from render import ASSETS, save


SECTIONS = ("주요 읽을거리", "보안", "새로운 기능", "AI 읽을거리", "기타")


def section_name(story):
  if story["template"] == "AE":
    return story.get("section", SECTIONS[0])
  return story.get("section", SECTIONS[-1])


def require(condition, field):
  if not condition:
    raise ValueError(field)


def text(value):
  require(isinstance(value, str) and value.strip(), "empty text")
  return escape(value)


def validate(data):
  require(data["version"] == 1 and type(data["demo"]) is bool, "version/demo")
  date.fromisoformat(data["date"])
  ZoneInfo(data["timezone"])
  require(type(data["duplicates"]) is int and data["duplicates"] >= 0, "duplicates")
  ids = set()
  urls = set()
  for source in data["sources"]:
    key = source["id"]
    require(re.fullmatch(r"s[1-9][0-9]*", key) and key not in ids, "source id")
    ids.add(key)
    require(source["location"] in ("new", "later", "feed"), "location")
    minutes = source["minutes"]
    require(minutes is None or type(minutes) is int and minutes > 0, "minutes")
    require(source["url"] not in urls, "duplicate URL")
    urls.add(source["url"])
    if data["demo"]:
      require(source["url"] == "#" + key, "demo link")
      text(source["excerpt"])
    else:
      require("excerpt" not in source, "demo-only excerpt")
  used = set()
  leads = 0
  for story in data["stories"]:
    kind = story["template"]
    require(kind in ("AE", "AF", "AG", "AH"), "template")
    section = section_name(story)
    require(section in SECTIONS and (section == SECTIONS[0]) == (kind == "AE"), "section")
    leads += kind == "AE"
    refs = story["sources"]
    require(isinstance(refs, list) and len(refs) == len(set(refs)) and set(refs) <= ids - used, "story sources")
    used.update(refs)
    if kind == "AG":
      angles = story["angles"]
      require(2 <= len(refs) <= 3 and isinstance(angles, list) and len(angles) == len(refs), "angles")
      for angle in angles:
        text(angle)
    else:
      require(len(refs) == 1, "single source")
    if kind in ("AE", "AG"):
      text(story["takeaway"])
    checks = story.get("checks", [])
    require(isinstance(checks, list), "checks")
    for check in checks:
      require(datetime.fromisoformat(check["checked_at"]).tzinfo, "checked_at")
      require(check["status"] in ("확인", "불일치", "미확인"), "status")
      require(isinstance(check["evidence"], list) and (check["evidence"] or check["status"] == "미확인"), "evidence")
      urls.update(item["url"] for item in check["evidence"])
  require(leads <= 1, "multiple leads")
  for url in urls:
    if data["demo"]:
      require(url in {"#" + key for key in ids}, "unknown reference")
    else:
      parts = urlsplit(url)
      require(parts.scheme in ("http", "https") and parts.hostname and parts.username is None and not re.search(r"[\s\\]", url), "unsafe URL")


def link(item):
  return f'<a rel="noreferrer" href="{text(item["url"])}">{text(item["name"])} ↗</a>'


def credit(source):
  minutes = source["minutes"]
  return link(source) + (f' · {minutes}분' if minutes else '')


def audit(checks):
  if not checks:
    return ""
  rows = []
  for check in checks:
    status = check["status"]
    evidence = " · ".join(map(link, check["evidence"])) or "접근 가능한 근거 없음"
    rows.append(f"""<div class="record"><b>{status}</b> {text(check["claim"])}
      <p>{text(check["result"])}</p>{text(check["method"])} · {evidence}
      <time>{text(check["checked_at"])}</time></div>""")
  return f'<details class="audit"><summary>검증 기록 {len(rows)}건</summary>{"".join(rows)}</details>'


def article(story, sources):
  refs = [sources[key] for key in story["sources"]]
  title = text(story["title"])
  topic = text(story["topic"])
  body = f'<p>{text(story["summary"])}</p>'
  if story["template"] == "AG":
    body += '<div class="angles">' + "".join(
      f'<div>{credit(source)}<p>{text(angle)}</p></div>' for source, angle in zip(refs, story["angles"], strict=True)
    ) + '</div>'
  if story.get("takeaway"):
    body += f'<aside>{text(story["takeaway"])}</aside>'
  source_link = credit(refs[0]) if len(refs) == 1 else ""
  checks = story.get("checks", [])
  if source_link or checks:
    body += f'<div class="meta">{source_link}{audit(checks)}</div>'
  if story["template"] == "AE":
    return f'<article class="AE"><h3>{title}</h3>{body}</article>'
  if any(check["status"] == "미확인" for check in checks):
    topic = "미확인"
  return f'<article><details class="story"><summary><small>{topic}</small><strong>{title}</strong></summary>{body}</details></article>'


def index_entry(source):
  label = "구독" if source["location"] == "feed" else "저장"
  excerpt = f'<p>{text(source["excerpt"])}</p>' if source.get("excerpt") else ""
  return f'<li id="{source["id"]}"><small>{label}</small> {text(source["title"])}　{credit(source)}{excerpt}</li>'


def render_issue(data):
  validate(data)
  sources = {item["id"]: item for item in data["sources"]}
  feed = sum(item["location"] == "feed" for item in sources.values())
  counts = Counter(check["status"] for story in data["stories"] for check in story.get("checks", []))
  totals = "　".join(f"{status} {counts[status]}" for status in ("확인", "불일치", "미확인") if counts[status])
  audit_summary = f"<br>주장별 검증　{totals}" if totals else ""
  sections = []
  for label in SECTIONS:
    cards = "".join(article(story, sources) for story in data["stories"] if section_name(story) == label)
    if cards:
      sections.append(f'<section><h2>{label}</h2><div>{cards}</div></section>')
  title = text(data["title"])
  badge = "가상 기사·검증 예시" if data["demo"] else "개인 열람용"
  css = (ASSETS / "news.css").read_text(encoding="utf-8")
  return f"""<!doctype html><html lang="ko"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{css}</style>
<header><h1>{title}</h1><span>{text(data["date"])} · {badge}</span></header>
<main>{"".join(sections) if sources else "이 기간에 새로 수집된 글이 없습니다."}</main>
<footer><details class="index"><summary>전체 원문 {len(sources)}편</summary>
<p>{text(data["timezone"])} · 저장 {len(sources)-feed} · 구독 {feed} · 중복 제외 {data["duplicates"]}{audit_summary}</p>
<ol>{"".join(map(index_entry, sources.values()))}</ol></details></footer></html>"""


def selftest():
  sample = json.loads((ASSETS / "news.json").read_text(encoding="utf-8"))
  sample["title"] = "<script>"
  html = render_issue(sample)
  assert "&lt;script&gt;" in html and html.count('class="audit"') == 4
  reversed_issue = render_issue(dict(sample, stories=sample["stories"][::-1]))
  assert re.findall(r"<h2>(.*?)</h2>", reversed_issue) == list(SECTIONS)
  expect_error(dict(sample, stories=[dict(sample["stories"][0], section="보안")]))
  unchecked = render_issue(dict(sample, stories=[dict(sample["stories"][2], checks=[])]))
  assert re.findall(r"<h2>(.*?)</h2>", unchecked) == ["보안"]
  assert 'class="audit"' not in unchecked and "주장별 검증" not in unchecked
  assert html.count('class="story"') == 6
  assert "새로 수집된 글이 없습니다" in render_issue(dict(sample, sources=[], stories=[], duplicates=0))
  for invalid in [dict(sample, demo=False), dict(sample, stories=sample["stories"] * 2)]:
    expect_error(invalid)
  comparison = next(story for story in sample["stories"] if story["template"] == "AG")
  expect_error(dict(sample, stories=[dict(comparison, angles="가나")]))
  expect_error(dict(sample, stories=[dict(comparison, sources=["s1", "s2", "s3", "s4"], angles=list("가나다라"))]))
  source = dict(sample["sources"][0], url="https://example.org/article")
  live = dict(sample, demo=False, sources=[source], stories=[])
  expect_error(live)
  del source["excerpt"]
  assert "개인 열람용" in render_issue(live)
  sample["stories"][0]["checks"][0]["evidence"] = []
  expect_error(sample)


def expect_error(data):
  try:
    validate(data)
  except ValueError:
    return
  raise AssertionError("invalid issue accepted")


if __name__ == "__main__":
  if sys.argv[1:] == ["--selftest"]:
    selftest()
  elif len(sys.argv) == 3:
    save(Path(sys.argv[2]), render_issue(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))))
  else:
    sys.exit("news.py INPUT.json OUTPUT.html")
