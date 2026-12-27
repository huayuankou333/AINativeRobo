#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH=/opt/node-v22/bin:$PATH
mkdir -p evidence
node --version; g++ -std=c++17 -O2 -DNATIVE runtime/bridge.cpp -o runtime/host
NATIVE="$PWD/runtime/host" OUT=evidence/core node test/grade.cjs
node test/probes.cjs
/opt/vrz-sandbox/.venv/bin/python test/regression.py
g++ -std=c++17 -O2 test/joint.cpp -o test/joint
sha256sum firmware/src/* test/*.cpp runtime/echo.wasm test/grade.cjs >evidence/versions.txt
g++ -std=c++17 -O2 test/feedback.cpp -o test/feedback
test/feedback >evidence/feedback.csv
