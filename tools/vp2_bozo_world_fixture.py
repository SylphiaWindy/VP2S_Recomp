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
import json
_addr_map={int(k,16):v for k,v in json.loads((a.kernel_dir.resolve().parent/'usa_to_chs_map.json').read_text()).items()} \
    if a.kernel_dir.resolve().name=='chs_src' else {}
_addr_keys=sorted(_addr_map)
def A(usa):
    if usa in _addr_map:
        return _addr_map[usa]
    import bisect
    i=bisect.bisect_right(_addr_keys,usa)-1
    return _addr_map[_addr_keys[i]]+(usa-_addr_keys[i]) if i>=0 else usa
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
rows=[dict(Name='world_transform',Start=hex(A(0x248fc0)),End=hex(A(0x24926c))),dict(Name='rigid_inverse',Start=hex(A(0x216e40)),End=hex(A(0x216f4c)))]
rows.extend([dict(Name='frame_builder',Start=hex(A(0x213b50)),End=hex(A(0x213e9c))),dict(Name='sine_cosine',Start=hex(A(0x213fd0)),End=hex(A(0x2140f4))),dict(Name='coefficients',Start=hex(A(0x358490)),End=hex(A(0x358690)))])
rows.append(dict(Name='matrix_angles',Start=hex(A(0x216960)),End=hex(A(0x216a60))))
rows.append(dict(Name='camera_frustum',Start=hex(A(0x207d70)),End=hex(A(0x2081c8))))
rows.append(dict(Name='camera_distance',Start=hex(A(0x208360)),End=hex(A(0x208470))))
rows.append(dict(Name='light_colour_product_tail',Start=hex(A(0x20f8f0)),End=hex(A(0x20f938))))
rows.extend([dict(Name='camera_builder',Start=hex(A(0x208cd0)),End=hex(A(0x2091d8))),dict(Name='transpose',Start=hex(A(0x216a60)),End=hex(A(0x216ad0))),dict(Name='guard_projection',Start=hex(A(0x2176c0)),End=hex(A(0x2177b8))),dict(Name='projection',Start=hex(A(0x2177c0)),End=hex(A(0x2178a8))),dict(Name='screen_projection',Start=hex(A(0x217b10)),End=hex(A(0x217b68))),dict(Name='identity',Start=hex(A(0x217cd0)),End=hex(A(0x217cf8)))])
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
