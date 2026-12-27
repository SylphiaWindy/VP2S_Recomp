"""Compile source-target composition without any device or transfer consumer."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import composition_adaptations,composition_sites
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=composition_adaptations(data)
fixture,_=prepare(data,[dict(Name='frame_composition',Start=hex(0x114500),End=hex(0x114d80))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text((composition_sites() if a.variant=='adapted' else 'native 0x114a64\nnative 0x114a70\n')+
    ''.join(f'stub 0x{pc:x}\n' for pc in (0x1010e0, 0x11f4c0, 0x10d0a0, 0x113170, 0x114d80, 0x122050, 0x1223c0, 0x122ca8, 0x122f10, 0x137360)))
