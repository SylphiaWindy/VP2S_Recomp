"""Bound the original callback argument transforms before the unrelated call."""
import argparse,struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations,PARTICLE_CALLBACK_TRANSFORM_SITES
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod003',data);_,segments,_=elf_parts(data)
s=next(s for s in segments if s[0]==1 and s[2]<=0x415e10<0x415f94<=s[2]+s[4])
actual=[pc for pc in range(0x415e10,0x415ef8,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if actual!=list(PARTICLE_CALLBACK_TRANSFORM_SITES):raise ValueError('particle callback transform coverage mismatch')
changed=bytearray(data)
# Keep the real prologue/epilogue, branch around the separately audited callback.
struct.pack_into('<2I',changed,s[1]+0x415ef8-s[2],0x10000023,0)
fixture,_=prepare(changed,[dict(Name='particle_callback_transform',Start=hex(0x415e10),End=hex(0x415f94))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in (*actual,0x415f1c,0x415f20,0x415f60,0x415f64,0x415f78,0x415f80,0x415f84)))
