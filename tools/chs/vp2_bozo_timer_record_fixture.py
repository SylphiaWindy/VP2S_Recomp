"""Compile only the original timer record algorithm, with no hardware prefix."""
import argparse
from pathlib import Path
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('source',type=Path);ap.add_argument('out',type=Path)
ap.add_argument('--build',type=Path,required=True)
ap.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=ap.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import bindings
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();bindings(data)
rows=[dict(Name=name,Start=hex(lo),End=hex(hi)) for name,lo,hi in [
    ('record_transition',0x142130,0x1421f8),
    ('record_insert',0x141f90,0x142014),('record_unlink',0x142018,0x142050)]]
fixture,_=prepare(data,rows,{})
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(f'stub 0x{0x1420b0:x}\nstub 0x{0x1421f8:x}\nstub 0x{0x154f00:x}\n')
