"""Compile game coefficient initialization and sin/cos CPU result consumers."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations
from vp2_bozo_kernel import EULER_QUATERNION_SITES,POSITIVE_EULER_SITES,SQUAD_SITES
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
lo,hi=0x213ed0,0x213ff4
fixture,_=prepare(data,[dict(Name='squad',Start=hex(0x214b40),End=hex(0x214c08)),dict(Name='squad_interpolation',Start=hex(0x214c10),End=hex(0x214d3c)),dict(Name='sine_cosine',Start=hex(lo),End=hex(hi)),dict(Name='short_sine_cosine',Start=hex(0x214000),End=hex(0x21410c)),dict(Name='short_tangent',Start=hex(0x213da0),End=hex(0x213ec8)),dict(Name='short_cosine',Start=hex(0x214200),End=hex(0x2142d4)),dict(Name='full_sine',Start=hex(0x2142e0),End=hex(0x2143bc)),dict(Name='full_cosine',Start=hex(0x214110),End=hex(0x2141f4)),dict(Name='short_sine',Start=hex(0x2143c0),End=hex(0x21448c)),dict(Name='inverse_cosine',Start=hex(0x214d40),End=hex(0x214ff0)),dict(Name='three_sines',Start=hex(0x214ff0),End=hex(0x2150d0)),dict(Name='quaternion_interpolation',Start=hex(0x2150d0),End=hex(0x215298)),dict(Name='euler_quaternion',Start=hex(0x2161c0),End=hex(0x21662c)),dict(Name='positive_euler',Start=hex(0x2158c0),End=hex(0x215d40)),dict(Name='coefficients',Start=hex(0x35dc90),End=hex(0x35de90))],{})
_,segments,_=elf_parts(data);s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);sites=[]
for pc in range(lo,hi,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
for pc in range(0x213da0,0x213ec8,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
for pc in range(0x214000,0x21410c,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
for pc in range(0x214200,0x2142d4,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e) or pc==0x214288:sites.append(f'native 0x{pc:x}\n')
for pc in range(0x2143c0,0x21448c,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e) or pc==0x214440:sites.append(f'native 0x{pc:x}\n')
for pc in range(0x2142e0,0x2143bc,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e) or pc==0x214360:sites.append(f'native 0x{pc:x}\n')
for pc in range(0x214110,0x2141f4,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e) or pc==0x214198:sites.append(f'native 0x{pc:x}\n')
inverse_sites=[]
for pc in range(0x214d40,0x214ff0,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):inverse_sites.append(f'native 0x{pc:x}\n')
if len(inverse_sites)!=104:raise ValueError('inverse-cosine vector site coverage mismatch')
sites+=inverse_sites
for pc in range(0x2150d0,0x215298,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
triple_sites=[]
for pc in range(0x214ff0,0x2150d0,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):triple_sites.append(f'native 0x{pc:x}\n')
if len(triple_sites)!=8:raise ValueError('three-sine native site coverage mismatch')
sites+=triple_sites
bound={int(row.split()[1],16) for row in sites if row.startswith('native ')}
sites += [f'native 0x{pc:x}\n' for pc in EULER_QUATERNION_SITES]
bound.update(EULER_QUATERNION_SITES)
sites += [f'native 0x{pc:x}\n' for pc in POSITIVE_EULER_SITES]
bound.update(POSITIVE_EULER_SITES)
sites += [f'native 0x{pc:x}\n' for pc in SQUAD_SITES]
bound.update(SQUAD_SITES)
for section in elf_parts(fixture)[2]:
    if section[2]&6!=6:continue
    for offset in range(0,section[5],4):
        word=int.from_bytes(fixture[section[4]+offset:section[4]+offset+4],'little')
        if word>>26 in (0x12,0x36,0x3e) and section[3]+offset not in bound:
            raise ValueError(f'unbound trigonometric vector operation at {section[3]+offset:x}')
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(sites))
