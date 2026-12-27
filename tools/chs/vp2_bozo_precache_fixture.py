"""Compile the complete bounded animation-precache owner, without raster pacing."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=overlay_adaptations('mod003',data)
fixture,_=prepare(data,[dict(Name='animation_precache',Start=hex(0x426460),End=hex(0x426884))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(f'stub 0x{pc:x}\n' for pc in (0x2a8340, 0x21e6b0, 0x22ced0, 0x3f3570, 0x2bec70, 0x170000, 0x170010, 0x170020, 0x170030)))
selected={'00426698','004266a0','004266a4'}
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if line.split()[0] in selected))
