"""Compile the original query point product and real query argument setup.

The callback is bounded separately; this does not qualify the collision query.
A fixture-only return restores its seeded outer RA after the original call.
"""
import argparse,struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations,OBJECT_QUERY_POINT_SITES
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
s=next(s for s in segments if s[0]==1 and s[2]<=0x227f00<0x227f54<=s[2]+s[4])
actual=[pc for pc in range(A(0x227f00),A(0x227f30),4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if actual!=list(OBJECT_QUERY_POINT_SITES):raise ValueError('object query point site coverage mismatch')
changed=bytearray(data);struct.pack_into('<3I',changed,s[1]+A(0x227f48)-s[2],0xdfbf0600,0x03e00008,0)
fixture,_=prepare(changed,[dict(Name='query_point',Start=hex(A(0x227f00)),End=hex(A(0x227f54)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in OBJECT_QUERY_POINT_SITES)+f'stub 0x{A(0x22d5f0):x}\n')
