"""Compile original particle enqueue and completion; no DMA worker is admitted."""
import argparse
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path)
p.add_argument('--build',type=Path,required=True)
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
fixture,_=prepare(data,[dict(Name='particle_enqueue',Start=hex(A(0x22f140)),End=hex(A(0x22f170))),
                       dict(Name='particle_completion',Start=hex(A(0x22f120)),End=hex(A(0x22f13c))),
                       dict(Name='scene_completion',Start=hex(A(0x21c9a0)),End=hex(A(0x21ca50)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
sites=(A(0x21c9dc), A(0x21c9e0), A(0x21c9e8), A(0x21c9ec), A(0x21ca1c), A(0x21ca20), A(0x21ca24), A(0x21ca28))
(a.out/'externals.txt').write_text('stub 0x201f20\nstub 0x1130f0\n'+''.join(f'native 0x{pc:x}\n' for pc in sites)+(f'native 0x{A(0x22f160):x}\n' if a.variant=='adapted' else ''))
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if line.split()[0]==f'{A(0x22f15c):08x}') if a.variant=='adapted' else '')
