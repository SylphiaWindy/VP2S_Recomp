"""Compile source-target composition without any device or transfer consumer."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import composition_adaptations,composition_sites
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
data=a.source.read_bytes();patches=composition_adaptations(data)
fixture,_=prepare(data,[dict(Name='frame_composition',Start=hex(A(0x114550)),End=hex(A(0x114dd0)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text((composition_sites() if a.variant=='adapted' else 'native 0x114ab4\nnative 0x114ac0\n')+
    ''.join(f'stub 0x{pc:x}\n' for pc in (A(0x1010e0), A(0x11f5a0), A(0x10d0f0), A(0x1131c0), A(0x114dd0), A(0x122160), A(0x1224d0), A(0x122db8), A(0x123020), A(0x137460))))
