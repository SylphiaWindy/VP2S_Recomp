"""Compile the original linear-vector branches and scalar offset consumers.

A fixture-only return replaces the next unrelated block. This is bounded
branch qualification, not the full object update.
"""
import argparse,struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations,OBJECT_LINEAR_SITES,OBJECT_CHANGE_SITES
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
changed=bytearray(data);rows=[]
for lo,hi,sites in ((A(0x229148),A(0x229320),OBJECT_LINEAR_SITES),(A(0x229578),A(0x229668),OBJECT_CHANGE_SITES)):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
    if actual!=list(sites):raise ValueError('object linear-vector site coverage mismatch')
    if lo==A(0x229148):struct.pack_into('<2I',changed,s[1]+A(0x229318)-s[2],0x03e00008,0)
    else:
        struct.pack_into('<I',changed,s[1]+A(0x229658)-s[2],0)
        struct.pack_into('<2I',changed,s[1]+A(0x229660)-s[2],0x03e00008,0)
    rows.append(dict(Name=f'update_linear_{lo:x}',Start=hex(lo),End=hex(hi)))
fixture,_=prepare(changed,rows,{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in ()))
