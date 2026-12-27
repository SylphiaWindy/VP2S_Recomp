"""Compile the object-update owner, observing only unused counter writes."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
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
data=a.source.read_bytes();patches=overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='object_updates',Start=hex(A(0x2bef20)),End=hex(A(0x2bf0dc)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if A(0x2bef34)<=int(line.split()[0],16)<=A(0x2bef44)))
(a.out/'externals.txt').write_text((''.join(f'native 0x{pc:x}\n' for pc in range(A(0x2bef34),A(0x2bef48),4)) if a.variant=='original' else '')+
    ''.join(f'stub 0x{pc:x}\n' for pc in (A(0x2bf190), A(0x100af0), A(0x2bf2e0), A(0x2bf0e0), A(0x100be0), A(0x170100))))
