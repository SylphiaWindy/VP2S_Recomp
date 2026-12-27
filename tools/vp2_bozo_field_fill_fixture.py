"""Original CPU buffer lifetime around a retired physical graphics-memory fill."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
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
data=a.source.read_bytes();patches=''.join(line+'\n' for line in overlay_adaptations('mod003',data).splitlines() if A(0x3d5670)<=int(line.split()[0],16)<0x3d57ec)
fixture,_=prepare(data,[dict(Name='field_buffer_fill',Start=hex(A(0x3d5670)),End=hex(A(0x3d57ec)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'stub 0x{pc:x}\n' for pc in (A(0x1225b8), A(0x122bf8), A(0x100cb0), A(0x118520), A(0x132e40), A(0x1228d0), A(0x137460), A(0x2b8f90), A(0x100be0))))
