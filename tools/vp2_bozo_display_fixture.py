"""Compile the display selector's original CPU flow with write-only observation.

The reference observes nominated stores without executing any GS access or
providing register/status values. Native code retires only those stores.
"""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import json,sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import display_adaptations,startup_clear_adaptations,DISPLAY_STORES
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
data=a.source.read_bytes();patches=display_adaptations(data)+startup_clear_adaptations(data)
fixture,_=prepare(data,[dict(Name='display_selection',Start=hex(A(0x114240)),End=hex(A(0x114544))),
                       dict(Name='startup_clear',Start=hex(A(0x100694)),End=hex(A(0x100744)))],{})
externals=''.join(f'stub 0x{pc:x}\n' for pc in (A(0x10d0f0),A(0x112a40),A(0x1131c0),A(0x114dd0),A(0x122160),
    A(0x100af0),A(0x132e40),A(0x1228d0),A(0x137460),A(0x122bf8),A(0x1010e0),A(0x11f4b0),A(0x100b30)))
if a.variant=='original':externals+=''.join(f'native 0x{pc:x}\n' for pc in DISPLAY_STORES)
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(externals);(a.out/'patches.txt').write_text(patches)
