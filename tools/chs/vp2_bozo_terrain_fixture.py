"""Complete cached height-query CPU routine, with typed independent references."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=('reference','adapted'),required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='terrain_height',Start=hex(0x252d30),End=hex(0x253244))],{})
fixture=bytearray(fixture);_,segments,_=elf_parts(fixture)
s=next(s for s in segments if s[0]==1 and s[2]<=0x252d30<0x253244<=s[2]+s[4])
sites=[pc for pc in range(0x252d30,0x253244,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if sites!=[*range(0x252dc8,0x252e24,4),0x252edc,0x252ee0,0x252ee4,0x252eec,0x252ef0,0x252ef8]:raise ValueError('terrain numeric coverage mismatch')
bound=[]
for pc in sites:
    if a.variant=='reference' and pc not in (0x252e20,0x252ef8):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:bound.append(f'native 0x{pc:x}\n')
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(bound)+f'stub 0x{0x216d40:x}\n')
