"""Private scalar bone loop with typed numeric oracle boundaries."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=('reference','adapted'),required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations,overlay_native_sites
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
fixture,_=prepare(data,[dict(Name='bone_loop',Start=hex(A(0x2371dc)),End=hex(A(0x2372d8))),
                       dict(Name='pair_distance',Start=hex(A(0x1fedc0)),End=hex(A(0x1fee18))),
                       dict(Name='camera_scale_first',Start=hex(A(0x20f240)),End=hex(A(0x20f280))),
                       dict(Name='camera_scale_second',Start=hex(A(0x20f280)),End=hex(A(0x20f2c4))),
                       dict(Name='model_parameters',Start=hex(A(0x23c240)),End=hex(A(0x23c2d8))),
                       dict(Name='inverse_selector',Start=hex(A(0x248560)),End=hex(A(0x248624))),
                       dict(Name='column_inverse',Start=hex(A(0x216cb0)),End=hex(A(0x216d60))),
                       dict(Name='point_direction',Start=hex(A(0x1fb6a0)),End=hex(A(0x1fb7b8))),
                       dict(Name='object_transform0',Start=hex(A(0x1fb3f4)),End=hex(A(0x1fb424))),
                       dict(Name='object_transform1',Start=hex(A(0x1fb5ec)),End=hex(A(0x1fb61c))),
                       dict(Name='object_transform2',Start=hex(A(0x1fb87c)),End=hex(A(0x1fb8ac))),
                       dict(Name='linear_transform0',Start=hex(A(0x1fb1e4)),End=hex(A(0x1fb20c))),
                       dict(Name='linear_transform1',Start=hex(A(0x1fb2fc)),End=hex(A(0x1fb324))),
                       dict(Name='linear_transform2',Start=hex(A(0x1fb42c)),End=hex(A(0x1fb454))),
                       dict(Name='linear_transform3',Start=hex(A(0x1fb624)),End=hex(A(0x1fb64c))),
                       dict(Name='motion_update',Start=hex(A(0x1fc9e0)),End=hex(A(0x1fcb3c))),
                       dict(Name='motion_setter',Start=hex(A(0x1fcb40)),End=hex(A(0x1fcb54))),
                       dict(Name='position_pair',Start=hex(A(0x1fc860)),End=hex(A(0x1fc9e0))),
                       dict(Name='box_local_fragment',Start=hex(A(0x1fbdcc)),End=hex(A(0x1fbdfc))),
                       dict(Name='box_clamp',Start=hex(A(0x1fbe60)),End=hex(A(0x1fbfa8))),
                       dict(Name='transposed_inverse',Start=hex(A(0x216d60)),End=hex(A(0x216e3c))),
                       dict(Name='vector_leaf',Start=hex(A(0x216f50)),End=hex(A(0x217308))),
                       dict(Name='angular_cosine',Start=hex(A(0x1fccf8)),End=hex(A(0x1fce3c))),
                       dict(Name='angular_aligned_exit',Start=hex(A(0x1fce48)),End=hex(A(0x1fce50))),
                       dict(Name='velocity_loop',Start=hex(A(0x1fe8a8)),End=hex(A(0x1fe964))),
                       dict(Name='soft_position_pair',Start=hex(A(0x1fc6d0)),End=hex(A(0x1fc858))),
                       dict(Name='collision_query',Start=hex(A(0x1fde10)),End=hex(A(0x1fde90))),
                       dict(Name='segment_distance',Start=hex(A(0x2120a0)),End=hex(A(0x21294c))),
                       dict(Name='collision_normal',Start=hex(A(0x1fc5b0)),End=hex(A(0x1fc6c8))),
                       dict(Name='collision_response',Start=hex(A(0x1fc030)),End=hex(A(0x1fc180))),
                       dict(Name='physics_response_fragment',Start=hex(A(0x1fe008)),End=hex(A(0x1fe030))),
                       dict(Name='point_segment_distance',Start=hex(A(0x211fb0)),End=hex(A(0x212094))),
                       dict(Name='plane_contact',Start=hex(A(0x1fbfb0)),End=hex(A(0x1fc030))),
                       dict(Name='plane_caller_fragment',Start=hex(A(0x1fe1e0)),End=hex(A(0x1fe264)))],{})
fixture=bytearray(fixture);_,segments,_=elf_parts(fixture)
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x2371dc)<A(0x2372d8)<=s[2]+s[4])
at=s[1]+A(0x2372d0)-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
sites=[]
for row in overlay_native_sites('mod001',data).splitlines():
    pc=int(row.split()[1],16)
    if not A(0x2371dc)<=pc<A(0x2372d0):continue
    if a.variant=='reference' and pc not in (A(0x237284),A(0x2372bc)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(row+'\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fedc0)<A(0x1fee18)<=s[2]+s[4])
at=s[1]+A(0x1fee10)-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
for pc in range(A(0x1fedd4),A(0x1fee00),4):
    if a.variant=='reference' and pc!=A(0x1fedfc):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
for lo,hi,final,exit in ((A(0x20f240),A(0x20f280),A(0x20f26c),A(0x20f278)),(A(0x20f280),A(0x20f2c4),A(0x20f2ac),A(0x20f2bc))):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=s[1]+exit-s[2];fixture[at:at+4]=(0x03e00008).to_bytes(4,'little')
    if exit==A(0x20f2bc):fixture[at+4:at+8]=bytes(4)
    for pc in range(lo+8,exit if exit==A(0x20f2bc) else hi,4):
        if pc==exit:continue
        if a.variant=='reference' and pc!=final:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x23c240)<A(0x23c2d8)<=s[2]+s[4])
at=s[1]+A(0x23c2d0)-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
for begin,end,final in ((A(0x23c258),A(0x23c26c),A(0x23c270)),(A(0x23c290),A(0x23c2a4),A(0x23c2a8)),(A(0x23c2bc),A(0x23c2c8),A(0x23c2c8))):
    for pc in (*range(begin,end,4),final):
        if a.variant=='reference' and pc!=final:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x248560)<A(0x248624)<=s[2]+s[4])
for pc in (A(0x248570), A(0x248574), A(0x248578), A(0x248580), A(0x2485a4), A(0x2485a8), A(0x2485ac), A(0x2485b4)):
    if a.variant=='reference' and pc!=A(0x2485b4):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
sites += [f'native 0x{A(0x216cb0):x}\n', f'native 0x{A(0x216f50):x}\n']
for pc in range(A(0x216f50), A(0x217308), 4):
    if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4], 'little') >> 26 in (0x12, 0x36, 0x3e) and pc != A(0x216f50):
        sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x216cb0)<A(0x216d60)<=s[2]+s[4])
for pc in (*range(A(0x216d34),A(0x216d58),4),A(0x216d5c)):
    if a.variant=='reference' and pc!=A(0x216d5c):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fb6a0)<A(0x1fb7b8)<=s[2]+s[4])
for pc in range(A(0x1fb768),A(0x1fb7a4),4):
    if a.variant=='reference' and pc!=A(0x1fb79c):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
sites.append(f'stub 0x{A(0x172000):x}\n')
for lo,final in ((A(0x1fb3f4),A(0x1fb418)),(A(0x1fb5ec),A(0x1fb610)),(A(0x1fb87c),A(0x1fb8a0)),(A(0x1fbdcc),A(0x1fbdf0)),
                 (A(0x1fb1e4),A(0x1fb200)),(A(0x1fb2fc),A(0x1fb318)),(A(0x1fb42c),A(0x1fb448)),(A(0x1fb624),A(0x1fb640))):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<final+12<=s[2]+s[4])
    at=s[1]+final+4-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    for pc in range(lo,final+4,4):
        if a.variant=='reference' and pc!=final:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:sites.append(f'native 0x{pc:x}\n')
# This scalar leaf has no PC-relative instructions. Relocate its unchanged
# five words into a private fixture section; production keeps its real address.
overlay=(a.source.parent/'mod003.elf').read_bytes();overlay_adaptations('mod003',overlay)
_,overlay_segments,_=elf_parts(overlay)
o=next(s for s in overlay_segments if s[0]==1 and s[2]<=A(0x3749f0)<A(0x374a04)<=s[2]+s[4])
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fc9e0)<A(0x1fcb54)<=s[2]+s[4])
at=s[1]+A(0x1fcb40)-s[2];start=o[1]+A(0x3749f0)-o[2];fixture[at:at+20]=overlay[start:start+20]
for pc in (A(0x1fca90), A(0x1fca9c), A(0x1fcaa0), A(0x1fcaa4), A(0x1fcaa8), A(0x1fcaac), A(0x1fcac4), A(0x1fcad8), A(0x1fcadc), A(0x1fcafc), A(0x1fcb00), A(0x1fcb04), A(0x1fcb08), A(0x1fcb24)):
    if a.variant=='reference' and pc not in (A(0x1fcb08),A(0x1fcb24)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
pair_sites=(A(0x1fc86c), A(0x1fc870), A(0x1fc898), A(0x1fc8a0), A(0x1fc8a4), A(0x1fc8a8), A(0x1fc8ac), A(0x1fc8b4), A(0x1fc8f8), A(0x1fc8fc), A(0x1fc900), A(0x1fc908), A(0x1fc90c), A(0x1fc948), A(0x1fc950), A(0x1fc970), A(0x1fc974), A(0x1fc978), A(0x1fc97c), A(0x1fc980), A(0x1fc984), A(0x1fc98c), A(0x1fc9ac), A(0x1fc9b8), A(0x1fc9bc), A(0x1fc9c0), A(0x1fc9c4), A(0x1fc9c8), A(0x1fc9cc), A(0x1fc9d0))
# Fail closed if any vector arithmetic/transfer escaped the audited bindings.
actual={pc for pc in range(A(0x1fc860),A(0x1fc9e0),4)
        if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)}
if actual!=set(pair_sites):raise ValueError('position-pair vector site coverage mismatch')
for pc in pair_sites:
    if a.variant=='reference' and pc not in (A(0x1fc908),A(0x1fc984),A(0x1fc9cc)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
soft_sites=[pc for pc in range(A(0x1fc6d0),A(0x1fc858),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(soft_sites)!=30:raise ValueError('soft position-pair vector site coverage mismatch')
for pc in soft_sites:
    if a.variant=='reference' and pc not in (A(0x1fc79c),A(0x1fc7f8),A(0x1fc844)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
for lo,final in ((A(0x1fbe6c),A(0x1fbe90)),(A(0x1fbf78),A(0x1fbf9c))):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<final+4<=s[2]+s[4])
    for pc in range(lo,final+4,4):
        if a.variant=='reference' and pc!=final:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:sites.append(f'native 0x{pc:x}\n')
for pc in (*range(A(0x216da4),A(0x216dc0),4),A(0x216e04)):
    s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
    if a.variant=='reference' and pc!=A(0x216e04):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fccf8)<A(0x1fce50)<=s[2]+s[4])
for exit in (A(0x1fce34),A(0x1fce48)):
    at=s[1]+exit-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
angular_sites=[pc for pc in range(A(0x1fcd08),A(0x1fce34),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(angular_sites)!=63:raise ValueError('angular cosine/quaternion/composition vector site coverage mismatch')
for pc in angular_sites:
    if a.variant=='reference' and pc not in (A(0x1fcdac),A(0x1fcdf0),A(0x1fce30)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fe8a8)<A(0x1fe964)<=s[2]+s[4])
at=s[1]+A(0x1fe95c)-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
velocity_sites=[pc for pc in range(A(0x1fe8a8),A(0x1fe95c),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(velocity_sites)!=8:raise ValueError('velocity loop vector site coverage mismatch')
for pc in velocity_sites:
    if a.variant=='reference' and pc!=A(0x1fe934):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fde10)<A(0x1fde90)<=s[2]+s[4])
at=s[1]+A(0x1fde88)-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
query_sites=[pc for pc in range(A(0x1fde10),A(0x1fde88),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(query_sites)!=14:raise ValueError('collision query vector site coverage mismatch')
for pc in query_sites:
    if a.variant=='reference' and pc!=A(0x1fde6c):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x2120a0)<A(0x21294c)<=s[2]+s[4])
segment_sites=[pc for pc in range(A(0x2120a0),A(0x21294c),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(segment_sites)!=44:raise ValueError('segment distance vector site coverage mismatch')
for pc in segment_sites:
    if a.variant=='reference' and pc not in (A(0x21211c),A(0x212120),A(0x212128),A(0x212130),A(0x21213c),A(0x212144),A(0x21214c),A(0x212188),A(0x212190),A(0x212198)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fc5b0)<A(0x1fc6c8)<=s[2]+s[4])
normal_sites=[pc for pc in range(A(0x1fc5b0),A(0x1fc6c8),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(normal_sites)!=18:raise ValueError('collision normal vector site coverage mismatch')
for pc in normal_sites:
    if a.variant=='reference' and pc!=A(0x1fc690):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fe008)<A(0x1fe030)<=s[2]+s[4])
at=s[1]+A(0x1fe024)-s[2];fixture[at:at+12]=(0x3c1f0017).to_bytes(4,'little')+(0x03e00008).to_bytes(4,'little')+bytes(4)
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fc030)<A(0x1fc180)<=s[2]+s[4])
response_sites=[pc for pc in range(A(0x1fc030),A(0x1fc180),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(response_sites)!=31:raise ValueError('collision response vector site coverage mismatch')
for pc in response_sites:
    if a.variant=='reference' and pc not in (A(0x1fc0c4),A(0x1fc128),A(0x1fc174)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x211fb0)<A(0x212094)<=s[2]+s[4])
point_segment_sites=[pc for pc in range(A(0x211fb0),A(0x212094),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(point_segment_sites)!=25:raise ValueError('point/segment vector site coverage mismatch')
for pc in point_segment_sites:
    if a.variant=='reference' and pc not in (A(0x211fe8),A(0x212020),A(0x212064),A(0x212084)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fe1e0)<A(0x1fe264)<=s[2]+s[4])
at=s[1]+A(0x1fe258)-s[2];fixture[at:at+12]=(0x3c1f0017).to_bytes(4,'little')+(0x03e00008).to_bytes(4,'little')+bytes(4)
s=next(s for s in segments if s[0]==1 and s[2]<=A(0x1fbfb0)<A(0x1fc030)<=s[2]+s[4])
plane_sites=[pc for pc in range(A(0x1fbfb0),A(0x1fc030),4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(plane_sites)!=14:raise ValueError('plane contact vector site coverage mismatch')
for pc in plane_sites:
    if a.variant=='reference' and pc not in (A(0x1fbff0),A(0x1fc010)):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
bound={int(row.split()[1],16) for row in sites if row.startswith('native ')}
_,_,code_sections=elf_parts(fixture)
for section in code_sections:
    if section[2]&6!=6:continue
    for offset in range(0,section[5],4):
        word=int.from_bytes(fixture[section[4]+offset:section[4]+offset+4],'little')
        if word>>26 in (0x12,0x36,0x3e) and section[3]+offset not in bound:
            raise ValueError(f'unbound fixture vector operation at {section[3]+offset:x}')
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(''.join(sites))
