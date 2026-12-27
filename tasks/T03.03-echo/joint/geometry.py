from pathlib import Path
import os, math, sys, json, csv
import cadquery as cq,numpy as np
from OCP.OSD import OSD_ThreadPool
OSD_ThreadPool.DefaultPool_s().Init(3)
D=Path(__file__).resolve().parent;os.chdir(D)
def inspect(folder):
 from probe import read,solids,bbox
 a=folder/'cad';s=read(a/'Echo.step');parts=list(solids(s));bb=[bbox(p) for p in parts];ids=json.loads((a/'mesh.json').read_text());names=[p[0] for p in ids]
 needed={'cell','cell_retainer','cell_pad','cone','motor','basket','driver_flange','rear_cover','baffle_tub','perforated_face','usb_bushing','usb_tongue','KiCad_core','D1','D2','lightpipeD2','button1','button2','button3','switch_SW1','switch_SW2','switch_SW3','radio_pcb','U2','U3','U4','grommet'}
 assert not needed-set(names),needed-set(names)
 def find(dx,dy,z0,z1):
  r=[p for p,b in zip(parts,bb) if max(abs(b[3]-b[0]-dx),abs(b[4]-b[1]-dy),abs(b[2]-z0),abs(b[5]-z1))<.002];assert len(r)==1,(dx,dy,z0,z1,len(r));return cq.Shape.cast(r[0])
 cover=find(139.6,109.6,84,88);grill=find(138.6,108.6,-12,-10.4)
 def probe(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,(x,y,z))
 # Direct STEP membership tests, not counts from the renderer or generator.
 axes=[(51,52,6.0),(70,52,6.0),(89,52,6.0),(35,54,1.45),(109,57,1.45)]
 clear=[cover.intersect(probe(x,y,83,r,7)).Volume() for x,y,r in axes];assert max(clear)<1e-5
 port=cq.Workplane('XY').box(10.8,5.0,7).edges('|Z').fillet(2.3).val().translate((124,70,86));v=abs(cover.intersect(port).Volume());assert v<1e-5
 holes=[(70+3.65*i+(j%2)*1.825,55+j*3.16) for j in range(-11,12) for i in range(-16,17) if math.hypot(i*3.65+(j%2)*1.825,j*3.16)<35.5]
 # Test center rays at three axial depths through all grill cells, plus cylindrical probes at each extreme.
 assert len(holes)==349
 from OCP.BRepClass3d import BRepClass3d_SolidClassifier
 from OCP.gp import gp_Pnt
 from OCP.TopAbs import TopAbs_OUT
 classifier=BRepClass3d_SolidClassifier(grill.wrapped)
 for x,y in holes:
  for z in [-11.8,-11.2,-10.6]:
   classifier.Perform(gp_Pnt(x,y,z),1e-6);assert classifier.State()==TopAbs_OUT
 for x,y in [min(holes),max(holes),min(holes,key=lambda p:p[1]),max(holes,key=lambda p:p[1])]:assert grill.intersect(probe(x,y,-13,1.2,3)).Volume()<1e-5
 wires=json.loads((D/'input/cad/harness.json').read_bytes());rows=list(csv.DictReader(open(D/'input/cad/wirelist.csv')));checks=[]
 for w,row in zip(wires,rows):
  group=w['id'][:2];ps=[cq.Vector(x,110-y,z) for x,y,z in w['waypoints']];points=list(np.cumsum([0]+[(b-a).Length for a,b in zip(ps,ps[1:])]))
  edge=cq.Edge.makeSpline(ps,parameters=points,scale=False,tangents=[cq.Vector(0,0,1),{'J3':cq.Vector(0,0,-1),'J2':cq.Vector(-1,0,0),'J1':cq.Vector(0,0,1)}[group]])
  assert abs(edge.Length()-float(row['path_mm']))<.00051 and math.ceil(edge.Length()+15.05)==int(row['cut_allowance_included_mm'])
  r=float(row['outside_diameter_mm'])/2;shape=cq.Workplane('XY',origin=ps[0]).circle(r).sweep(cq.Wire.assembleEdges([edge]),isFrenet=True).val();assert shape.isValid();b=shape.BoundingBox();coords=[getattr(b,k) for k in ['xmin','ymin','zmin','xmax','ymax','zmax']];dist=min(max(abs(x-y) for x,y in zip(coords,other)) for other in bb)
  rad=1/max(edge.curvatureAt(t) for t in np.linspace(0,1,1200));checks.append(dict(id=w['id'],cut_mm=int(row['cut_allowance_included_mm']),min_radius_mm=rad,margin_3OD_mm=rad-6*r,step_bounds_delta_mm=dist))
 assert len(checks)==9
 result=dict(solids=len(parts),objects=len(names),functional=sorted(needed),key_and_LED_window_intrusion_mm3=clear,USB_window_intrusion_mm3=v,grille_sampled=len(holes),wires=checks)
 (folder/'test/geometry.json').write_text(json.dumps(result,indent=2));print(folder,len(parts),min(x['margin_3OD_mm'] for x in checks),max(x['step_bounds_delta_mm'] for x in checks),flush=True)
for target in sys.argv[1:]: inspect(Path(target))

