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
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes()
if a.kind=='screen':
    patches=overlay_adaptations('mod002',data)
    patches=''.join(line+'\n' for line in patches.splitlines() if line.startswith(f'{0x377aac:08x} '))
    lo,hi=0x377a80,0x377ab4;sites=(0x377aa4, 0x377ab0);stubs=(0x120da0,0x21c8a0)
elif a.kind=='flush':
    bindings(data);lo,hi=0x120da0,0x120e5c;stubs=(0x113170,)
    patches=debug_font_adaptations(data) if a.variant=='adapted' else ''
    sites=(0x120e3c, 0x120e48) if a.variant=='adapted' else (0x120e48,)
else:
    overlay_adaptations('mod001',data);lo,hi=0x21c8a0,0x21c950;patches='';stubs=(0x1130a0,)
    sites=(0x21c8dc, 0x21c8e0, 0x21c8e8, 0x21c8ec, 0x21c91c, 0x21c920, 0x21c924, 0x21c928)
fixture,_=prepare(data,[dict(Name='screen_rect_'+a.kind,Start=hex(lo),End=hex(hi))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in stubs))
