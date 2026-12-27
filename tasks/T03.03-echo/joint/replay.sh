#!/usr/bin/env bash
# Re-run in a new directory on the pre-provisioned Linux sandbox, leaving all evidence in place.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
PY=/opt/vrz-sandbox/.venv/bin/python
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUTF8=1
[ -x "$PY" ] && [ -x /opt/vrz-sandbox/tools/usr/bin/ngspice ] && [ -x /opt/node-v22/bin/node ] || { echo 'Use the configured Linux sandbox'; exit 2; }
cd "$src"
if [ -f manifest.sha256 ]; then sha256sum --quiet -c manifest.sha256; fi
run=$(mktemp -d "${RUN_PARENT:-/opt/vrz-sandbox}/t03-replay.XXXXXXXX")
printf 'Reproduction directory: %s\n' "$run"
cp -r input source test firmware runtime web baseline *.py *.sh "$run/"
mkdir -p "$run/evidence/panel"
# Prior baseline logs and host-built ESP32 artefacts are inputs, not a fresh target build.
cp evidence/logs/baseline/{core.log,preflight.txt,run-A.log} "$run/baseline/"
cp evidence/esp-{A.log,B.log,compare.txt} "$run/evidence/"
cp evidence/panel/panel.json "$run/evidence/panel/"
cd "$run"
sha256sum joint.py test/joint.cpp >preflight-v2.txt
bash hardware.sh >hardware.log 2>&1
bash core.sh >core.log 2>&1
"$PY" -Bu geometry.py A B >geom.log 2>&1
for id in A B; do "$PY" -Bu joint.py "$id" 8 >"run-$id.log" 2>&1; done
"$PY" -Bu joint.py B 4 sag rated remote retry control >fine.log 2>&1
mkdir repeat
g++ -O2 -std=c++17 test/joint.cpp -o repeat/joint2
for folder in evidence/jointB/*; do
  name=${folder##*/}
  repeat/joint2 "$name" <"$folder/stim.txt" >"repeat/$name.out"
done
"$PY" -B collect.py
tar xzf export.tgz evidence/hardware evidence/logs
"$PY" -Bu panel.py >panel.log 2>&1
"$PY" -B page.py
printf 'Result: %s/evidence/score.json\n' "$run"
