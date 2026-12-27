from pathlib import Path
import subprocess as sp,sys,os
D=Path(__file__).resolve().parent;os.chdir(D)
zig=[str(D.parents[1]/'work/t03env/Scripts/python.exe'),'-m','ziglang']
if not Path(zig[0]).exists():zig=[sys.executable,'-m','ziglang']
def build(out='runtime/echo.wasm',src='runtime/bridge.cpp'):
 sp.run(zig+['c++','-target','wasm32-freestanding','-std=c++17','-fno-exceptions','-fno-rtti','-fno-stack-protector','-nostdlib','-fno-builtin','-Oz','-Wl,--no-entry','-Wl,--export-memory',*['-Wl,--export='+f for f in 'tick reset readout sample block process'.split()],src,'-o',out],check=True)
if __name__=='__main__':build()
