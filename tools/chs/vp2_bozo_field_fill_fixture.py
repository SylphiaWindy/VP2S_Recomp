"""Original CPU buffer lifetime around a retired physical graphics-memory fill."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=''.join(line+'\n' for line in overlay_adaptations('mod003',data).splitlines() if 0x3dae40<=int(line.split()[0],16)<0x3d57ec)
fixture,_=prepare(data,[dict(Name='field_buffer_fill',Start=hex(0x3dae40),End=hex(0x3dafbc))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'stub 0x{pc:x}\n' for pc in (0x1224a8, 0x122ae8, 0x100cb0, 0x1184d0, 0x132d30, 0x1227c0, 0x137360, 0x2b8e90, 0x100be0)))
