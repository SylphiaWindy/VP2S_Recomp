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
data=a.source.read_bytes();patches=overlay_adaptations('mod001',data)
rows=[dict(Name='colour_copy_builder',Start=hex(A(0x2dbde0)),End=hex(A(0x2dc6f4))),
      dict(Name='source_dimensions',Start=hex(A(0x2c81d0)),End=hex(A(0x2c82b4))),
      dict(Name='copy_writer',Start=hex(A(0x2c76d0)),End=hex(A(0x2c81c4))),
      dict(Name='copy_producer',Start=hex(A(0x2dbdb0)),End=hex(A(0x2dbde0))),
      dict(Name='copy_completion',Start=hex(A(0x2dbd90)),End=hex(A(0x2dbdac))),
      dict(Name='dof_producer',Start=hex(A(0x2d9330)),End=hex(A(0x2d9360))),
      dict(Name='dof_completion',Start=hex(A(0x2d9310)),End=hex(A(0x2d932c))),
      dict(Name='feedback_builder',Start=hex(A(0x205ab0)),End=hex(A(0x20682c))),
      dict(Name='feedback_producer',Start=hex(A(0x205a80)),End=hex(A(0x205ab0))),
      dict(Name='feedback_completion',Start=hex(A(0x205a60)),End=hex(A(0x205a7c))),
      dict(Name='scene_completion',Start=hex(A(0x21c9a0)),End=hex(A(0x21ca50)))]
fixture,_=prepare(data,rows,{})
_,segments,_=elf_parts(data)
for row in rows:
    lo,hi=int(row['Start'],0),int(row['End'],0)
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    if any(int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e) for pc in range(lo,hi,4)):
        raise ValueError('unexpected vector operation in scalar colour-copy fixture')
main,_=prepare((a.source.parent/'main.elf').read_bytes(),[
    dict(Name='writer_finish',Start=hex(A(0x120d80)),End=hex(A(0x120e20))),
    dict(Name='writer_commit',Start=hex(A(0x120f70)),End=hex(A(0x120f94))),
    dict(Name='writer_current',Start=hex(A(0x120fa0)),End=hex(A(0x120fd4)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'helpers.elf').write_bytes(main)
sites=[A(0x2dbdd0), A(0x2d9350), A(0x205aa0), A(0x21c9dc), A(0x21c9e0), A(0x21c9e8), A(0x21c9ec), A(0x21ca1c), A(0x21ca20), A(0x21ca24), A(0x21ca28)]
if a.variant=='adapted':sites += [A(0x2dbde0), A(0x2dbeb4), A(0x2dc6c8), A(0x205ab0), A(0x206808)]
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in (A(0x112960), A(0x29d9b0), A(0x23da20), A(0x29d7c0), A(0x1130f0), A(0x112930), A(0x29dbb0))))
selected={'002dbdcc','002d934c','00205a9c'}
(a.out/'patches.txt').write_text(''.join(line+'\n' for line in patches.splitlines() if line.split()[0] in selected))
