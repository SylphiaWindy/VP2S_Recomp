"""Private compiled debug-font initializer and CPU writer flush fixtures."""
import argparse,hashlib,struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kind',choices=['init','flush','defaults','empty','fade'],required=True);p.add_argument('--variant',choices=['original','adapted'],required=True)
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
if a.kind=='init':
    overlay_adaptations('mod001',data);lo,hi=A(0x29af80),A(0x29b2c4)
    native=f'native 0x{A(0x29af80):x}\nnative 0x{A(0x29b2a8):x}\n';patches='';stubs=(A(0x112860),A(0x120fa0),A(0x1134c0),A(0x120f70))
elif a.kind=='defaults':
    overlay_adaptations('mod001',data);lo,hi=A(0x29c990),A(0x29cb18)
    native=f'native 0x{A(0x29caf8):x}\n';patches='';stubs=(A(0x120fa0),A(0x120f70))
elif a.kind=='empty':
    all_patches=overlay_adaptations('mod001',data);lo,hi=A(0x2075a0),A(0x2075e0)
    patches=''.join(line+'\n' for line in all_patches.splitlines() if lo<=int(line.split()[0],16)<hi)
    native=f'native 0x{A(0x2075bc):x}\nnative 0x{A(0x2075cc):x}\n';stubs=(A(0x120eb0),A(0x1130f0))
    for pc,word in ((A(0x21c9dc),0x8c220000),(A(0x21c9e0),0x8e0340cc),(A(0x21c9e8),0x00431023),(A(0x21c9ec),0xae0240a4),
                    (A(0x21ca1c),0x8cc440cc),(A(0x21ca20),0x8c230000),(A(0x21ca24),0x00641823),(A(0x21ca28),0xacc340a4)):
        patches+=f'{pc:08x} {word:08x} 00000000\n'
elif a.kind=='fade':
    all_patches=overlay_adaptations('mod003',data);lo,hi=A(0x3d3620),A(0x3d3660)
    patches=''.join(line+'\n' for line in all_patches.splitlines() if lo<=int(line.split()[0],16)<hi)
    native=f'native 0x{A(0x3d38d4):x}\nnative 0x{A(0x3d363c):x}\nnative 0x{A(0x3d364c):x}\n'
    stubs=(A(0x120eb0),A(0x21c9a0),A(0x120860),A(0x120fa0),A(0x120f70),A(0x120a80),A(0x3d4fe0),A(0x125090))
else:
    bindings(data);lo,hi=A(0x120eb0),A(0x120f6c)
    native=f'native 0x{A(0x120f4c):x}\nnative 0x{A(0x120f58):x}\n';patches=debug_font_adaptations(data);stubs=(A(0x1131c0),)
rows=[dict(Name='font_'+a.kind,Start=hex(lo),End=hex(hi))]
if a.kind=='empty':rows += [dict(Name='empty_completion',Start=hex(0x207580),End=hex(0x20759c)),dict(Name='scene_completion',Start=hex(A(0x21c9a0)),End=hex(A(0x21ca50)))]
if a.kind=='fade':rows += [dict(Name='fade_completion',Start=hex(A(0x3d34e0)),End=hex(A(0x3d34fc))),dict(Name='fade_builder',Start=hex(A(0x3d3660)),End=hex(A(0x3d44e4)))]
if a.kind=='flush':rows += [dict(Name='solid_rectangle',Start=hex(A(0x120a80)),End=hex(A(0x120c44))),dict(Name='rectangle_blend',Start=hex(A(0x120860)),End=hex(A(0x1208f0)))]
fixture,_=prepare(data,rows,{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text((native if a.variant=='adapted' or a.kind in ('defaults','empty','fade') else '')+''.join(f'stub 0x{pc:x}\n' for pc in stubs))
assets=a.out/'assets';assets.mkdir(exist_ok=True)
linear=struct.pack('<I',0x80332211)*256
packed=struct.pack('<III',16,16,0)+linear+bytes(1024)
name='c_'+hashlib.sha1(packed).hexdigest()[:16]+'.tex';(assets/name).write_bytes(packed)
(assets/'manifest.txt').write_text(f'VPNT1\n464b4e41 0 {name}\n')
