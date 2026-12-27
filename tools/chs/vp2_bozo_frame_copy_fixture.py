"""Compile the complete scalar DOF colour-source builder and real completion.

Transport is excluded in both fixtures. The reference has a bounded semantic
publication before enqueue; the adapted caller validates the native image owner.
Original main-image writer helpers execute as separately compiled functions.
"""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=['original','adapted'],required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=overlay_adaptations('mod001',data)
rows=[dict(Name='colour_copy_builder',Start=hex(0x2dbca0),End=hex(0x2dc5b4)),
      dict(Name='source_dimensions',Start=hex(0x2c8090),End=hex(0x2c8174)),
      dict(Name='copy_writer',Start=hex(0x2c7590),End=hex(0x2c8084)),
      dict(Name='copy_producer',Start=hex(0x2dbc70),End=hex(0x2dbca0)),
      dict(Name='copy_completion',Start=hex(0x2dbc50),End=hex(0x2dbc6c)),
      dict(Name='dof_producer',Start=hex(0x2d91f0),End=hex(0x2d9220)),
      dict(Name='dof_completion',Start=hex(0x2d91d0),End=hex(0x2d91ec)),
      dict(Name='feedback_builder',Start=hex(0x2059b0),End=hex(0x20672c)),
      dict(Name='feedback_producer',Start=hex(0x205980),End=hex(0x2059b0)),
      dict(Name='feedback_completion',Start=hex(0x205960),End=hex(0x20597c)),
      dict(Name='scene_completion',Start=hex(0x21c8a0),End=hex(0x21c950))]
fixture,_=prepare(data,rows,{})
_,segments,_=elf_parts(data)
for row in rows:
    lo,hi=int(row['Start'],0),int(row['End'],0)
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    if any(int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e) for pc in range(lo,hi,4)):
        raise ValueError('unexpected vector operation in scalar colour-copy fixture')
main,_=prepare((a.source.parent/'main.elf').read_bytes(),[
    dict(Name='writer_finish',Start=hex(0x120c70),End=hex(0x120d10)),
    dict(Name='writer_commit',Start=hex(0x120e60),End=hex(0x120e84)),
    dict(Name='writer_current',Start=hex(0x120e90),End=hex(0x120ec4))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'helpers.elf').write_bytes(main)
sites=[0x2dbc90, 0x2d9210, 0x2059a0, 0x21c8dc, 0x21c8e0, 0x21c8e8, 0x21c8ec, 0x21c91c, 0x21c920, 0x21c924, 0x21c928]
if a.variant=='adapted':sites += [0x2dbca0, 0x2dbd74, 0x2dc588, 0x2059b0, 0x206708]
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in (0x112910, 0x29d8b0, 0x23d920, 0x29d6c0, 0x1130a0, 0x1128e0, 0x29dab0)))
selected={'002dbdcc','002d934c','00205a9c'}
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if line.split()[0] in selected))
