#!/bin/bash
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd);cd "$D"
PY=/opt/vrz-sandbox/.venv/bin/python
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
run(){
 local id=$1; mkdir "$id";cp -r input/pcb firmware source probe.py "$id/";cd "$id";mkdir test review cad
 bash source/check.sh >test/eda.log
 K=/opt/vrz-sandbox/tools/kicad/usr
 LD_LIBRARY_PATH=$K/lib/x86_64-linux-gnu KICAD_STOCK_DATA_HOME=$K/share/kicad "$K/bin/kicad-cli" pcb export step -f --board-only --cut-vias-in-body -o cad/bare.step pcb/Echo.kicad_pcb >test/step.log 2>&1
 echo "$id PCB exported"
 $PY -u source/mechanics.py >test/cad.log
 $PY source/pins.py >test/pins.log
 $PY source/verify.py >test/linked.log
 $PY -u probe.py >test/probe.log
 cmp cad/harness.json ../input/cad/harness.json
 $PY -c 'import csv; assert list(csv.reader(open("cad/wirelist.csv")))==list(csv.reader(open("../input/cad/wirelist.csv")))'
 bash source/negative.sh >test/neg.log
 echo "$id done";touch ok
}
run A & pid=$!;run B & pid2=$!;wait "$pid";wait "$pid2";cmp A/test/linked.json B/test/linked.json;cmp A/test/mechanics.json B/test/mechanics.json;echo HARDWARE_PASS
