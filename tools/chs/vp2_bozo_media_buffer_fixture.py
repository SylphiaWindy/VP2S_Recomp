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
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();patches=overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='mpeg_create',Start=hex(0x1ef5f8),End=hex(0x1ef830)),dict(Name='reset_state',Start=hex(0x1ef930),End=hex(0x1ef9f8)),
                      dict(Name='mpeg_reset',Start=hex(0x1f0338),End=hex(0x1f03b4)),dict(Name='mpeg_callback',Start=hex(0x1f0410),End=hex(0x1f0444)),dict(Name='clear_refs',Start=hex(0x1f05c8),End=hex(0x1f061c)),
                      dict(Name='pool_init',Start=hex(0x1f07e8),End=hex(0x1f07fc)),dict(Name='pool_reset',Start=hex(0x1f0800),End=hex(0x1f080c)),dict(Name='pool_alloc',Start=hex(0x1f0820),End=hex(0x1f088c)),
                      dict(Name='mpeg_stream_callback',Start=hex(0x1f4890),End=hex(0x1f49c0)),
                      dict(Name='system_header',Start=hex(0x1f1e70),End=hex(0x1f2040)),dict(Name='pack_header',Start=hex(0x1f2040),End=hex(0x1f26e8)),
                      dict(Name='pes_header',Start=hex(0x1f26e8),End=hex(0x1f4490)),dict(Name='pss_demux',Start=hex(0x1f4490),End=hex(0x1f4870)),
                      dict(Name='audio_copy',Start=hex(0x2b9e00),End=hex(0x2b9f40)),dict(Name='audio_channel1',Start=hex(0x2bd8b0),End=hex(0x2bd9b4)),
                      dict(Name='audio_channel0',Start=hex(0x2bd9c0),End=hex(0x2bdac4)),
                      dict(Name='movie_constructor',Start=hex(0x2ba500),End=hex(0x2ba5d0)),dict(Name='media_buffer_reset',Start=hex(0x2bbec0),End=hex(0x2bc0dc)),
                      dict(Name='media_buffer_destructor',Start=hex(0x2bc0e0),End=hex(0x2bc230)),
                      dict(Name='buffer_constructor',Start=hex(0x2bc230),End=hex(0x2bc2f4))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
_,segments,_=elf_parts(data);segment=next(s for s in segments if s[0]==1 and s[2]<=0x313e00<0x313ea0<=s[2]+s[4])
(a.out/'streams.bin').write_bytes(data[segment[1]+0x313e00-segment[2]:segment[1]+0x313ea0-segment[2]])
lookup=next(s for s in segments if s[0]==1 and s[2]<=0x35ba70<0x35ba80<=s[2]+s[4])
(a.out/'pes.bin').write_bytes(data[lookup[1]+0x35ba70-lookup[2]:lookup[1]+0x35ba80-lookup[2]])
# Both variants omit console transport setup. Their CPU prefixes remain intact.
patches=''.join(line+'\n' for line in patches.splitlines() if line.startswith(('002bc020 ','002bc024 ','002bc118 ','001ef764 ','001ef76c ','001ef940 ','001ef9e8 ','001ef9ec ','001f038c ','001f039c ','001f03a4 ','001f03a8 ')))
if a.variant=='original':patches+=f'{0x2ba570:08x} ac220010 00000000\n'
(a.out/'patches.txt').write_text(patches)
sites=(0x2bbec0, 0x2bc0d0, 0x2bc0e0, 0x2ba570, 0x1ef5f8, 0x1ef814, 0x1f0338, 0x1f03a0, 0x1ef930, 0x1f4490, 0x1f4840, 0x2bd9c0, 0x2bd8b0) if a.variant=='adapted' else ()
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in (0x1411a0, 0x1411f0, 0x1370e0, 0x1370f0, 0x100ab0, 0x100b30, 0x2bd280, 0x132d30, 0x132b78, 0x1f4be0, 0x1f4c38, 0x1ef528, 0x1f4fa0, 0x2b8fa0)))
