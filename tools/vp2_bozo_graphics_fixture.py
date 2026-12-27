"""Compile the audited program-install producer; no VIF/DMA consumer is executed."""
import argparse
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path)
p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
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
patches=overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='program_install',Start=hex(A(0x29e2e0)),End=hex(A(0x29e310))),
                       dict(Name='math_install',Start=hex(A(0x29e150)),End=hex(A(0x29e180))),
                       dict(Name='camera_publication',Start=hex(A(0x208900)),End=hex(A(0x208aac))),
                       dict(Name='frustum_publication',Start=hex(A(0x207cc0)),End=hex(A(0x207d70))),
                       dict(Name='visibility_inputs',Start=hex(A(0x2205c0)),End=hex(A(0x220d14))),
                       dict(Name='render_job',Start=hex(A(0x29e420)),End=hex(A(0x29e4a4))),
                       dict(Name='scene_wait',Start=hex(A(0x221030)),End=hex(A(0x2210b8))),
                       dict(Name='scene_draw',Start=hex(A(0x221260)),End=hex(A(0x22177c))),
                       dict(Name='scene_completion',Start=hex(A(0x21c9a0)),End=hex(A(0x21ca50))),
                       dict(Name='brightness_draw',Start=hex(A(0x2cb470)),End=hex(A(0x2cb4a0))),
                       dict(Name='camera_draw_publication',Start=hex(A(0x2088d0)),End=hex(A(0x208900))),
                       dict(Name='texture_manager_identity',Start=hex(A(0x29e070)),End=hex(A(0x29e078)))],{})
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(f'stub 0x{A(0x201f20):x}\nstub 0x{A(0x170100):x}\nstub 0x{A(0x2138f0):x}\nstub 0x{A(0x215870):x}\n'+(f'native 0x{A(0x29e160):x}\nnative 0x{A(0x208a94):x}\n' if a.variant=='adapted' else '')+''.join(f'native 0x{pc:x}\n' for pc in [*range(A(0x207cc8),A(0x207d68),4),A(0x207d6c)]))
selected={f'{A(0x221300):08x}',f'{A(0x221554):08x}',f'{A(0x221568):08x}',f'{A(0x2216fc):08x}',f'{A(0x22172c):08x}',f'{A(0x221740):08x}',f'{A(0x2cb48c):08x}'}
if a.variant=='adapted':selected.update((f'{A(0x29e2fc):08x}',f'{A(0x29e160):08x}',f'{A(0x29e16c):08x}',f'{A(0x208a90):08x}',f'{A(0x2088ec):08x}'))
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if line.split()[0] in selected))
_,segments,_=elf_parts(data);lo,hi=A(0x2205c0),A(0x220d14);s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
with (a.out/'externals.txt').open('a') as out:
    out.write(f'native 0x{A(0x2205c0):x}\nnative 0x{A(0x220ce0):x}\nstub 0x{A(0x20f440):x}\nstub 0x{A(0x2082f0):x}\nstub 0x{A(0x208cd0):x}\nstub 0x{A(0x100af0):x}\nstub 0x{A(0x100b30):x}\nstub 0x{A(0x23e000):x}\n')
    out.write(f'native 0x{A(0x29e43c):x}\nnative 0x{A(0x29e444):x}\nnative 0x{A(0x22106c):x}\nstub 0x{A(0x21fab0):x}\nstub 0x{A(0x10d0f0):x}\nstub 0x{A(0x101080):x}\nstub 0x{A(0x10e820):x}\nstub 0x{A(0x11f4b0):x}\nstub 0x{A(0x10e290):x}\n')
    out.write(f'native 0x{A(0x221294):x}\nnative 0x{A(0x221308):x}\nnative 0x{A(0x221540):x}\nnative 0x{A(0x221704):x}\nnative 0x{A(0x221718):x}\nnative 0x{A(0x221748):x}\nstub 0x{A(0x137460):x}\nstub 0x{A(0x1412f0):x}\nstub 0x{A(0x137df8):x}\nstub 0x{A(0x209a30):x}\nstub 0x{A(0x209a00):x}\nstub 0x{A(0x209a60):x}\nstub 0x{A(0x29d970):x}\nstub 0x{A(0x29d6b0):x}\nstub 0x{A(0x112ba0):x}\n')
    if a.variant=='adapted':out.write(f'native 0x{A(0x2088f0):x}\n')
    out.write(f'native 0x{A(0x2cb490):x}\nstub 0x{A(0x1130f0):x}\n'+''.join(f'native 0x{pc:x}\n' for pc in (A(0x221698), A(0x22169c), A(0x21c9dc), A(0x21c9e0), A(0x21c9e8), A(0x21c9ec), A(0x21ca1c), A(0x21ca20), A(0x21ca24), A(0x21ca28))))
    for pc in range(lo,hi,4):
        word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
        if word>>26 in (0x12,0x36,0x3e):out.write(f'native 0x{pc:x}\n')
