"""Bounded scalar projection publication, retaining original transpose/copies."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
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
fixture,_=prepare(data,[dict(Name='projection_publication',Start=hex(A(0x2481d0)),End=hex(A(0x248284))),dict(Name='paired_point_builder',Start=hex(A(0x2476b0)),End=hex(A(0x247ae8)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text('stub 0x120fa0\nstub 0x120f70\n'+''.join(f'native 0x{pc:x}\n' for pc in (*range(A(0x248260),A(0x248270),4),A(0x2478c8),A(0x2478cc),A(0x2478d0),A(0x2478d4),A(0x2478d8),A(0x247918),A(0x24795c),A(0x247968),A(0x24796c),A(0x247974),A(0x247a18),A(0x247a1c))))
