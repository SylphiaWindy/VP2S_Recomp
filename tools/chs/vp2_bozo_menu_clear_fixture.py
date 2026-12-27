"""Private whole-function menu physical-clear comparison inputs."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=''.join(line+'\n' for line in overlay_adaptations('mod002',data).splitlines() if line.startswith('003666f4 '))
fixture,_=prepare(data,[dict(Name='menu_clear',Start=hex(0x3665d0),End=hex(0x366744))],{})
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'stub 0x{pc:x}\n' for pc in
    (0x1225b8,0x100cb0,0x118520,0x132e40,0x1228d0,0x137460,0x122bf8,0x100be0)))
