#!/usr/bin/env bash
# Build the combined source distribution and wheel from committed files only.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# != 1 || "$1" != /* ]]; then
  echo "Supply an unused absolute output directory." >&2
  exit 2
fi
export LC_ALL=C TZ=UTC PYTHONDONTWRITEBYTECODE=1
umask 022
python3 -B scripts/validate-repository-naming.py --project project.yaml
python3 -B scripts/validate-manifest.py
python3 -B scripts/validate-pins.py
root=$(git rev-parse HEAD)
spec=$(git rev-parse "$root:spec")
code=$(git rev-parse "$root:code")
for leg in spec code; do
  [[ "$(git -C "$leg" rev-parse HEAD)" == "$(git rev-parse "$root:$leg")" ]]
done
version=v0.1.0-rc.1
bundle="openAgent-$version"
wheel=openagent-0.1.0rc1-py3-none-any.whl
epoch=$(git -C code show -s --format=%ct "$code")
export SOURCE_DATE_EPOCH="$epoch"
mkdir -p -- "$(dirname "$1")"
mkdir -- "$1"
out=$(realpath "$1")
work=$(mktemp -d "$out/.build.XXXXXXXX")
[[ "$work" == "$out"/.build.???????? ]]
trap 'rm -rf -- "$work"' EXIT
src="$work/$bundle"
mkdir "$src"
git archive "$root" | tar -xf - -C "$src"
for leg in spec code; do
  mkdir -p "$src/$leg"
  git -C "$leg" archive "$(git rev-parse "$root:$leg")" | tar -xf - -C "$src/$leg"
done
printf 'version %s\nassembly %s\nspec %s\ncode %s\n' "$version" "$root" "$spec" "$code" > "$src/REVISIONS"
cp "$src/REVISIONS" "$out/REVISIONS"
tar --sort=name --mtime="@$epoch" --owner=0 --group=0 --numeric-owner \
  --mode='u+rwX,go+rX,go-w' -C "$work" -cf - "$bundle" | gzip -n > "$out/$bundle.tar.gz"
cd "$src/code"
python3 - "$out" <<'PY'
import sys
import tomllib
from pathlib import Path
from importlib.metadata import version
from setuptools.build_meta import build_wheel

with Path("pyproject.toml").open("rb") as f:
    required = tomllib.load(f)["build-system"]["requires"]
if required != ["setuptools==" + version("setuptools")]:
    raise SystemExit("Use the setuptools version pinned in code/pyproject.toml")
build_wheel(sys.argv[1])
PY
cd "$out"
sha256sum "$bundle.tar.gz" "$wheel" REVISIONS > SHA256SUMS
sha256sum -c SHA256SUMS
