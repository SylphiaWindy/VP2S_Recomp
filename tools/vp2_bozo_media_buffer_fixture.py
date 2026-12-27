"""Original media reset CPU prefix under an explicit native transport contract."""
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
fixture,_=prepare(data,[dict(Name='mpeg_create',Start=hex(A(0x1ef6f8)),End=hex(A(0x1ef930))),dict(Name='reset_state',Start=hex(A(0x1efa30)),End=hex(A(0x1efaf8))),
                      dict(Name='mpeg_reset',Start=hex(A(0x1f0438)),End=hex(A(0x1f04b4))),dict(Name='mpeg_callback',Start=hex(A(0x1f0510)),End=hex(A(0x1f0544))),dict(Name='clear_refs',Start=hex(A(0x1f06c8)),End=hex(A(0x1f071c))),
                      dict(Name='pool_init',Start=hex(A(0x1f08e8)),End=hex(A(0x1f08fc))),dict(Name='pool_reset',Start=hex(A(0x1f0900)),End=hex(A(0x1f090c))),dict(Name='pool_alloc',Start=hex(A(0x1f0920)),End=hex(A(0x1f098c))),
                      dict(Name='mpeg_stream_callback',Start=hex(A(0x1f4990)),End=hex(A(0x1f4ac0))),
                      dict(Name='system_header',Start=hex(A(0x1f1f70)),End=hex(A(0x1f2140))),dict(Name='pack_header',Start=hex(A(0x1f2140)),End=hex(A(0x1f27e8))),
                      dict(Name='pes_header',Start=hex(A(0x1f27e8)),End=hex(A(0x1f4590))),dict(Name='pss_demux',Start=hex(A(0x1f4590)),End=hex(A(0x1f4970))),
                      dict(Name='audio_copy',Start=hex(A(0x2b9f00)),End=hex(A(0x2ba040))),dict(Name='audio_channel1',Start=hex(A(0x2bd9b0)),End=hex(A(0x2bdab4))),
                      dict(Name='audio_channel0',Start=hex(A(0x2bdac0)),End=hex(A(0x2bdbc4))),
                      dict(Name='movie_constructor',Start=hex(A(0x2ba600)),End=hex(A(0x2ba6d0))),dict(Name='media_buffer_reset',Start=hex(A(0x2bbfc0)),End=hex(A(0x2bc1dc))),
                      dict(Name='media_buffer_destructor',Start=hex(A(0x2bc1e0)),End=hex(A(0x2bc330))),
                      dict(Name='buffer_constructor',Start=hex(A(0x2bc330)),End=hex(A(0x2bc3f4)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
_,segments,_=elf_parts(data);segment=next(s for s in segments if s[0]==1 and s[2]<=A(0x313f00)<A(0x313fa0)<=s[2]+s[4])
(a.out/'streams.bin').write_bytes(data[segment[1]+A(0x313f00)-segment[2]:segment[1]+A(0x313fa0)-segment[2]])
lookup=next(s for s in segments if s[0]==1 and s[2]<=A(0x356270)<A(0x356280)<=s[2]+s[4])
(a.out/'pes.bin').write_bytes(data[lookup[1]+A(0x356270)-lookup[2]:lookup[1]+A(0x356280)-lookup[2]])
# Both variants omit console transport setup. Their CPU prefixes remain intact.
patches=''.join(line+'\n' for line in patches.splitlines() if line.startswith(('002bc120 ','002bc124 ','002bc218 ','001ef864 ','001ef86c ','001efa40 ','001efae8 ','001efaec ','001f048c ','001f049c ','001f04a4 ','001f04a8 ')))
if a.variant=='original':patches+=f'{A(0x2ba670):08x} ac220010 00000000\n'
(a.out/'patches.txt').write_text(patches)
sites=(A(0x2bbfc0), A(0x2bc1d0), A(0x2bc1e0), A(0x2ba670), A(0x1ef6f8), A(0x1ef914), A(0x1f0438), A(0x1f04a0), A(0x1efa30), A(0x1f4590), A(0x1f4940), A(0x2bdac0), A(0x2bd9b0)) if a.variant=='adapted' else ()
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in (A(0x1412a0), A(0x1412f0), A(0x1371e0), A(0x1371f0), A(0x100ab0), A(0x100b30), A(0x2bd380), A(0x132e40), A(0x132c88), A(0x1f4ce0), A(0x1f4d38), A(0x1ef628), A(0x1f50a0), A(0x2b90a0))))
