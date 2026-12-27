"""Compile frame-event bookkeeping after a logical parity input; never answer its GS read."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import frame_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=frame_adaptations(data)
start=0x11fa78 if a.variant=='original' else 0x11fa60
fixture,_=prepare(data,[dict(Name='frame_event',Start=hex(start),End=hex(0x11fba8))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
externals=''.join(f'stub 0x{pc:x}\n' for pc in [0x1141f0,0x113a10,0x10d0a0,0x101060,0x1035e0,0x119570])
if a.variant=='adapted':externals+=f'native 0x{0x11fa70:x}\n'
(a.out/'externals.txt').write_text(externals);(a.out/'patches.txt').write_text(patches)
