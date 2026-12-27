"""Original scalar button-sheet assignment and reset; native assets are synthetic."""
import argparse,hashlib,struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
p.add_argument('--variant',choices=['original','adapted'],required=True);a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='sprite_draw',Start=hex(0x2eb260),End=hex(0x2eba9c)),dict(Name='button_sheet',Start=hex(0x2ec120),End=hex(0x2ec1dc)),
                      dict(Name='sprite_reset',Start=hex(0x2ec1e0),End=hex(0x2ec24c)),dict(Name='text_icons',Start=hex(0x2efcf0),End=hex(0x2efec0)),
                      dict(Name='image_element',Start=hex(0x2f2ca0),End=hex(0x2f2e88)),dict(Name='sprite_element',Start=hex(0x2ea950),End=hex(0x2eaa28)),
                      dict(Name='button_element',Start=hex(0x2f10e0),End=hex(0x2f11c0))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
sites=(0x2ec1c8, 0x2ec1e0, 0x2efcf0, 0x2efe98, 0x2eb260, 0x2eb484, 0x2eb984, 0x2eb9cc, 0x2eba18, 0x2eba5c, 0x2eba68, 0x2f2ca0, 0x2f2e68, 0x2ea9e8, 0x2f117c) if a.variant=='adapted' else ()
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in (0x2f26b0, 0x2143c0, 0x214200)))
assets=a.out/'assets';assets.mkdir(exist_ok=True);manifest='VPNT1\n'
for index in (0x41,0x3d):
    pixels=struct.pack('<I',0x80402000|index)*256
    packed=struct.pack('<III',16,16,0)+pixels+pixels
    name='c_'+hashlib.sha1(packed).hexdigest()[:16]+'.tex';(assets/name).write_bytes(packed)
    manifest+=f'004998d3 {index:x} {name}\n'
(assets/'manifest.txt').write_text(manifest)
