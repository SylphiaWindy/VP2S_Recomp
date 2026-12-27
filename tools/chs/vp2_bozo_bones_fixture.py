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
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='bone_loop',Start=hex(0x2370dc),End=hex(0x2371d8)),
                       dict(Name='pair_distance',Start=hex(0x1fecc0),End=hex(0x1fed18)),
                       dict(Name='camera_scale_first',Start=hex(0x20f140),End=hex(0x20f180)),
                       dict(Name='camera_scale_second',Start=hex(0x20f180),End=hex(0x20f1c4)),
                       dict(Name='model_parameters',Start=hex(0x23c140),End=hex(0x23c1d8)),
                       dict(Name='inverse_selector',Start=hex(0x248460),End=hex(0x248524)),
                       dict(Name='column_inverse',Start=hex(0x216bb0),End=hex(0x216c60)),
                       dict(Name='point_direction',Start=hex(0x1fb5a0),End=hex(0x1fb6b8)),
                       dict(Name='object_transform0',Start=hex(0x1fb2f4),End=hex(0x1fb324)),
                       dict(Name='object_transform1',Start=hex(0x1fb4ec),End=hex(0x1fb51c)),
                       dict(Name='object_transform2',Start=hex(0x1fb77c),End=hex(0x1fb7ac)),
                       dict(Name='linear_transform0',Start=hex(0x1fb0e4),End=hex(0x1fb10c)),
                       dict(Name='linear_transform1',Start=hex(0x1fb1fc),End=hex(0x1fb224)),
                       dict(Name='linear_transform2',Start=hex(0x1fb32c),End=hex(0x1fb354)),
                       dict(Name='linear_transform3',Start=hex(0x1fb524),End=hex(0x1fb54c)),
                       dict(Name='motion_update',Start=hex(0x1fc8e0),End=hex(0x1fca3c)),
                       dict(Name='motion_setter',Start=hex(0x1fca40),End=hex(0x1fca54)),
                       dict(Name='position_pair',Start=hex(0x1fc760),End=hex(0x1fc8e0)),
                       dict(Name='box_local_fragment',Start=hex(0x1fbccc),End=hex(0x1fbcfc)),
                       dict(Name='box_clamp',Start=hex(0x1fbd60),End=hex(0x1fbea8)),
                       dict(Name='transposed_inverse',Start=hex(0x216c60),End=hex(0x216d3c)),
                       dict(Name='vector_leaf',Start=hex(0x216e50),End=hex(0x217208)),
                       dict(Name='angular_cosine',Start=hex(0x1fcbf8),End=hex(0x1fcd3c)),
                       dict(Name='angular_aligned_exit',Start=hex(0x1fcd48),End=hex(0x1fcd50)),
                       dict(Name='velocity_loop',Start=hex(0x1fe7a8),End=hex(0x1fe864)),
                       dict(Name='soft_position_pair',Start=hex(0x1fc5d0),End=hex(0x1fc758)),
                       dict(Name='collision_query',Start=hex(0x1fdd10),End=hex(0x1fdd90)),
                       dict(Name='segment_distance',Start=hex(0x211fa0),End=hex(0x21284c)),
                       dict(Name='collision_normal',Start=hex(0x1fc4b0),End=hex(0x1fc5c8)),
                       dict(Name='collision_response',Start=hex(0x1fbf30),End=hex(0x1fc080)),
                       dict(Name='physics_response_fragment',Start=hex(0x1fdf08),End=hex(0x1fdf30)),
                       dict(Name='point_segment_distance',Start=hex(0x211eb0),End=hex(0x211f94)),
                       dict(Name='plane_contact',Start=hex(0x1fbeb0),End=hex(0x1fbf30)),
                       dict(Name='plane_caller_fragment',Start=hex(0x1fe0e0),End=hex(0x1fe164))],{})
fixture=bytearray(fixture);_,segments,_=elf_parts(fixture)
s=next(s for s in segments if s[0]==1 and s[2]<=0x2370dc<0x2371d8<=s[2]+s[4])
at=s[1]+0x2371d0-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
sites=[]
for row in overlay_native_sites('mod001',data).splitlines():
    pc=int(row.split()[1],16)
    if not 0x2370dc<=pc<0x2371d0:continue
    if a.variant=='reference' and pc not in (0x237184,0x2371bc):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(row+'\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fecc0<0x1fed18<=s[2]+s[4])
at=s[1]+0x1fed10-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
for pc in range(0x1fecd4,0x1fed00,4):
    if a.variant=='reference' and pc!=0x1fecfc:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
for lo,hi,final,exit in ((0x20f140,0x20f180,0x20f16c,0x20f178),(0x20f180,0x20f1c4,0x20f1ac,0x20f1bc)):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=s[1]+exit-s[2];fixture[at:at+4]=(0x03e00008).to_bytes(4,'little')
    if exit==0x20f1bc:fixture[at+4:at+8]=bytes(4)
    for pc in range(lo+8,exit if exit==0x20f1bc else hi,4):
        if pc==exit:continue
        if a.variant=='reference' and pc!=final:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x23c140<0x23c1d8<=s[2]+s[4])
at=s[1]+0x23c1d0-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
for begin,end,final in ((0x23c158,0x23c16c,0x23c170),(0x23c190,0x23c1a4,0x23c1a8),(0x23c1bc,0x23c1c8,0x23c1c8)):
    for pc in (*range(begin,end,4),final):
        if a.variant=='reference' and pc!=final:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x248460<0x248524<=s[2]+s[4])
for pc in (0x248470, 0x248474, 0x248478, 0x248480, 0x2484a4, 0x2484a8, 0x2484ac, 0x2484b4):
    if a.variant=='reference' and pc!=0x2484b4:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
sites += [f'native 0x{0x216bb0:x}\n', f'native 0x{0x216e50:x}\n']
for pc in range(0x216e50, 0x217208, 4):
    if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4], 'little') >> 26 in (0x12, 0x36, 0x3e) and pc != 0x216e50:
        sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x216bb0<0x216c60<=s[2]+s[4])
for pc in (*range(0x216c34,0x216c58,4),0x216c5c):
    if a.variant=='reference' and pc!=0x216c5c:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fb5a0<0x1fb6b8<=s[2]+s[4])
for pc in range(0x1fb668,0x1fb6a4,4):
    if a.variant=='reference' and pc!=0x1fb69c:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
sites.append(f'stub 0x{0x171f00:x}\n')
for lo,final in ((0x1fb2f4,0x1fb318),(0x1fb4ec,0x1fb510),(0x1fb77c,0x1fb7a0),(0x1fbccc,0x1fbcf0),
                 (0x1fb0e4,0x1fb100),(0x1fb1fc,0x1fb218),(0x1fb32c,0x1fb348),(0x1fb524,0x1fb540)):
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
o=next(s for s in overlay_segments if s[0]==1 and s[2]<=0x37a2d0<0x37a2e4<=s[2]+s[4])
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fc8e0<0x1fca54<=s[2]+s[4])
at=s[1]+0x1fca40-s[2];start=o[1]+0x37a2d0-o[2];fixture[at:at+20]=overlay[start:start+20]
for pc in (0x1fc990, 0x1fc99c, 0x1fc9a0, 0x1fc9a4, 0x1fc9a8, 0x1fc9ac, 0x1fc9c4, 0x1fc9d8, 0x1fc9dc, 0x1fc9fc, 0x1fca00, 0x1fca04, 0x1fca08, 0x1fca24):
    if a.variant=='reference' and pc not in (0x1fca08,0x1fca24):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
pair_sites=(0x1fc76c, 0x1fc770, 0x1fc798, 0x1fc7a0, 0x1fc7a4, 0x1fc7a8, 0x1fc7ac, 0x1fc7b4, 0x1fc7f8, 0x1fc7fc, 0x1fc800, 0x1fc808, 0x1fc80c, 0x1fc848, 0x1fc850, 0x1fc870, 0x1fc874, 0x1fc878, 0x1fc87c, 0x1fc880, 0x1fc884, 0x1fc88c, 0x1fc8ac, 0x1fc8b8, 0x1fc8bc, 0x1fc8c0, 0x1fc8c4, 0x1fc8c8, 0x1fc8cc, 0x1fc8d0)
# Fail closed if any vector arithmetic/transfer escaped the audited bindings.
actual={pc for pc in range(0x1fc760,0x1fc8e0,4)
        if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)}
if actual!=set(pair_sites):raise ValueError('position-pair vector site coverage mismatch')
for pc in pair_sites:
    if a.variant=='reference' and pc not in (0x1fc808,0x1fc884,0x1fc8cc):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
soft_sites=[pc for pc in range(0x1fc5d0,0x1fc758,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(soft_sites)!=30:raise ValueError('soft position-pair vector site coverage mismatch')
for pc in soft_sites:
    if a.variant=='reference' and pc not in (0x1fc69c,0x1fc6f8,0x1fc744):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
for lo,final in ((0x1fbd6c,0x1fbd90),(0x1fbe78,0x1fbe9c)):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<final+4<=s[2]+s[4])
    for pc in range(lo,final+4,4):
        if a.variant=='reference' and pc!=final:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:sites.append(f'native 0x{pc:x}\n')
for pc in (*range(0x216ca4,0x216cc0,4),0x216d04):
    s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
    if a.variant=='reference' and pc!=0x216d04:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fcbf8<0x1fcd50<=s[2]+s[4])
for exit in (0x1fcd34,0x1fcd48):
    at=s[1]+exit-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
angular_sites=[pc for pc in range(0x1fcc08,0x1fcd34,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(angular_sites)!=63:raise ValueError('angular cosine/quaternion/composition vector site coverage mismatch')
for pc in angular_sites:
    if a.variant=='reference' and pc not in (0x1fccac,0x1fccf0,0x1fcd30):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fe7a8<0x1fe864<=s[2]+s[4])
at=s[1]+0x1fe85c-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
velocity_sites=[pc for pc in range(0x1fe7a8,0x1fe85c,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(velocity_sites)!=8:raise ValueError('velocity loop vector site coverage mismatch')
for pc in velocity_sites:
    if a.variant=='reference' and pc!=0x1fe834:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fdd10<0x1fdd90<=s[2]+s[4])
at=s[1]+0x1fdd88-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
query_sites=[pc for pc in range(0x1fdd10,0x1fdd88,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(query_sites)!=14:raise ValueError('collision query vector site coverage mismatch')
for pc in query_sites:
    if a.variant=='reference' and pc!=0x1fdd6c:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x211fa0<0x21284c<=s[2]+s[4])
segment_sites=[pc for pc in range(0x211fa0,0x21284c,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(segment_sites)!=44:raise ValueError('segment distance vector site coverage mismatch')
for pc in segment_sites:
    if a.variant=='reference' and pc not in (0x21201c,0x212020,0x212028,0x212030,0x21203c,0x212044,0x21204c,0x212088,0x212090,0x212098):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fc4b0<0x1fc5c8<=s[2]+s[4])
normal_sites=[pc for pc in range(0x1fc4b0,0x1fc5c8,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(normal_sites)!=18:raise ValueError('collision normal vector site coverage mismatch')
for pc in normal_sites:
    if a.variant=='reference' and pc!=0x1fc590:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fdf08<0x1fdf30<=s[2]+s[4])
at=s[1]+0x1fdf24-s[2];fixture[at:at+12]=(0x3c1f0017).to_bytes(4,'little')+(0x03e00008).to_bytes(4,'little')+bytes(4)
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fbf30<0x1fc080<=s[2]+s[4])
response_sites=[pc for pc in range(0x1fbf30,0x1fc080,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(response_sites)!=31:raise ValueError('collision response vector site coverage mismatch')
for pc in response_sites:
    if a.variant=='reference' and pc not in (0x1fbfc4,0x1fc028,0x1fc074):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x211eb0<0x211f94<=s[2]+s[4])
point_segment_sites=[pc for pc in range(0x211eb0,0x211f94,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(point_segment_sites)!=25:raise ValueError('point/segment vector site coverage mismatch')
for pc in point_segment_sites:
    if a.variant=='reference' and pc not in (0x211ee8,0x211f20,0x211f64,0x211f84):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fe0e0<0x1fe164<=s[2]+s[4])
at=s[1]+0x1fe158-s[2];fixture[at:at+12]=(0x3c1f0017).to_bytes(4,'little')+(0x03e00008).to_bytes(4,'little')+bytes(4)
s=next(s for s in segments if s[0]==1 and s[2]<=0x1fbeb0<0x1fbf30<=s[2]+s[4])
plane_sites=[pc for pc in range(0x1fbeb0,0x1fbf30,4) if int.from_bytes(fixture[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
if len(plane_sites)!=14:raise ValueError('plane contact vector site coverage mismatch')
for pc in plane_sites:
    if a.variant=='reference' and pc not in (0x1fbef0,0x1fbf10):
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
