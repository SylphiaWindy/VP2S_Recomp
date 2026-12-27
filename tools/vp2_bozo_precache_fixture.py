"""Compile the complete bounded animation-precache owner, without raster pacing."""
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
data=a.source.read_bytes();patches=overlay_adaptations('mod003',data)
fixture,_=prepare(data,[dict(Name='animation_precache',Start=hex(A(0x420ca0)),End=hex(A(0x4210c4)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(f'stub 0x{pc:x}\n' for pc in (A(0x2a8440), A(0x21e7b0), A(0x22cfd0), A(0x3edda0), A(0x2bedb0), A(0x170100), A(0x170110), A(0x170120), A(0x170130))))
selected={'00420ed8','00420ee0','00420ee4'}
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if line.split()[0] in selected))
