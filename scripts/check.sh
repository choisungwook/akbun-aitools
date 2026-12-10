#!/bin/bash
# 저장소 검사 진입점. pyproject.toml·uv.lock에 고정한 도구로 scripts/check.py를 돌린다.
# 샌드박스에서는 홈 디렉터리에 쓸 수 없으므로 uv 캐시를 저장소 안(.cache/uv)으로 옮긴다.
set -euo pipefail
cd "$(dirname "$0")/.."

if ! command -v uv >/dev/null; then
  echo "uv가 없다. https://docs.astral.sh/uv/ 를 설치한 뒤 다시 실행한다." >&2
  exit 127
fi

cache="${UV_CACHE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/uv}"
if ! mkdir -p "$cache" 2>/dev/null || ! [ -w "$cache" ]; then
  export UV_CACHE_DIR="$PWD/.cache/uv"
fi

# 처음 한 번은 PyPI(pypi.org, files.pythonhosted.org)에서 받는다. 그 뒤로는 네트워크 없이 돈다.
if ! uv sync --locked --quiet 2>/dev/null && ! uv sync --locked --offline --quiet; then
  echo "검사 도구를 설치하지 못했다. 네트워크에서 pypi.org와 files.pythonhosted.org를 허용하고 'uv sync --locked'를 한 번 실행한다." >&2
  exit 127
fi
exec .venv/bin/python scripts/check.py "$@"
