"""Compile original point branches and the complete particle sphere getter.

This is a bounded fragment of the large object update, not a complete-owner
qualification. A fixture-only return replaces the following unrelated block.
"""
import argparse,struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations,OBJECT_UPDATE_POINT_SITES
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
data=a.source.read_bytes();overlay_adaptations('mod001',data);_,segments,_=elf_parts(data)
s=next(s for s in segments if s[0]==1 and s[2]<=0x227d58<0x227e18<=s[2]+s[4]);at=s[1]+0x227e10-s[2]
actual=[pc for pc in range(A(0x227d58),A(0x227e10),4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if actual!=list(OBJECT_UPDATE_POINT_SITES):raise ValueError('object update point site coverage mismatch')
changed=bytearray(data);struct.pack_into('<2I',changed,at,0x03e00008,0)
fixture,_=prepare(changed,[dict(Name='object_update_point',Start=hex(A(0x227d58)),End=hex(A(0x227e18))),dict(Name='particle_sphere_getter',Start=hex(A(0x22f9c0)),End=hex(A(0x22fa50))),dict(Name='origin_sphere_getter',Start=hex(A(0x248290)),End=hex(A(0x248324)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in (*range(A(0x22f9e0),A(0x22fa3c),4),*range(A(0x2482b4),A(0x248310),4))))
