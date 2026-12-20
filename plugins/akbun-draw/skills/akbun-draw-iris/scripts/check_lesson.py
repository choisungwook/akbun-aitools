"""Exercise the export contract and the standalone PostgreSQL example offline."""

import argparse
import subprocess
from pathlib import Path


def main() -> None:
  parser = argparse.ArgumentParser()
  parser.add_argument("--selftest", action="store_true", required=True)
  parser.parse_args()
  scripts = Path(__file__).parent
  sample = scripts.parent / "examples/postgres/scripts/test_iris.mjs"
  subprocess.run(["node", "--test", str(scripts / "test_recording.mjs"), str(sample)], check=True)


if __name__ == "__main__":
  main()
