"""Run the offline timeline and PostgreSQL contracts from the repository check."""

import argparse
import subprocess
from pathlib import Path


def main() -> None:
  parser = argparse.ArgumentParser()
  parser.add_argument("--selftest", action="store_true", required=True)
  parser.parse_args()
  target = Path(__file__).with_name("test_iris.mjs")
  subprocess.run(["node", "--test", str(target)], check=True)


if __name__ == "__main__":
  main()
