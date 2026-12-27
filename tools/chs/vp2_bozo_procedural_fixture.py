"""Bounded scalar projection publication, retaining original transpose/copies."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='projection_publication',Start=hex(0x2480d0),End=hex(0x248184)),dict(Name='paired_point_builder',Start=hex(0x2475b0),End=hex(0x2479e8))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text('stub 0x120e90\nstub 0x120e60\n'+''.join(f'native 0x{pc:x}\n' for pc in (*range(0x248160,0x248170,4),0x2477c8,0x2477cc,0x2477d0,0x2477d4,0x2477d8,0x247818,0x24785c,0x247868,0x24786c,0x247874,0x247918,0x24791c)))
