#!/usr/bin/env bash
# Build the character from the scripts: ./build.sh [--draft]
# Needs Python 3.13. Draws every picture anew: a few minutes for a draft, about 20 at full size on 4 cores.
set -eu
cd "$(dirname "${BASH_SOURCE[0]}")"
size=--full; [[ ${1:-} != --draft ]] || size=
[[ -x .venv/bin/python ]] || python3 -m venv .venv
.venv/bin/python -m pip install -q -r requirements.txt
rm -rf build/frames build/module && mkdir -p build
parts=${PARTS:-$(getconf _NPROCESSORS_ONLN)}
jobs=()
for ((i = 0; i < parts; i++)); do
    .venv/bin/python render/make_zap.py build/frames $size --part "$i/$parts" >"build/part-$i.log" 2>&1 &
    jobs+=($!)
done
for job in "${jobs[@]}"; do wait "$job" || { tail -20 build/part-*.log; exit 1; }; done
.venv/bin/python render/pack_zap.py build/frames build/module
mode=$(.venv/bin/python -c 'import json; print(json.load(open("module/character.json"))["mode"])')
.venv/bin/python render/pack.py build/module "build/$mode.character"
