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
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes()
patches=overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='program_install',Start=hex(0x29e1e0),End=hex(0x29e210)),
                       dict(Name='math_install',Start=hex(0x29e050),End=hex(0x29e080)),
                       dict(Name='camera_publication',Start=hex(0x208800),End=hex(0x2089ac)),
                       dict(Name='frustum_publication',Start=hex(0x207bc0),End=hex(0x207c70)),
                       dict(Name='visibility_inputs',Start=hex(0x2204c0),End=hex(0x220c14)),
                       dict(Name='render_job',Start=hex(0x29e320),End=hex(0x29e3a4)),
                       dict(Name='scene_wait',Start=hex(0x220f30),End=hex(0x220fb8)),
                       dict(Name='scene_draw',Start=hex(0x221160),End=hex(0x22167c)),
                       dict(Name='scene_completion',Start=hex(0x21c8a0),End=hex(0x21ca48)),
                       dict(Name='brightness_draw',Start=hex(0x2cb330),End=hex(0x2cb360)),
                       dict(Name='camera_draw_publication',Start=hex(0x2087d0),End=hex(0x208800)),
                       dict(Name='texture_manager_identity',Start=hex(0x29df70),End=hex(0x29df78))],{})
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(f'stub 0x{0x201e20:x}\nstub 0x{0x170000:x}\nstub 0x{0x2137f0:x}\nstub 0x{0x215770:x}\n'+(f'native 0x{0x29e060:x}\nnative 0x{0x208994:x}\n' if a.variant=='adapted' else '')+''.join(f'native 0x{pc:x}\n' for pc in [*range(0x207bc8,0x207c68,4),0x207c6c]))
selected={f'{0x221200:08x}',f'{0x221454:08x}',f'{0x221468:08x}',f'{0x2215fc:08x}',f'{0x22162c:08x}',f'{0x221640:08x}',f'{0x2cb34c:08x}'}
if a.variant=='adapted':selected.update((f'{0x29e1fc:08x}',f'{0x29e060:08x}',f'{0x29e06c:08x}',f'{0x208990:08x}',f'{0x2087ec:08x}'))
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if line.split()[0] in selected))
_,segments,_=elf_parts(data);lo,hi=0x2204c0,0x220c14;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
with (a.out/'externals.txt').open('a') as out:
    out.write(f'native 0x{0x2204c0:x}\nnative 0x{0x220be0:x}\nstub 0x{0x20f340:x}\nstub 0x{0x2081f0:x}\nstub 0x{0x208bd0:x}\nstub 0x{0x100af0:x}\nstub 0x{0x100b30:x}\nstub 0x{0x23df00:x}\n')
    out.write(f'native 0x{0x29e33c:x}\nnative 0x{0x29e344:x}\nnative 0x{0x220f6c:x}\nstub 0x{0x21f9b0:x}\nstub 0x{0x10d0a0:x}\nstub 0x{0x101080:x}\nstub 0x{0x10e7d0:x}\nstub 0x{0x11f3d0:x}\nstub 0x{0x10e240:x}\n')
    out.write(f'native 0x{0x221194:x}\nnative 0x{0x221208:x}\nnative 0x{0x221440:x}\nnative 0x{0x221604:x}\nnative 0x{0x221618:x}\nnative 0x{0x221648:x}\nstub 0x{0x137360:x}\nstub 0x{0x1411f0:x}\nstub 0x{0x137cf8:x}\nstub 0x{0x209930:x}\nstub 0x{0x209900:x}\nstub 0x{0x209960:x}\nstub 0x{0x29d870:x}\nstub 0x{0x29d5b0:x}\nstub 0x{0x112b50:x}\n')
    if a.variant=='adapted':out.write(f'native 0x{0x2087f0:x}\n')
    out.write(f'native 0x{0x2cb350:x}\nstub 0x{0x1130a0:x}\n'+''.join(f'native 0x{pc:x}\n' for pc in (0x221598, 0x22159c, 0x21c8dc, 0x21c8e0, 0x21c8e8, 0x21c8ec, 0x21c91c, 0x21c920, 0x21c924, 0x21c928)))
    for pc in range(lo,hi,4):
        word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
        if word>>26 in (0x12,0x36,0x3e):out.write(f'native 0x{pc:x}\n')
