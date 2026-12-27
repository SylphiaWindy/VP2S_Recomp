"""Compile the original scalar field-distance builder and record consumers."""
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
data=a.source.read_bytes();overlay_adaptations('mod003',data)
fixture,_=prepare(data,[dict(Name='field_distance',Start=hex(0x37e0d8),End=hex(0x37e1a0)),
                       dict(Name='automatic_camera_distance',Start=hex(0x37d4f0),End=hex(0x37d5f0)),
                       dict(Name='movement_distance',Start=hex(0x3cb548),End=hex(0x3cb610)),
                       dict(Name='camera_distance',Start=hex(0x380cd0),End=hex(0x380d50)),
                       dict(Name='setup_distance',Start=hex(0x387788),End=hex(0x387824)),
                       dict(Name='box_sphere',Start=hex(0x385200),End=hex(0x385314)),
                       dict(Name='enclosing_distance',Start=hex(0x38512c),End=hex(0x3851b0)),
                       dict(Name='model_colour',Start=hex(0x442480),End=hex(0x44255c)),
                       dict(Name='field_rotation',Start=hex(0x37e9f8),End=hex(0x37ea64)),
                       dict(Name='movement_rotation',Start=hex(0x3858e8),End=hex(0x385948)),
                       dict(Name='movement_step',Start=hex(0x385dc0),End=hex(0x385f08)),
                       dict(Name='movement_step_second',Start=hex(0x385fa0),End=hex(0x3860e8)),
                       dict(Name='object_rotation',Start=hex(0x3a4ad8),End=hex(0x3a4b6c)),
                       dict(Name='object_compose',Start=hex(0x3a48ac),End=hex(0x3a4ab4)),
                       dict(Name='vector_439258',Start=hex(0x43e458),End=hex(0x43e484)),
                       dict(Name='vector_439880',Start=hex(0x43ea80),End=hex(0x43eaac)),
                       dict(Name='vector_439ba8',Start=hex(0x43eda8),End=hex(0x43edd4)),
                       dict(Name='vector_439bd8',Start=hex(0x43edd8),End=hex(0x43ee04)),
                       dict(Name='vector_439c54',Start=hex(0x43ee54),End=hex(0x43ee74)),
                       dict(Name='vector_3cdc84',Start=hex(0x3d34b4),End=hex(0x3d34e0)),
                       dict(Name='vector_42c6c8',Start=hex(0x4318f8),End=hex(0x431924)),
                       dict(Name='record_length_3d0514',Start=hex(0x3d5d44),End=hex(0x3d5d70)),
                       dict(Name='stack_length_42d390',Start=hex(0x4325c0),End=hex(0x4325ec)),
                       dict(Name='approach_length',Start=hex(0x3f484c),End=hex(0x3f4878)),
                       dict(Name='approach_clamp',Start=hex(0x3f4898),End=hex(0x3f48d0)),
                       dict(Name='approach_project',Start=hex(0x3f48d0),End=hex(0x3f493c)),
                       dict(Name='approach_dot_a',Start=hex(0x3f4940),End=hex(0x3f4960)),
                       dict(Name='approach_dot_b',Start=hex(0x3f4984),End=hex(0x3f49a4)),
                       dict(Name='row_dot',Start=hex(0x4165c0),End=hex(0x416620)),
                       dict(Name='action_update',Start=hex(0x417e70),End=hex(0x418038)),
                       dict(Name='animation_parameter',Start=hex(0x44b720),End=hex(0x44b818)),
                       dict(Name='animation_movement',Start=hex(0x44b820),End=hex(0x44bd8c))],{})
fixture=bytearray(fixture);_,segments,_=elf_parts(fixture)
s=next(s for s in segments if s[0]==1 and s[2]<=0x3858e8<0x385948<=s[2]+s[4])
# Tail-call the retained real row-product consumer while keeping the fixture's
# original return address. Only private test code changes this JAL into J.
at=s[1]+0x385940-s[2];fixture[at:at+4]=(0x08105970).to_bytes(4,'little')
movement_sites=[]
for pc in (0x3858ec, 0x3858f4, 0x385924, 0x38592c, 0x385930, 0x385934):
    if a.variant=='original' and pc!=0x38592c:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:movement_sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x3a4ad8<0x3a4b6c<=s[2]+s[4])
for pc in (0x3a4adc, 0x3a4ae4, 0x3a4b20, 0x3a4b28, 0x3a4b2c, 0x3a4b30):
    if a.variant=='original' and pc!=0x3a4b28:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:movement_sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x3a48ac<0x3a4ab4<=s[2]+s[4])
for pc in range(0x3a48ac,0x3a4ab4,4):
    at=s[1]+pc-s[2];word=int.from_bytes(fixture[at:at+4],'little')
    if word>>26 not in (0x12,0x36,0x3e):continue
    if a.variant=='original' and pc not in (0x3a493c,0x3a49a0,0x3a4a28,0x3a4a8c):fixture[at:at+4]=bytes(4)
    else:movement_sites.append(f'native 0x{pc:x}\n')
# mod003 439180 vector blocks: each span returns right after its store.
for lo,stop,result in ((0x43e458,0x43e47c,0x43e478),(0x43ea80,0x43eaa4,0x43eaa0),(0x43eda8,0x43edcc,0x43edc8),(0x43edd8,0x43edfc,0x43edf8),(0x43ee54,0x43ee6c,0x43ee68),(0x3d34b4,0x3d34d8,0x3d34d4),(0x4318f8,0x43191c,0x431918)):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<stop+8<=s[2]+s[4])
    at=s[1]+stop-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    for pc in range(lo,stop,4):
        if a.variant=='original' and pc!=result:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:movement_sites.append(f'native 0x{pc:x}'+chr(10))
# mod003 3ef010 segment approach: five blocks, each returns after its last store
# (the reference runs an oracle at the listed stores).
for lo,stop,results in ((0x3d5d44,0x3d5d68,(0x3d5d64,)),(0x4325c0,0x4325e4,(0x4325e0,)),(0x3f484c,0x3f4870,(0x3f486c,)),(0x3f4898,0x3f48c4,(0x3f48c0,)),(0x3f48d0,0x3f4934,(0x3f4924,0x3f4928,0x3f492c,0x3f4930)),
                        (0x3f4940,0x3f4958,(0x3f4954,)),(0x3f4984,0x3f499c,(0x3f4998,))):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<stop+8<=s[2]+s[4])
    at=s[1]+stop-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    for pc in range(lo,stop,4):
        at=s[1]+pc-s[2];word=int.from_bytes(fixture[at:at+4],'little')
        if word>>26 not in (0x12,0x36,0x3e):continue
        if a.variant=='original' and pc not in results:fixture[at:at+4]=bytes(4)
        else:movement_sites.append(f'native 0x{pc:x}'+chr(10))
# Both step passes join their time threshold at 380730/380910; return there
# so the fixture stops after each CPU position update.
for lo,hi,join,result in ((0x385dc0,0x385f08,0x385f00,0x385e54),(0x385fa0,0x3860e8,0x3860e0,0x386034)):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=s[1]+join-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    for pc in range(result-0x20,result+4,4):
        if a.variant=='original' and pc!=result:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:movement_sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x37e0d8<0x37e1a0<=s[2]+s[4])
sites=movement_sites+[f'native 0x{pc:x}\n' for pc in range(0x37d55c,0x37d580,4)]
for begin,end,result in ((0x37e150,0x37e198,0x37e170),(0x3cb598,0x3cb608,0x3cb5b8),(0x380d18,0x380d48,0x380d38),(0x3877f0,0x38781c,0x387810),(0x385164,0x3851a8,0x385184)):
    s=next(s for s in segments if s[0]==1 and s[2]<=begin<end+8<=s[2]+s[4])
    at=s[1]+end-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    for pc in range(begin,result+4,4):
        if a.variant=='original' and pc!=result:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x37e9f8<0x37ea64<=s[2]+s[4])
at=s[1]+0x37ea5c-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
for pc in (0x37ea04, 0x37ea0c, 0x37ea48, 0x37ea50, 0x37ea54, 0x37ea58):
    if a.variant=='original' and pc!=0x37ea50:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x4165c0<0x416620<=s[2]+s[4])
for pc in (*range(0x4165c0,0x416618,4),0x41661c):
    if a.variant=='original' and pc!=0x41661c:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x37fa30<0x37fb44<=s[2]+s[4])
for pc in range(0x385270,0x3852ac,4):
    if a.variant=='original' and pc!=0x3852a8:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x43d280<0x43d35c<=s[2]+s[4])
for pc in range(0x4424a0,0x4424b0,4):
    if a.variant=='original' and pc!=0x4424ac:
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
for pc in range(0x417f5c,0x417f80,4):
    s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
    at=s[1]+pc-s[2]
    if a.variant=='original' and pc!=0x417f7c:fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
for pc in range(0x44b924,0x44b948,4):sites.append(f'native 0x{pc:x}\n')
sites += [f'stub 0x{pc:x}\n' for pc in (0x267180,0x266850,0x171f00,0x171f10,0x171f20,0x3d63c0,0x39b680,0x248d00,0x171f30,0x2a8660)]
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(sites))
