#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
K=/opt/vrz-sandbox/tools/kicad/usr
export LD_LIBRARY_PATH=$K/lib/x86_64-linux-gnu KICAD_STOCK_DATA_HOME=$K/share/kicad PYTHONPATH=$K/lib/python3/dist-packages HOME=$PWD/.home
k=$K/bin/kicad-cli
mkdir -p test/mutations review/DRAFT_CAM
cp -r pcb/T03.pretty pcb/fp-lib-table test/mutations/
for m in open short;do cp pcb/Echo.kicad_pro test/mutations/$m.kicad_pro;done
$k pcb export gerbers -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,F.Paste,Edge.Cuts -o review/DRAFT_CAM/ pcb/Echo.kicad_pcb >test/cam.log
$k pcb export drill -o review/DRAFT_CAM/ pcb/Echo.kicad_pcb >>test/cam.log
/usr/bin/python3 - <<'PY'
import pcbnew as p
for run in ['open','short']:
 b=p.LoadBoard('pcb/Echo.kicad_pcb');tracks=[v for v in b.GetTracks() if v.GetNetname()=='/SP_P'];assert tracks
 if run=='open':b.Remove(max(tracks,key=lambda x:x.GetLength()))
 else:
  t=p.PCB_TRACK(b);t.SetStart(p.VECTOR2I_MM(55.73,5));t.SetEnd(p.VECTOR2I_MM(58.27,5));t.SetWidth(p.FromMM(.3));t.SetLayer(p.F_Cu);t.SetNet(tracks[0].GetNet());b.Add(t)
 p.SaveBoard('test/mutations/'+run+'.kicad_pcb',b)
PY
for m in open short;do $k pcb drc --format json -o test/mutations/$m.json test/mutations/$m.kicad_pcb; done
/usr/bin/python3 - <<'PY'
import json
for n in ['open','short']:
 d=json.load(open('test/mutations/'+n+'.json'));v=d['unconnected_items']+d['violations'];k=set(x['type'] for x in v);print(n,k);assert 'unconnected_items' in k if n=='open' else 'shorting_items' in k
PY

