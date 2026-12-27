"""Compile the complete scalar particle-position/animation emitter."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
# 408e90 (default) or the second emitter routine 408620..408d68 (26 vector sites each).
p.add_argument('--start',type=lambda v:int(v,0),default=None);p.add_argument('--end',type=lambda v:int(v,0),default=None)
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
# --start/--end come from CMakeLists.txt, which remap_chs.py already remaps
# for CHS (function order can swap there, e.g. 0x408e90 -> 0x40ddf0).
# When omitted, fall back to the USA default emitter, remapped via A().
if a.start is None:a.start,a.end=A(0x408e90),A(0x4095d8)
if a.start>a.end:a.start,a.end=a.end,a.start
data=a.source.read_bytes();overlay_adaptations('mod003',data)
fixture,_=prepare(data,[dict(Name='particle_motion',Start=hex(a.start),End=hex(a.end))],{})
_,segments,_=elf_parts(fixture);sites=[]
for pc in range(a.start,a.end,4):
    s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4]);word=int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
if len(sites)!=26:raise ValueError('particle motion vector site coverage mismatch')
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(sites))
