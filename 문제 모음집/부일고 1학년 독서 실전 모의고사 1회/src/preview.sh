#!/bin/bash
# 미리보기: ./preview.sh 출력폴더 조각.py …  → 출력폴더/미리보기 (문제).pdf, (정답 및 해설).pdf
set -e
H="$(cd "$(dirname "$0")" && pwd)"; O="$1"; shift
mkdir -p "$O/data"
python3 "$H/data/build.py" --out "$O/data" "$@"
DATA="$O/data/qb.json" NODE_PATH=/opt/node22/lib/node_modules OUTDIR="$O" python3 "$H/make.py"
