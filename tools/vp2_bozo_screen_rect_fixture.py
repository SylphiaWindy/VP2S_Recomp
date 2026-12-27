"""Compiled solid screen producer, scalar flush and real completion; no packet consumer."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kind',choices=['screen','flush','completion'],required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import bindings,overlay_adaptations,debug_font_adaptations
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
data=a.source.read_bytes()
if a.kind=='screen':
    patches=overlay_adaptations('mod002',data)
    patches=''.join(line+'\n' for line in patches.splitlines() if line.startswith(f'{A(0x3721ac):08x} '))
    lo,hi=A(0x372180),A(0x3721b4);sites=(A(0x3721a4), A(0x3721b0));stubs=(A(0x120eb0),A(0x21c9a0))
elif a.kind=='flush':
    bindings(data);lo,hi=A(0x120eb0),A(0x120f6c);stubs=(A(0x1131c0),)
    patches=debug_font_adaptations(data) if a.variant=='adapted' else ''
    sites=(A(0x120f4c), A(0x120f58)) if a.variant=='adapted' else (A(0x120f58),)
else:
    overlay_adaptations('mod001',data);lo,hi=A(0x21c9a0),A(0x21ca50);patches='';stubs=(A(0x1130f0),)
    sites=(A(0x21c9dc), A(0x21c9e0), A(0x21c9e8), A(0x21c9ec), A(0x21ca1c), A(0x21ca20), A(0x21ca24), A(0x21ca28))
fixture,_=prepare(data,[dict(Name='screen_rect_'+a.kind,Start=hex(lo),End=hex(hi))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in stubs))
