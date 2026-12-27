"""Private original FIS resource loader and real software completion fixture."""
import argparse
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path)
p.add_argument('--build',type=Path,required=True)
p.add_argument('--kind',choices=('resource','helpers'),required=True)
p.add_argument('--variant',choices=('reference','adapted'),required=True)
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
data=a.source.read_bytes()
if a.kind=='resource':
    patches=''.join(s+'\n' for s in overlay_adaptations('mod003',data).splitlines() if A(0x4479e0)<=int(s.split()[0],16)<A(0x447f50))
    rows=[dict(Name='resource_callback',Start=hex(A(0x4479e0)),End=hex(A(0x447a10))),
          dict(Name='resource_draw',Start=hex(A(0x447a10)),End=hex(A(0x447a58))),
          dict(Name='resource_load',Start=hex(A(0x447af0)),End=hex(A(0x447f50)))]
    sites=(A(0x447af0), A(0x447b84), A(0x447d60), A(0x447a48))
    stubs=(A(0x29c880),A(0x21c9a0),A(0x100b30),A(0x100cb0),A(0x118520),A(0x102650),A(0x137460),A(0x112ba0))
else:
    overlay_adaptations('mod001',data)
    rows=[dict(Name='resource_metadata',Start=hex(A(0x29c880)),End=hex(A(0x29c8e8))),
          dict(Name='resource_completion',Start=hex(A(0x21c9a0)),End=hex(A(0x21ca50)))]
    sites=();stubs=(0x1130f0,)
    # These original writes only collect physical timer profiling; the actual
    # scene pending-object checks and software notification remain compiled.
    patches=''.join(f'{pc:08x} {word:08x} 00000000\n' for pc,word in (
        (A(0x21c9dc),0x8c220000),(A(0x21c9e0),0x8e0340cc),(A(0x21c9e8),0x00431023),(A(0x21c9ec),0xae0240a4),
        (A(0x21ca1c),0x8cc440cc),(A(0x21ca20),0x8c230000),(A(0x21ca24),0x00641823),(A(0x21ca28),0xacc340a4)))
fixture,_=prepare(data,rows,{})
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in stubs))
