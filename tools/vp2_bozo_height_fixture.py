"""Private complete CPU height-bounds builder with typed numeric reference."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=('reference','adapted'),required=True);a=p.parse_args()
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
data=a.source.read_bytes();overlay_adaptations('mod003',data)
fixture,_=prepare(data,[dict(Name='height_bounds',Start=hex(A(0x3e5bc0)),End=hex(A(0x3e5d34))),
                       dict(Name='corner_bounds',Start=hex(A(0x3e7e94)),End=hex(A(0x3e80f0)))],{})
fixture=bytearray(fixture);_,segments,_=elf_parts(fixture)
s=next(s for s in segments if s[0]==1 and s[2]<=0x3e5bc0<0x3e5d34<=s[2]+s[4])
sites=[pc for pc in range(A(0x3e5bc0),A(0x3e5d34),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if sites!=[A(0x3e5ca4),A(0x3e5ca8),A(0x3e5cac),A(0x3e5cb4),A(0x3e5cb8),A(0x3e5cc0)]:raise ValueError('height-bound numeric coverage mismatch')
bound=[]
for pc in sites:
    if a.variant=='reference' and pc!=0x3e5cc0:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:bound.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x3e7e94<0x3e80f0<=s[2]+s[4])
# End after the original table/dirty publication, before advancing the enclosing
# iterator. This qualifies the two getters and full scalar consumer fragment.
at=s[1]+0x3e80e4-s[2];fixture[at:at+12]=(0x3c1f0017).to_bytes(4,'little')+(0x03e00008).to_bytes(4,'little')+bytes(4)
corner_sites=[pc for pc in range(A(0x3e7e94),A(0x3e80e4),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if corner_sites!=[*range(A(0x3e7edc),A(0x3e7f38),4),*range(A(0x3e7fa0),A(0x3e7ffc),4)]:raise ValueError('corner-bound numeric coverage mismatch')
for pc in corner_sites:
    if a.variant=='reference' and pc not in (A(0x3e7f34),A(0x3e7ff8)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:bound.append(f'native 0x{pc:x}\n')
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(bound))
