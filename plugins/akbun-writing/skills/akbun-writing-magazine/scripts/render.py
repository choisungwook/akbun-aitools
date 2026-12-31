import base64
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def render() -> str:
  data = json.loads((ASSETS / "templates.json").read_text(encoding="utf-8"))
  for photo in data["photos"].values():
    path = (ASSETS / photo["src"]).resolve()
    if not path.is_relative_to((ASSETS / "photos").resolve()) or path.suffix != ".jpg":
      raise ValueError(path)
    photo["src"] = "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
  payload = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
  return (ASSETS / "templates.html").read_text(encoding="utf-8").replace("<!--DATA-->", payload)


def save(path: Path, html: str) -> None:
  with path.open("x", encoding="utf-8") as output:
    output.write(html)


def selftest() -> None:
  html = render()
  payload = html.split('id="data">')[1].split("</script>")[0]
  data = json.loads(payload)
  assert set(data["templates"]) == set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") | {"AA", "AB", "AC", "AD"}
  for layout in data["templates"].values():
    assert layout["title"] or layout["caption"]
    for rect in layout["media"]:
      assert data["photos"][rect["sample"]]["src"].startswith("data:image/jpeg;base64,/9j/")
      assert 0 <= rect["x"] < rect["x"] + rect["width"] <= 100
      assert 0 <= rect["y"] < rect["y"] + rect["height"] <= 100
    for block in (layout["title"], layout["body"]):
      if block:
        assert block["sample"] and 0 <= block["x"] < block["x"] + block["width"] <= 100
  with TemporaryDirectory() as folder:
    output = Path(folder) / "preview.html"
    save(output, html)
    try:
      save(output, "replacement")
    except FileExistsError:
      assert output.read_text(encoding="utf-8") == html
    else:
      raise AssertionError("Existing file replaced")
  print("30 templates OK, existing file preserved")


if __name__ == "__main__":
  if sys.argv[1:] == ["--selftest"]:
    selftest()
  elif len(sys.argv) == 2:
    save(Path(sys.argv[1]), render())
  else:
    raise SystemExit("uv run --no-project scripts/render.py OUTPUT.html")
