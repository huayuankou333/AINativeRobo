#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
K=/opt/vrz-sandbox/tools/kicad/usr
export LD_LIBRARY_PATH=$K/lib/x86_64-linux-gnu KICAD_STOCK_DATA_HOME=$K/share/kicad PYTHONPATH=$K/lib/python3/dist-packages HOME=$PWD/.home
mkdir -p test review "$HOME"
k=$K/bin/kicad-cli
$k version
/usr/bin/python3 - <<'PY'
import pcbnew as p
b=p.LoadBoard('pcb/Echo.kicad_pcb');p.ZONE_FILLER(b).Fill(b.Zones());print('layers, footprints, tracks/vias:',b.GetCopperLayerCount(),len(b.GetFootprints()),len(b.GetTracks()));p.SaveBoard('pcb/Echo.kicad_pcb',b)
PY
$k sch erc --format json -o test/erc.json pcb/Echo.kicad_sch
$k sch export netlist --format kicadxml -o test/design.xml pcb/Echo.kicad_sch
$k pcb drc --schematic-parity --format json -o test/drc.json pcb/Echo.kicad_pcb
/usr/bin/python3 - <<'PY'
import json,collections
for f in ['erc','drc']:
 d=json.load(open('test/'+f+'.json'));v=sum([s['violations'] for s in d['sheets']],[]) if f=='erc' else d['violations']+d['unconnected_items']+d.get('schematic_parity',[]);print(f,collections.Counter((z['type'],z['severity']) for z in v));print(*(str(z)[:350] for z in [x for x in v if x['severity']=='error'][:4]),sep='\n')
PY
$k sch export pdf -o review/schematic.pdf pcb/Echo.kicad_sch
$k pcb export pdf --layers F.Cu,B.Cu,Edge.Cuts,F.Silkscreen -o review/layout.pdf pcb/Echo.kicad_pcb
for l in F.Cu In1.Cu In2.Cu B.Cu;do
 $k pcb export pdf --layers "$l,Edge.Cuts" -o "review/$l.pdf" pcb/Echo.kicad_pcb
done
