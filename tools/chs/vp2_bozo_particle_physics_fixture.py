"""Compile the original scalar particle physics and feedback owner."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=['original','adapted'],required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod003',data)
fixture,_=prepare(data,[dict(Name='particle_physics',Start=hex(0x410080),End=hex(0x41084c)),dict(Name='particle_callback',Start=hex(0x415e10),End=hex(0x415f94))],{})
_,segments,_=elf_parts(fixture);sites=[f'native 0x{0x410810:x}\n']
for pc in (*range(0x410080,0x41084c,4),*range(0x415e10,0x415f94,4)):
    s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4]);word=int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
sites+=[f'stub 0x{0x2261b0:x}\n',f'stub 0x{0x415fa0:x}\n']
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(sites))
