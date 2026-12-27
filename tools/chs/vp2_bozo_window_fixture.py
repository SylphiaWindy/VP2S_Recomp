"""Compile the original scalar window builder; native observation never reads its packets."""
import argparse,hashlib,struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=['original','adapted'],required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data);_,segments,_=elf_parts(data)
fixture,_=prepare(data,[dict(Name='window_builder',Start=hex(0x2e9500),End=hex(0x2e95e0)),
                      dict(Name='border_builder',Start=hex(0x2e9ba0),End=hex(0x2e9d4c)),
                      dict(Name='background_builder',Start=hex(0x2e9d50),End=hex(0x2ea208)),
                      dict(Name='quad_list',Start=hex(0x2eabd0),End=hex(0x2eb260)),
                      dict(Name='selection_builder',Start=hex(0x30ecc0),End=hex(0x30ef78)),
                      dict(Name='image_list_builder',Start=hex(0x30c460),End=hex(0x30c528)),
                      dict(Name='scissor_builder',Start=hex(0x2ef460),End=hex(0x2ef640))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
sites=(0x2e9500, 0x2e95cc, 0x2e9d50, 0x2ea014, 0x2ea1f8, 0x2eabd0, 0x2ead50, 0x2eaf3c, 0x2eb144, 0x2eb1ac, 0x2eb1c0, 0x2eb1e0, 0x2eb200, 0x2eb238, 0x30ecc0, 0x30ede0, 0x30edec, 0x30ee04, 0x30ee38, 0x30ee78, 0x30eeb4, 0x30eee8, 0x30ef30, 0x2ef630) if a.variant=='adapted' else ()
(a.out/'externals.txt').write_text('stub 0x2e9720\nstub 0x125090\n'+''.join(f'native 0x{pc:x}\n' for pc in sites))
s=next(s for s in segments if s[0]==1 and s[2]<=0x35d100<0x35d1c0<=s[2]+s[4]);at=s[1]+0x35d100-s[2]
(a.out/'topology.bin').write_bytes(data[at:at+0xc0])
assets=a.out/'assets';assets.mkdir(exist_ok=True)
pixels=struct.pack('<I',0x8040203d)*256;packed=struct.pack('<III',16,16,0)+pixels+pixels
name='c_'+hashlib.sha1(packed).hexdigest()[:16]+'.tex';(assets/name).write_bytes(packed)
# The camp menu backdrop's 512x256 and 512x128 four-bit parts (indices 1 and 2); the
# second half's own palette differs and must not be used.
def half(index,palette,rows):
    return struct.pack('<III',512,rows,0x14)+bytes([index])*(512*rows)+b''.join(struct.pack('<I',c) for c in palette)
top=half(1,[0,0x80102030,0x80405060]+[0]*253,256);bottom=half(2,[0,0,0xdeadbeef]+[0]*253,128)
top_name='c_'+hashlib.sha1(top).hexdigest()[:16]+'.tex';(assets/top_name).write_bytes(top)
bottom_name='c_'+hashlib.sha1(bottom).hexdigest()[:16]+'.tex';(assets/bottom_name).write_bytes(bottom)
(assets/'manifest.txt').write_text(f'VPNT1\n00494853 3d {name}\n00494853 49 {top_name}\n00494853 4a {bottom_name}\n')
