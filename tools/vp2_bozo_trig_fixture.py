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
data=a.source.read_bytes();overlay_adaptations('mod001',data)
lo,hi=0x213fd0,0x2140f4
fixture,_=prepare(data,[dict(Name='squad',Start=hex(A(0x214c40)),End=hex(A(0x214d08))),dict(Name='squad_interpolation',Start=hex(A(0x214d10)),End=hex(A(0x214e3c))),dict(Name='sine_cosine',Start=hex(lo),End=hex(hi)),dict(Name='short_sine_cosine',Start=hex(A(0x214100)),End=hex(A(0x21420c))),dict(Name='short_tangent',Start=hex(A(0x213ea0)),End=hex(A(0x213fc8))),dict(Name='short_cosine',Start=hex(A(0x214300)),End=hex(A(0x2143d4))),dict(Name='full_sine',Start=hex(A(0x2143e0)),End=hex(A(0x2144bc))),dict(Name='full_cosine',Start=hex(A(0x214210)),End=hex(A(0x2142f4))),dict(Name='short_sine',Start=hex(A(0x2144c0)),End=hex(A(0x21458c))),dict(Name='inverse_cosine',Start=hex(A(0x214e40)),End=hex(A(0x2150f0))),dict(Name='three_sines',Start=hex(A(0x2150f0)),End=hex(A(0x2151d0))),dict(Name='quaternion_interpolation',Start=hex(A(0x2151d0)),End=hex(A(0x215398))),dict(Name='euler_quaternion',Start=hex(A(0x2162c0)),End=hex(A(0x21672c))),dict(Name='positive_euler',Start=hex(A(0x2159c0)),End=hex(A(0x215e40))),dict(Name='coefficients',Start=hex(A(0x358490)),End=hex(A(0x358690)))],{})
_,segments,_=elf_parts(data);s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);sites=[]
for pc in range(lo,hi,4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
for pc in range(A(0x213ea0),A(0x213fc8),4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
for pc in range(A(0x214100),A(0x21420c),4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
for pc in range(A(0x214300),A(0x2143d4),4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e) or pc==0x214388:sites.append(f'native 0x{pc:x}\n')
for pc in range(A(0x2144c0),A(0x21458c),4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e) or pc==0x214540:sites.append(f'native 0x{pc:x}\n')
for pc in range(A(0x2143e0),A(0x2144bc),4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e) or pc==0x214460:sites.append(f'native 0x{pc:x}\n')
for pc in range(A(0x214210),A(0x2142f4),4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e) or pc==0x214298:sites.append(f'native 0x{pc:x}\n')
inverse_sites=[]
for pc in range(A(0x214e40),A(0x2150f0),4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):inverse_sites.append(f'native 0x{pc:x}\n')
if len(inverse_sites)!=104:raise ValueError('inverse-cosine vector site coverage mismatch')
sites+=inverse_sites
for pc in range(A(0x2151d0),A(0x215398),4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
triple_sites=[]
for pc in range(A(0x2150f0),A(0x2151d0),4):
    word=int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')
    if word>>26 in (0x12,0x36,0x3e):triple_sites.append(f'native 0x{pc:x}\n')
if len(triple_sites)!=8:raise ValueError('three-sine native site coverage mismatch')
sites+=triple_sites
bound={int(row.split()[1],16) for row in sites if row.startswith('native ')}
sites += []
bound.update(EULER_QUATERNION_SITES)
sites += []
bound.update(POSITIVE_EULER_SITES)
sites += []
bound.update(SQUAD_SITES)
for section in elf_parts(fixture)[2]:
    if section[2]&6!=6:continue
    for offset in range(0,section[5],4):
        word=int.from_bytes(fixture[section[4]+offset:section[4]+offset+4],'little')
        if word>>26 in (0x12,0x36,0x3e) and section[3]+offset not in bound:
            raise ValueError(f'unbound trigonometric vector operation at {section[3]+offset:x}')
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(sites))
