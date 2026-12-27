"""Compile the display selector's original CPU flow with write-only observation.

The reference observes nominated stores without executing any GS access or
providing register/status values. Native code retires only those stores.
"""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import display_adaptations,startup_clear_adaptations,DISPLAY_STORES
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=display_adaptations(data)+startup_clear_adaptations(data)
fixture,_=prepare(data,[dict(Name='display_selection',Start=hex(0x1141f0),End=hex(0x1144f4)),
                       dict(Name='startup_clear',Start=hex(0x100694),End=hex(0x100744))],{})
externals=''.join(f'stub 0x{pc:x}\n' for pc in (0x10d0a0,0x1129f0,0x113170,0x114d80,0x122050,
    0x100af0,0x132d30,0x1227c0,0x137360,0x122ae8,0x1010e0,0x11f3d0,0x100b30))
if a.variant=='original':externals+=''.join(f'native 0x{pc:x}\n' for pc in DISPLAY_STORES)
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(externals);(a.out/'patches.txt').write_text(patches)
