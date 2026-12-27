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
data=a.source.read_bytes();overlay_adaptations('mod003',data)
fixture,_=prepare(data,[dict(Name='field_distance',Start=hex(A(0x378908)),End=hex(A(0x3789d0))),
                       dict(Name='automatic_camera_distance',Start=hex(A(0x377d20)),End=hex(A(0x377e20))),
                       dict(Name='movement_distance',Start=hex(A(0x3c5d08)),End=hex(A(0x3c5dd0))),
                       dict(Name='camera_distance',Start=hex(A(0x37b500)),End=hex(A(0x37b580))),
                       dict(Name='setup_distance',Start=hex(A(0x381fb8)),End=hex(A(0x382054))),
                       dict(Name='box_sphere',Start=hex(A(0x37fa30)),End=hex(A(0x37fb44))),
                       dict(Name='enclosing_distance',Start=hex(A(0x37f95c)),End=hex(A(0x37f9e0))),
                       dict(Name='model_colour',Start=hex(A(0x43d280)),End=hex(A(0x43d35c))),
                       dict(Name='field_rotation',Start=hex(A(0x379228)),End=hex(A(0x379294))),
                       dict(Name='movement_rotation',Start=hex(A(0x380118)),End=hex(A(0x380178))),
                       dict(Name='movement_step',Start=hex(A(0x3805f0)),End=hex(A(0x380738))),
                       dict(Name='movement_step_second',Start=hex(A(0x3807d0)),End=hex(A(0x380918))),
                       dict(Name='object_rotation',Start=hex(A(0x39f318)),End=hex(A(0x39f3ac))),
                       dict(Name='object_compose',Start=hex(A(0x39f0ec)),End=hex(A(0x39f2f4))),
                       dict(Name='vector_439258',Start=hex(A(0x439258)),End=hex(A(0x439284))),
                       dict(Name='vector_439880',Start=hex(A(0x439880)),End=hex(A(0x4398ac))),
                       dict(Name='vector_439ba8',Start=hex(A(0x439ba8)),End=hex(A(0x439bd4))),
                       dict(Name='vector_439bd8',Start=hex(A(0x439bd8)),End=hex(A(0x439c04))),
                       dict(Name='vector_439c54',Start=hex(A(0x439c54)),End=hex(A(0x439c74))),
                       dict(Name='vector_3cdc84',Start=hex(A(0x3cdc84)),End=hex(A(0x3cdcb0))),
                       dict(Name='vector_42c6c8',Start=hex(A(0x42c6c8)),End=hex(A(0x42c6f4))),
                       dict(Name='record_length_3d0514',Start=hex(A(0x3d0514)),End=hex(A(0x3d0540))),
                       dict(Name='stack_length_42d390',Start=hex(A(0x42d390)),End=hex(A(0x42d3bc))),
                       dict(Name='approach_length',Start=hex(A(0x3ef07c)),End=hex(A(0x3ef0a8))),
                       dict(Name='approach_clamp',Start=hex(A(0x3ef0c8)),End=hex(A(0x3ef100))),
                       dict(Name='approach_project',Start=hex(A(0x3ef100)),End=hex(A(0x3ef16c))),
                       dict(Name='approach_dot_a',Start=hex(A(0x3ef170)),End=hex(A(0x3ef190))),
                       dict(Name='approach_dot_b',Start=hex(A(0x3ef1b4)),End=hex(A(0x3ef1d4))),
                       dict(Name='row_dot',Start=hex(A(0x410df0)),End=hex(A(0x410e50))),
                       dict(Name='action_update',Start=hex(A(0x4126a0)),End=hex(A(0x412868))),
                       dict(Name='animation_parameter',Start=hex(A(0x446520)),End=hex(A(0x446618))),
                       dict(Name='animation_movement',Start=hex(A(0x446620)),End=hex(A(0x446b8c)))],{})
fixture=bytearray(fixture);_,segments,_=elf_parts(fixture)
s=next(s for s in segments if s[0]==1 and s[2]<=0x380118<0x380178<=s[2]+s[4])
# Tail-call the retained real row-product consumer while keeping the fixture's
# original return address. Only private test code changes this JAL into J.
at=s[1]+0x380170-s[2];fixture[at:at+4]=(0x0810437c).to_bytes(4,'little')
movement_sites=[]
for pc in (A(0x38011c), A(0x380124), A(0x380154), A(0x38015c), A(0x380160), A(0x380164)):
    if a.variant=='original' and pc!=A(0x38015c):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:movement_sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x39f318<0x39f3ac<=s[2]+s[4])
for pc in (A(0x39f31c), A(0x39f324), A(0x39f360), A(0x39f368), A(0x39f36c), A(0x39f370)):
    if a.variant=='original' and pc!=A(0x39f368):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:movement_sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x39f0ec<0x39f2f4<=s[2]+s[4])
for pc in range(A(0x39f0ec),A(0x39f2f4),4):
    at=s[1]+pc-s[2];word=int.from_bytes(fixture[at:at+4],'little')
    if word>>26 not in (0x12,0x36,0x3e):continue
    if a.variant=='original' and pc not in (A(0x39f17c),A(0x39f1e0),A(0x39f268),A(0x39f2cc)):fixture[at:at+4]=bytes(4)
    else:movement_sites.append(f'native 0x{pc:x}\n')
# mod003 439180 vector blocks: each span returns right after its store.
for lo,stop,result in ((A(0x439258),A(0x43927c),A(0x439278)),(A(0x439880),A(0x4398a4),A(0x4398a0)),(A(0x439ba8),A(0x439bcc),A(0x439bc8)),(A(0x439bd8),A(0x439bfc),A(0x439bf8)),(A(0x439c54),A(0x439c6c),A(0x439c68)),(A(0x3cdc84),A(0x3cdca8),A(0x3cdca4)),(A(0x42c6c8),A(0x42c6ec),A(0x42c6e8))):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<stop+8<=s[2]+s[4])
    at=s[1]+stop-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    for pc in range(lo,stop,4):
        if a.variant=='original' and pc!=result:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:movement_sites.append(f'native 0x{pc:x}'+chr(10))
# mod003 3ef010 segment approach: five blocks, each returns after its last store
# (the reference runs an oracle at the listed stores).
for lo,stop,results in ((A(0x3d0514),A(0x3d0538),(A(0x3d0534),)),(A(0x42d390),A(0x42d3b4),(A(0x42d3b0),)),(A(0x3ef07c),A(0x3ef0a0),(A(0x3ef09c),)),(A(0x3ef0c8),A(0x3ef0f4),(A(0x3ef0f0),)),(A(0x3ef100),A(0x3ef164),(A(0x3ef154),A(0x3ef158),A(0x3ef15c),A(0x3ef160))),
                        (A(0x3ef170),A(0x3ef188),(A(0x3ef184),)),(A(0x3ef1b4),A(0x3ef1cc),(A(0x3ef1c8),))):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<stop+8<=s[2]+s[4])
    at=s[1]+stop-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    for pc in range(lo,stop,4):
        at=s[1]+pc-s[2];word=int.from_bytes(fixture[at:at+4],'little')
        if word>>26 not in (0x12,0x36,0x3e):continue
        if a.variant=='original' and pc not in results:fixture[at:at+4]=bytes(4)
        else:movement_sites.append(f'native 0x{pc:x}'+chr(10))
# Both step passes join their time threshold at 380730/380910; return there
# so the fixture stops after each CPU position update.
for lo,hi,join,result in ((A(0x3805f0),A(0x380738),A(0x380730),A(0x380684)),(A(0x3807d0),A(0x380918),A(0x380910),A(0x380864))):
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=s[1]+join-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    for pc in range(result-0x20,result+4,4):
        if a.variant=='original' and pc!=result:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:movement_sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x378908<0x3789d0<=s[2]+s[4])
sites=movement_sites+[f'native 0x{pc:x}\n' for pc in range(A(0x377d8c),A(0x377db0),4)]
for begin,end,result in ((A(0x378980),A(0x3789c8),A(0x3789a0)),(A(0x3c5d58),A(0x3c5dc8),A(0x3c5d78)),(A(0x37b548),A(0x37b578),A(0x37b568)),(A(0x382020),A(0x38204c),A(0x382040)),(A(0x37f994),A(0x37f9d8),A(0x37f9b4))):
    s=next(s for s in segments if s[0]==1 and s[2]<=begin<end+8<=s[2]+s[4])
    at=s[1]+end-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    for pc in range(begin,result+4,4):
        if a.variant=='original' and pc!=result:
            at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
        else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x379228<0x379294<=s[2]+s[4])
at=s[1]+0x37928c-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
for pc in (A(0x379234), A(0x37923c), A(0x379278), A(0x379280), A(0x379284), A(0x379288)):
    if a.variant=='original' and pc!=A(0x379280):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x410df0<0x410e50<=s[2]+s[4])
for pc in (*range(A(0x410df0),A(0x410e48),4),A(0x410e4c)):
    if a.variant=='original' and pc!=A(0x410e4c):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x37fa30<0x37fb44<=s[2]+s[4])
for pc in range(A(0x37faa0),A(0x37fadc),4):
    if a.variant=='original' and pc!=A(0x37fad8):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
s=next(s for s in segments if s[0]==1 and s[2]<=0x43d280<0x43d35c<=s[2]+s[4])
for pc in range(A(0x43d2a0),A(0x43d2b0),4):
    if a.variant=='original' and pc!=A(0x43d2ac):
        at=s[1]+pc-s[2];fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
for pc in range(A(0x41278c),A(0x4127b0),4):
    s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
    at=s[1]+pc-s[2]
    if a.variant=='original' and pc!=A(0x4127ac):fixture[at:at+4]=bytes(4)
    else:sites.append(f'native 0x{pc:x}\n')
for pc in range(A(0x446724),A(0x446748),4):sites.append(f'native 0x{pc:x}\n')
sites += [f'stub 0x{pc:x}\n' for pc in (A(0x267280),A(0x266950),A(0x172000),A(0x172010),A(0x172020),A(0x3d0b90),A(0x395ec0),A(0x248e00),A(0x172030),A(0x2a8760))]
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(sites))
