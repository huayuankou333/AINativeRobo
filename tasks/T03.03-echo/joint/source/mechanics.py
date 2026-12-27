"""Build the T03 Rev A mechanical research prototype. x right, drawing y down, z front to back, mm."""
import cadquery as c, math,json,os,time,itertools,numpy as np
from pathlib import Path
from OCP.OSD import OSD_ThreadPool
OSD_ThreadPool.DefaultPool_s().Init(3)
os.chdir(Path(__file__).resolve().parents[1]);P=json.loads(Path('pcb/project.json').read_text());M=P['parts'];A=c.Assembly(name='ECHO');items=[];bundle=[];meshes={};checks=[]
W,H=140,110;cx,cy=70,55;X,Y,Z=19,16,65;fc=66.6;inside=51
ivory='dadbd0';case='a5b9b6';dark='172e36';metal='9ca9ae';gold='d7a15b';orange='ef7845';green='136d61';gnd='30424c'
def wp(x=0,y=0,z=0):return c.Workplane('XY',origin=(x,H-y,z))
def box(x,y,z,a,b,h,r=0):
 w=wp(x,y,z).box(a,b,h,centered=(True,True,False));return w.edges('|Z').fillet(r) if r else w
def cyl(x,y,z,r,h):return wp(x,y,z).circle(r).extrude(h)
def drill(a,xy,r,z,h):return a.cut(wp(0,0,z).pushPoints([(x,-y) for x,y in xy]).circle(r).extrude(h))
def add(name,w,color,group,category=None):
 s=w.val() if isinstance(w,c.Workplane) else w;assert s.isValid(),name
 A.add(s,name=name,color=c.Color(*[v/255 for v in bytes.fromhex(color)]));items.append((name,s,category or group));bundle.append([name,color,group]);return s
def compound(ss):return c.Compound.makeCompound([m.val() if isinstance(m,c.Workplane) else m for m in ss])
caseholes=[(10,10),(130,10),(10,100),(130,100)];mounts=[(X+m['x'],Y+m['y']) for m in M.values() if m['pkg']=='Mount'];frontfix=[(17,18),(123,18),(17,92),(123,92)];spfix=[(70+i*23.335,55+j*23.335) for i in (-1,1) for j in (-1,1)]
body=box(cx,cy,0,W,H,84,17).edges('#Z').fillet(1.3);cavity=box(cx,cy,4,132,102,47,13);body=body.cut(cavity).cut(box(cx,cy,55,133.6,103.6,31,14)).cut(cyl(cx,cy,-1,27,7));body=drill(body,spfix,1.3,-1,5.1);body=drill(body,frontfix,1.2,-.1,3.35);body=drill(body,[(76,10)],3.4,50,7)
for x,y in caseholes:body=body.union(cyl(x,y,55,4.4,29).cut(cyl(x,y,71,1.6,15)))
for x,y in mounts:body=body.union(cyl(x,y,55,3.6,10).cut(cyl(x,y,56,1.08,10)))
for x in [30,110]:body=body.union(box(x,89,55,2,20,9 if x>70 else 13,0.8))
for y in [78.1,99.9]:body=body.union(box(70,y,55,72,1.8,9,.7))
# Open-back baffle + bonded service tray. Ring is the 0.5 mm bond line, not a fastener.
front=body.intersect(box(cx,cy,-1,160,130,51.5));tray=body.intersect(box(cx,cy,51,160,130,35))
join=box(cx,cy,50.5,139.4,109.4,.5,16.7).cut(box(cx,cy,50,132.6,102.6,2,13.3))
add('baffle_tub',front,case,'shell');add('bond_line',join,dark,'joint');add('electronics_tray',tray,case,'tray');print('body ok',flush=True)
ring=box(cx,cy,-10.4,139.6,109.6,10.4,16.8).cut(box(cx,cy,-11,131.6,101.6,13,13));ring=ring.edges('<Z').fillet(.8);add('front_bezel',ring,dark,'grill');grill=box(cx,cy,-12,138.6,108.6,1.6,16.5).edges('<Z').fillet(.5)
pts=[]
for j in range(-11,12):
 for i in range(-16,17):
  x=i*3.65+(j%2)*1.825;y=j*3.16
  if math.hypot(x,y)<35.5:pts.append((cx+x,cy+y))
grill=drill(grill,pts,1.28,-13,3);grill=drill(grill,frontfix,1.65,-13,3);add('perforated_face',grill,ivory,'grill');print('grill',len(pts),flush=True)
for j,(x,y) in enumerate(frontfix):
 add('grill_spacer%d'%j,cyl(x,y,-10.4,3.1,10.4).cut(cyl(x,y,-11,1.6,12)),case,'grill');add('grill_bolt%d'%j,cyl(x,y,-12.9,2.7,.9).union(cyl(x,y,-12,1.16,14.5)),metal,'grill')
for rr,co in [(39,gold),(40.1,dark)]:add('accent'+str(rr),wp(cx,cy,-12.24).circle(rr).circle(rr-.65).extrude(.24),co,'grill')
for i in range(4):add('mark'+str(i),box(118+i*2.4,81,-12.36,1.15,[4,7,10,5][i],.36,.55),orange if i==2 else dark,'grill')
fl=box(cx,cy,-4.5,64,64,4.1,6).cut(cyl(cx,cy,-5,23,7));add('driver_flange',drill(fl,spfix,2.1,-5,6),gnd,'driver');add('foam_seal',drill(box(cx,cy,-.4,64,64,.4,6).cut(cyl(cx,cy,-1,27,2)),spfix,2.1,-1,3),dark,'driver')
for i,(x,y) in enumerate(spfix):add('speaker_bolt'+str(i),cyl(x,y,-5.9,2.75,1.4).union(cyl(x,y,-4.5,1.23,8)),metal,'driver')
# Approximate speaker basket, diaphragm and motor within the nominal envelope.
def lathe(coords):return c.Workplane('XZ',origin=(cx,H-cy,0)).polyline(coords).close().revolve(360,(0,0),(0,1))
basket=lathe([(26,-.4),(26,5),(18,21),(18,23),(15,23),(15,20),(24,4),(24,-.4)])
for n in range(4):basket=basket.cut(box(cx,cy-20,6,19,16,12,1).rotate((cx,H-cy,0),(cx,H-cy,1),45+90*n))
add('basket',basket,gnd,'driver');motor=cyl(cx,cy,23,19,20).edges('%Circle').fillet(1.2);add('motor',motor,metal,'driver');add('cone',lathe([(23,-4.3),(22,-5.3),(20,-5.5),(18,-3.8),(8,4),(0,2),(0,3),(8,5),(18,-3),(20,-4.6),(22,-4.6),(23,-3.6)]),dark,'driver');add('dust_cap',lathe([(0,-3.2),(3,-2.8),(6,-1.4),(8,1),(8,3.95),(0,1.94)]),'405664','driver')
for k,x in enumerate([74.73,77.27]):add('lug'+str(k),box(x,34,25,1.9,2,6,.3),gold,'driver')
add('terminal_support',box(76,37,27,6,4,3,.2).cut(motor),gnd,'driver')
seal=cyl(76,10,51,3.35,4);seal=drill(seal,[(74.73,10),(77.27,10)],.84,50,6);add('grommet',seal,dark,'tray')
# Imported KiCad body, including NPTH, PTH and via drills, not a rectangular substitute.
board=c.importers.importStep('cad/bare.step').val();bb=board.BoundingBox();assert abs(bb.xlen-102)<.01 and abs(bb.ylen-54)<.01
add('KiCad_core',board.translate((X,H-Y,Z)),green,'pcb');pads=[];drillpoints=[];lead=[];top=[]
for ref,p in M.items():
 if ref.startswith('H'):continue
 x=X+p['x'];y=Y+p['y'];a,b,h=p['body'];c0=dark
 for q in p['pads']:
  u,v=X+q['x'],Y+q['y'];d=q['drill'];w=box(u,v,66.52,q['w'],q['h'],.08) if not d else wp(u,v,66.52).circle(q['w']/2).circle(d/2).extrude(.08)
  pads.append(w)
  if d and ref.startswith('SW'):lead.append(cyl(u,v,63.5,.34,3.1))
 if ref=='U1':
  add('radio_pcb',box(x,y+6.56,fc,18,25.5,.85),'1c363b','pcb');add('radio_shield',box(x,y+9.7,fc+.85,15.8,17,2.35,.55),metal,'pcb')
  for i in range(7):add('antenna%d'%i,box(x-6+i*2,y-3,fc+.85,.48,3.9,.04),gold,'pcb')
  for i in range(6):add('meander%d'%i,box(x-5+i*2,y-3+(-1)**i*1.7,fc+.85,1.52,.5,.04),gold,'pcb')
 elif ref.startswith('SW'):
  add(ref,box(x,y,fc,6,6,3.45,.5),metal,'pcb');add('switch_'+ref,cyl(x,y,fc+3.45,1.75,1.55),dark,'pcb')
 elif ref.startswith('J'):continue
 else:
  if ref[0]=='C':c0='b49a72'
  if ref in ('D1','D2'):c0=orange if ref=='D1' else '68d8bb'
  add(ref,box(x,y,fc,a,b,h,.07),c0,'pcb')
  if ref[0] in 'CR':
   for i in [-1,1]:top.append(box(x+i*(a/2-.16),y,fc+h,.32,b,.035))
add('contacts',compound(pads),gold,'pcb','finish');add('tails',compound(lead),metal,'pcb','finish');add('terminals',compound(top),metal,'pcb','finish')
for lay in (0,1):
 tracks=[]
 for n,z,x,y,u,v,w in P['segments']:
  if z!=lay:continue
  xm=X+(x+u)/20;ym=Y+(y+v)/20;zz=66.52 if not lay else 64.96;t=box(xm,ym,zz,math.hypot(u-x,v-y)/10,w,.032);tracks.append(t.rotate((xm,H-ym,0),(xm,H-ym,1),math.degrees(math.atan2(y-v,u-x))))
 add('trace'+str(lay),compound(tracks),'398e78','pcb','finish')
for j,(x,y) in enumerate(mounts):add('board_fix%d'%j,cyl(x,y,66.60,2.5,1.5).union(cyl(x,y,59,1.04,7.60)),metal,'pcb')
# one protected cylindrical pack with pads and strain relief
add('cell',c.Workplane('YZ',origin=(34,H-89,67)).circle(9.65).extrude(72).edges('%Circle').fillet(.8),'408b9c','pack');add('cell_pad',box(70,89,55,68,11,2.04,1),dark,'pack');add('cell_retainer',box(70,89,76.96,71,10,7.04,1),dark,'lid')
for j,x in enumerate([44,96]):add('cell_band%d'%j,c.Workplane('YZ',origin=(x,H-89,67)).circle(9.94).circle(9.66).extrude(3),dark,'pack')
cover=box(cx,cy,84,139.6,109.6,4,16.8).edges('>Z').fillet(1);cover=drill(cover,caseholes,1.85,83,6);cover=drill(cover,caseholes,3.25,86,4)
for i,(x,y) in enumerate(caseholes):add('case_fix%d'%i,cyl(x,y,86,3,1.6).union(cyl(x,y,73,1.53,13)),dark,'lid')
for i in range(1,4):
 p=M['SW'+str(i)];x=X+p['x'];y=Y+p['y'];cover=cover.cut(cyl(x,y,83,6.35,7));plunger=cyl(x,y,71.85,1.7,11.15).union(cyl(x,y,83,7.3,1)).union(cyl(x,y,84,6,5.3));add('button%d'%i,plunger,orange if i==2 else dark,'lid')
 if i==2:add('play',wp(x,y,89.3).polyline([(-1.4,-2.3),(2.3,0),(-1.4,2.3)]).close().extrude(.22),ivory,'lid')
 else:add('mark_key%d'%i,box(x,y,89.3,5,.75,.22) if i==1 else box(x,y,89.3,5,.75,.22).union(box(x,y,89.3,.75,5,.22)),ivory,'lid')
for r0 in ['D1','D2']:
 m=M[r0];x=X+m['x'];y=Y+m['y'];cover=cover.cut(cyl(x,y,83,1.6,6));add('lightpipe'+r0,cyl(x,y,68,1.45,20.1),orange if r0=='D1' else '5dd5b2','lid')
cover=cover.cut(box(124,40,83,11.5,5.6,7,2.4));add('rear_cover',cover,ivory,'lid');add('usb_bushing',box(124,40,78,14,8,6,2).union(box(124,40,84,11,5.1,4,2)).cut(box(124,40,79,9.2,3.6,10,1.72)),metal,'io');add('usb_tongue',box(124,40,79,6.7,.78,7,.28),dark,'io')
# Retaining ledge around the USB bezel, bonded to the rear cover.
add('port_collar',box(124,40,77,16,10,7,2.8).cut(box(124,40,77.85,14.3,8.3,7,2.1)).cut(box(124,40,76.5,10,3.8,3,1.7)),dark,'lid')
for i,x in enumerate([30,110]):
 add('skid%d'%i,box(x,111.1,12,21,2.2,38,.95),dark,'shell');add('heel%d'%i,box(x,111.1,52,21,2.2,20,.95),dark,'tray')
print('mechanical ok',flush=True)
# Cubic B-spline paths anchored at actual plated holes. Wires modeled individually.
harness=[]
def cable(ref,i,points,rad,color):
 pin=M[ref]['pads'][i];start=(X+pin['x'],Y+pin['y'],67.3);pts=[start]+points;v=[c.Vector(x,H-y,z) for x,y,z in pts];edge=c.Edge.makeSpline(v,parameters=list(np.cumsum([0]+[(b-a).Length for a,b in zip(v,v[1:])])),scale=False,tangents=[c.Vector(0,0,1), {'J3':c.Vector(0,0,-1),'J2':c.Vector(-1,0,0),'J1':c.Vector(0,0,1)}[ref]]);wire=c.Wire.assembleEdges([edge]);tube=wp(*start).circle(rad).sweep(wire,isFrenet=True);name=ref+'_'+pin['net'];add(name,tube,color,'wires');add(name+'_strip',cyl(start[0],start[1],64.25,.285,3.05),gold,'wires');harness.append(dict(id=name,pad=i+1,radius=rad,waypoints=pts,curve_mm=round(edge.Length(),3),cut_mm=math.ceil(edge.Length()+15.05),min_curve_radius_mm=round(1/max(edge.curvatureAt(t) for t in np.linspace(0,1,120)),2)))
for i,x in enumerate([74.73,77.27]):cable('J3',i,[(x,19,73),(x,14,74),(x,10,69),(x,10,60),(x,10,53),(x,10.3,48),(x,13,40),(x,26,38),(x,32,36),(x,34,31)],.64,['23323c','e7793e'][i])
for i,col in enumerate(['d45237','e4b54d','182d39']):cable('J2',i,[(105.06+i*2.54,65,72),(106.46+i*2.54,70,73.6),(112.3+i*2,80,70.5),(111+i*1.55,85+i*2,67.6),(106,87+i*2,67)],.59,col)
for i,col in enumerate(['d44b3c','75b4e7','e6ca70','263d4b']):cable('J1',i,[(108.19+i*2.54,26.3,71.2),(111.19+i*2.54,30,72.4),(117+i*2,36,72.6),(121+i*2,40,78)],.49,col)
assert all(w['min_curve_radius_mm']>=6*w['radius'] for w in harness),harness
Path('cad/harness.json').write_text(json.dumps(harness,indent=2));print('harness ok',flush=True)
# Broad phase bounding boxes + OCCT common volumes, not bounding-box-only checks.
bb=[s.BoundingBox() for _,s,_ in items];collisions=[];tested=0
for i,j in itertools.combinations(range(len(items)),2):
 a,s,g=items[i];b,t,h=items[j]
 if 'finish' in [g,h]:continue
 u,v=bb[i],bb[j]
 if any(min(getattr(u,k+'max'),getattr(v,k+'max'))-max(getattr(u,k+'min'),getattr(v,k+'min'))<.0001 for k in 'xyz'):continue
 vol=s.intersect(t).Volume();tested+=1
 if vol>.0001:collisions.append([a,b,round(vol,5)])
report=dict(valid=len(items),booleans=tested,overlap_mm3=collisions,excluded=['finish: copper, metallization, switch leads'],grille_holes=len(pts),open_mm2=len(pts)*math.pi*1.28**2,air_before_driver_L=cavity.val().Volume()/1e6,button_gap=.25,pcb_mounts=mounts)
shapes={k:s for k,s,g in items};bounds={k:s.BoundingBox() for k,s,g in items}
# Conservative plane stops: all grille holes ignored. This checks clearance, not a flexible surround.
rest=bounds['cone'].zmin-bounds['perforated_face'].zmax
strokes=[]
for j in range(1,4):
 k='button'+str(j); sw='switch_SW'+str(j);gap=bounds[k].zmin-bounds[sw].zmax;assert abs(gap-.25)<.001
 for d in [0,.125,.25,.375,.5]:
  moving=shapes[k].translate((0,0,-d));assert moving.intersect(shapes['rear_cover']).Volume()<1e-5
  assert moving.intersect(shapes[sw].translate((0,0,-max(0,d-gap)))).Volume()<1e-5
 strokes.append(dict(key=k,gap_mm=round(gap,4),assumed_throw_mm=.25,samples=5))
report.update(grille_rest_mm=round(rest,4),margin_after_3p5mm_mm=round(rest-3.5,4),buttons=strokes,overall_mm=[round(max(getattr(b,axis+'max') for b in bb)-min(getattr(b,axis+'min') for b in bb),3) for axis in 'xyz'])
assert rest>4.5
Path('test/mechanics.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
A.save('cad/Echo.step');print('STEP saved',flush=True)
for i,(name,s,g) in enumerate(items):
 vs,fs=s.tessellate(.11,.23);meshes['v'+str(i)]=np.array([v.toTuple() for v in vs],np.float32);meshes['f'+str(i)]=np.array(fs,np.int32)
np.savez_compressed('cad/mesh.npz',**meshes);Path('cad/mesh.json').write_text(json.dumps(bundle));print('done')
