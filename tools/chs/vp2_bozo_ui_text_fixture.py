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
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
function=dict(Name='ui_glyph_builder',Start=hex(0x2e7d50),End=hex(0x2e8538)) if a.glyph else dict(Name='ui_text_emitter',Start=hex(0x2e73b0),End=hex(0x2e747c))
functions=[dict(Name='ui_layer',Start=hex(0x2ec880),End=hex(0x2ec8b4)),dict(Name='ui_completion',Start=hex(0x21c8a0),End=hex(0x21c950))] if a.layer else [function]
fixture,_=prepare(data,functions,{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
sites=((0x2e82a4,) if a.glyph else (0x2e73b0,0x2e73e0,0x2e7410,0x2e743c,0x2e7460)) if a.variant=='adapted' else ()
stubs=() if a.glyph else (0x170100,0x170110,0x2e7d50,0x2e7560)
patches=''
if a.layer:
    # Both fixtures use native acceptance followed by the real CPU completion.
    # Reference uses the scalar adjusted-object delay slot; adapted supplies it
    # only after draw acceptance. Neither creates a console transfer job.
    patches=f'{0x2ec8a0:08x} {0x0c000000 | ((0x2ef240 >> 2) & 0x3ffffff):08x} {0x0c000000 | ((0x21c8a0 >> 2) & 0x3ffffff):08x}\n'
    if a.variant=='original':patches+=f'{0x2ec8a4:08x} 248400d0 24840020\n'
    for pc,word in ((0x21c8dc,0x8c220000),(0x21c8e0,0x8e0340cc),(0x21c8e8,0x00431023),(0x21c8ec,0xae0240a4),
                    (0x21c91c,0x8cc440cc),(0x21c920,0x8c230000),(0x21c924,0x00641823),(0x21c928,0xacc340a4)):
        patches+=f'{pc:08x} {word:08x} 00000000\n'
    sites=(0x2ec8a4,);stubs=(0x1130f0,)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in stubs))
