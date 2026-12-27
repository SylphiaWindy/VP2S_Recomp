"""Compile object-transform CPU flow with native/independent numeric records."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
rows=[dict(Name='world_transform',Start=hex(0x248ec0),End=hex(0x24916c)),dict(Name='rigid_inverse',Start=hex(0x216d40),End=hex(0x216e4c))]
rows.extend([dict(Name='frame_builder',Start=hex(0x213a50),End=hex(0x213d9c)),dict(Name='sine_cosine',Start=hex(0x213ed0),End=hex(0x213ff4)),dict(Name='coefficients',Start=hex(0x35dc90),End=hex(0x35de90))])
rows.append(dict(Name='matrix_angles',Start=hex(0x216860),End=hex(0x216960)))
rows.append(dict(Name='camera_frustum',Start=hex(0x207c70),End=hex(0x2080c8)))
rows.append(dict(Name='camera_distance',Start=hex(0x208260),End=hex(0x208370)))
rows.append(dict(Name='light_colour_product_tail',Start=hex(0x20f7f0),End=hex(0x20f838)))
rows.extend([dict(Name='camera_builder',Start=hex(0x208bd0),End=hex(0x2090d8)),dict(Name='transpose',Start=hex(0x216960),End=hex(0x2169d0)),dict(Name='guard_projection',Start=hex(0x2175c0),End=hex(0x2176b8)),dict(Name='projection',Start=hex(0x2176c0),End=hex(0x2177a8)),dict(Name='screen_projection',Start=hex(0x217a10),End=hex(0x217a68)),dict(Name='identity',Start=hex(0x217bd0),End=hex(0x217bf8))])
fixture,_=prepare(data,rows,{})
_,segments,_=elf_parts(data)
sites=[]
for row in rows:
    lo,hi=int(row['Start'],0),int(row['End'],0);s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    for pc in range(lo,hi,4):
        word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
        if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(sites)+'stub 0x170100\nstub 0x12e1d8\nstub 0x12e2d8\nstub 0x12e050\nstub 0x2138f0\nstub 0x170200\nstub 0x170210\nstub 0x248450\n')
