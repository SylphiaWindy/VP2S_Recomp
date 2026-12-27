"""Compile the original game text emitter around bounded real callback observations."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=['original','adapted'],required=True);p.add_argument('--glyph',action='store_true');p.add_argument('--layer',action='store_true');a=p.parse_args()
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
function=dict(Name='ui_glyph_builder',Start=hex(A(0x2e7e90)),End=hex(A(0x2e8678))) if a.glyph else dict(Name='ui_text_emitter',Start=hex(A(0x2e74f0)),End=hex(A(0x2e75bc)))
functions=[dict(Name='ui_layer',Start=hex(A(0x2ec9c0)),End=hex(A(0x2ec9f4))),dict(Name='ui_completion',Start=hex(A(0x21c9a0)),End=hex(A(0x21ca50)))] if a.layer else [function]
fixture,_=prepare(data,functions,{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
sites=(A(0x2e83e4),) if a.glyph else (A(0x2e74f0),A(0x2e7520),A(0x2e7550),A(0x2e757c),A(0x2e75a0)) if a.variant=='adapted' else ()
stubs=() if a.glyph else (0x170100,0x170110,0x2e7e90,0x2e76a0)
patches=''
if a.layer:
    # Both fixtures use native acceptance followed by the real CPU completion.
    # Reference uses the scalar adjusted-object delay slot; adapted supplies it
    # only after draw acceptance. Neither creates a console transfer job.
    patches=f'{A(0x2ec9e0):08x} {0x0c000000 | ((A(0x2ef390) >> 2) & 0x3ffffff):08x} {0x0c000000 | ((A(0x21c9a0) >> 2) & 0x3ffffff):08x}\n'
    if a.variant=='original':patches+=f'{A(0x2ec9e4):08x} 248400d0 24840020\n'
    for pc,word in ((A(0x21c9dc),0x8c220000),(A(0x21c9e0),0x8e0340cc),(A(0x21c9e8),0x00431023),(A(0x21c9ec),0xae0240a4),
                    (A(0x21ca1c),0x8cc440cc),(A(0x21ca20),0x8c230000),(A(0x21ca24),0x00641823),(A(0x21ca28),0xacc340a4)):
        patches+=f'{pc:08x} {word:08x} 00000000\n'
    sites=(A(0x2ec9e4),);stubs=(0x1130f0,)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in stubs))
