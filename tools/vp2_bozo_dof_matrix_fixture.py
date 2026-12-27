"""Compile the entire original scalar DOF coordinate/copy writer.

All identity/rotation setup and coordinate/packet writes remain. Only the three
explicit matrix numeric publications use independent finite equations in the
reference, with no vector execution in either fixture.
"""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=['original','adapted'],required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations,DOF_MATRIX_SITES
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
fixture,_=prepare(data,[dict(Name='dof_coordinate_writer',Start=hex(A(0x2d7a30)),End=hex(A(0x2d8ee8))),
                       dict(Name='rotation',Start=hex(A(0x217c60)),End=hex(A(0x217cc8))),
                       dict(Name='identity',Start=hex(A(0x217cd0)),End=hex(A(0x217cf8)))],{})
fixture=bytearray(fixture);_,segments,_=elf_parts(fixture);sites=[]
for pc in DOF_MATRIX_SITES:
    if a.variant=='original' and pc not in (0x2d7c64,0x2d7ce0,0x2d7d5c):
        s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4]);fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(sites)+'stub 0x12dbc0\nstub 0x12df60\n')
