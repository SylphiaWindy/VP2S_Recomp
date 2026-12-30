"""Compile the scalar mode-3 particle producer and explicit point publications."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=['original','adapted'],required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations,PARTICLE_PUBLICATION_SITES
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='particle_producer',Start=hex(0x22e550),End=hex(0x22efd4))],{})
sites=[f'native 0x{pc:x}\n' for pc in PARTICLE_PUBLICATION_SITES]
_,segments,_=elf_parts(fixture)
for pc in range(0x22e550,0x22efd4,4):
    s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4]);word=int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e) and pc not in PARTICLE_PUBLICATION_SITES:sites.append(f'native 0x{pc:x}\n')
sites += [f'stub 0x{pc:x}\n' for pc in (0x2a1130,0x137c90,0x137cf8,*range(0x172000,0x1720b0,0x10))]
patches=''.join(row+'\n' for row in patches.splitlines() if int(row.split()[0],16) in (0x22ed50,0x22ef48))
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(sites));(a.out/'patches.txt').write_text(patches)
