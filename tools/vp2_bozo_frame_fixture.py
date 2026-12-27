"""Compile frame-event bookkeeping after a logical parity input; never answer its GS read."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import frame_adaptations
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
data=a.source.read_bytes();patches=frame_adaptations(data)
start=A(0x11fb58 if a.variant=='original' else 0x11fb40)
fixture,_=prepare(data,[dict(Name='frame_event',Start=hex(start),End=hex(A(0x11fc88)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
externals=''.join(f'stub 0x{pc:x}\n' for pc in [A(0x114240),A(0x113a60),A(0x10d0f0),A(0x101060),A(0x1035e0),A(0x1195e0),A(0x119650)])
if a.variant=='adapted':externals+=f'native 0x{A(0x11fb50):x}\n'
(a.out/'externals.txt').write_text(externals);(a.out/'patches.txt').write_text(patches)
