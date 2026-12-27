"""Compile the object-update owner, observing only unused counter writes."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='object_updates',Start=hex(0x2bede0),End=hex(0x2bef9c))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if 0x2bedf4<=int(line.split()[0],16)<=0x2bee04))
(a.out/'externals.txt').write_text((''.join(f'native 0x{pc:x}\n' for pc in range(0x2bedf4,0x2bee08,4)) if a.variant=='original' else '')+
    ''.join(f'stub 0x{pc:x}\n' for pc in (0x2bf050, 0x100af0, 0x2bf1a0, 0x2befa0, 0x100be0, 0x170000)))
