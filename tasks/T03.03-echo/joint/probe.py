from pathlib import Path
import json, math,hashlib
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common,BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.gp import gp_Trsf,gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
D=Path(__file__).resolve().parent
src=D.parent/'T03-Board-02/cad'
if not src.exists():src=D/'cad'
def read(f):
 r=STEPControl_Reader(); assert r.ReadFile(str(f))==IFSelect_RetDone;r.TransferRoots();return r.OneShape()
def bbox(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b,False,False);return [f(i) for p in (b.CornerMin(),b.CornerMax()) for f in (p.Coord,) for i in [1,2,3]]
def solids(s):
 e=TopExp_Explorer(s,TopAbs_SOLID)
 while e.More():yield e.Current();e.Next()
def vol(s):
 p=GProp_GProps(); BRepGProp.VolumeProperties_s(s,p);return p.Mass()
def op(f,a,b):
 t=f(a,b);assert t.IsDone();return t.Shape()
def pin(x,y,z,r,h):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()
if __name__=='__main__':
 b=read(src/'bare.step');print('bare',bbox(b),vol(b))
 asm=read(src/'Echo.step');bs=[]
 for a in solids(asm):
  t=bbox(a)
  if abs(t[3]-t[0]-102)<.01 and abs(t[4]-t[1]-54)<.01:bs.append(a);print('board',t,vol(a))

 assert len(bs)==1
 a=bs[0];tr=gp_Trsf();tr.SetTranslation(gp_Vec(19,94,65));local=BRepBuilderAPI_Transform(b,tr,True).Shape()
 axes=[(23,90),(117,90),(23,44),(117,44)] # Fixed fixture: independent of geometry detected in submitted STEP.
 eps=1e-5
 def inspect(s):
  assert BRepCheck_Analyzer(s).IsValid()
  hits=[abs(vol(op(BRepAlgoAPI_Common,s,pin(x,y,64,1.25,4)))) for x,y in axes]
  return dict(bbox=bbox(s),volume_mm3=vol(s),intersections_mm3=hits,clear=sum(i<eps for i in hits))
 def diff(s,t):return [abs(vol(op(BRepAlgoAPI_Cut,s,t))),abs(vol(op(BRepAlgoAPI_Cut,t,s)))]
 # Close first mounting hole over 1 mm. Cut equal blind pocket on clear stock away from all fixed axes.
 plug=pin(23,90,65,1.45,1);pocket=pin(30,90,65,1.45,1)
 v=op(BRepAlgoAPI_Fuse,a,plug);fault=op(BRepAlgoAPI_Cut,v,pocket)
 assert abs(vol(a)-vol(fault))<eps,(vol(a),vol(fault))
 w=STEPControl_Writer();w.Transfer(fault,STEPControl_AsIs);assert w.Write(str(D/'negative.step'))==IFSelect_RetDone
 fault=read(D/'negative.step')
 out=dict(file_sha256={f:hashlib.sha256((src/f).read_bytes()).hexdigest() for f in ('bare.step','Echo.step')},axes_mm=axes,diameter_mm=2.5,threshold_mm3=eps,bare_transformed=inspect(local),assembly_core=inspect(a),blocked_control=inspect(fault),bare_vs_core_mm3=diff(local,a),core_vs_fault_mm3=diff(a,fault))
 print(json.dumps(out,indent=1));(D/'results.json').write_text(json.dumps(out,indent=2))
 assert out['bare_transformed']['clear']==out['assembly_core']['clear']==4 and out['blocked_control']['clear']==3
 assert max(out['bare_vs_core_mm3'])<eps and abs(vol(a)-vol(fault))<eps and all(abs(m-n)<eps for m,n in zip(bbox(a),bbox(fault)))
 assert abs(out['blocked_control']['intersections_mm3'][0]-math.pi*1.25**2)<eps
