#!/usr/bin/env bash
# Builds one ZIP per skill for upload to claude.ai, in dist/.
# Each ZIP holds the skill folder at its root (claude.ai help article 12512198).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/check_skills.py
rm -rf dist && mkdir -p dist
cd skills
for dir in */; do
  name="${dir%/}"
  python3 -c 'import shutil, sys; shutil.make_archive(sys.argv[1], "zip", ".", sys.argv[2])' "../dist/${name}" "$name"
  echo "dist/${name}.zip"
done
