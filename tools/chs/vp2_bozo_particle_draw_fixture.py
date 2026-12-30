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
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='particle_enqueue',Start=hex(0x22f040),End=hex(0x22f070)),
                       dict(Name='particle_completion',Start=hex(0x22f020),End=hex(0x22f03c)),
                       dict(Name='scene_completion',Start=hex(0x21c8a0),End=hex(0x21c950))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
sites=(0x21c8dc, 0x21c8e0, 0x21c8e8, 0x21c8ec, 0x21c91c, 0x21c920, 0x21c924, 0x21c928)
(a.out/'externals.txt').write_text('stub 0x201e20\nstub 0x1130a0\n'+''.join(f'native 0x{pc:x}\n' for pc in sites)+(f'native 0x{0x22f060:x}\n' if a.variant=='adapted' else ''))
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if line.split()[0]==f'{0x22f05c:08x}') if a.variant=='adapted' else '')
