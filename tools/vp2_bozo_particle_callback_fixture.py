"""Bound the original callback argument transforms before the unrelated call."""
import argparse,struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations,PARTICLE_CALLBACK_TRANSFORM_SITES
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
data=a.source.read_bytes();overlay_adaptations('mod003',data);_,segments,_=elf_parts(data)
s=next(s for s in segments if s[0]==1 and s[2]<=0x410640<0x4107c4<=s[2]+s[4])
actual=[pc for pc in range(A(0x410640),A(0x410728),4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if actual!=list(PARTICLE_CALLBACK_TRANSFORM_SITES):raise ValueError('particle callback transform coverage mismatch')
changed=bytearray(data)
# Keep the real prologue/epilogue, branch around the separately audited callback.
struct.pack_into('<2I',changed,s[1]+0x410728-s[2],0x10000023,0)
fixture,_=prepare(changed,[dict(Name='particle_callback_transform',Start=hex(A(0x410640)),End=hex(A(0x4107c4)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in (A(0x41074c), A(0x410750), A(0x410790), A(0x410794), A(0x4107a8), A(0x4107b0), A(0x4107b4))))
