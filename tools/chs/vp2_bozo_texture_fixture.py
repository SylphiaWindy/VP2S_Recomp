"""Private typed texture fixtures; no console upload consumer executes."""
import argparse
import hashlib
import struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent,
               help='folder holding vp2_bozo_kernel.py / vp2_bozo_prepare.py (chs_src for the CHS build)')
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import overlay_adaptations,overlay_native_sites
# The addresses below are USA ones; translate them through usa_to_chs_map.json
# when the CHS kernel (chs_src/) is in use.
def J(usa):
    # A jal encoding for the (possibly remapped) target address.
    return 0x0c000000 | ((usa >> 2) & 0x3ffffff)
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='texture_publication',Start=hex(0x29cb30),End=hex(0x29ce58)),
                       dict(Name='static_palette',Start=hex(0x29ca20),End=hex(0x29cb30)),
                       dict(Name='fixed_image',Start=hex(0x2f35a0),End=hex(0x2f35d4)),
                       dict(Name='image_completion',Start=hex(0x21c8a0),End=hex(0x21c950))],{})
patches=''.join(line+'\n' for line in overlay_adaptations('mod001',data).splitlines() if 0x29ca20<=int(line.split()[0],16)<0x29ce58)
if a.variant=='original':patches=''
sites=[0x29cb30,0x29ce30] if a.variant=='original' else [0x29cb30,0x29cc7c,0x29ce14,0x29ce30,0x29cb00]
patches+=f'{0x2f35c0:08x} {J(0x2ef240):08x} {J(0x21c8a0):08x}\n'
sites += [0x2f35c4,0x21c8dc,0x21c8e0,0x21c8e8,0x21c8ec,0x21c91c,0x21c920,0x21c924,0x21c928]
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture);(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in (0x100ab0,0x100b30,0x113630,0x1137f0,0x1228d0,0x137460,0x1131c0,0x133f70,0x1130f0)))
assets=a.out/'assets';assets.mkdir(exist_ok=True);manifest='VPNT1\n'
for index in (1,2):
    texels=bytes((i+index)%16 for i in range(256))
    palette=b''.join(struct.pack('<I',(i*7%256)|(index*30<<8)|(i<<16)|(128<<24)) for i in range(256))
    packed=struct.pack('<III',16,16,0x14)+texels+palette
    name='c_'+hashlib.sha1(packed).hexdigest()[:16]+'.tex';(assets/name).write_bytes(packed)
    manifest+=f'12345678 {index:x} {name}\n'
linear=b''.join(struct.pack('<I',0x80000000|i*0x010101) for i in range(256))
packed=struct.pack('<III',256,1,0)+linear+linear
name='c_'+hashlib.sha1(packed).hexdigest()[:16]+'.tex';(assets/name).write_bytes(packed)
manifest+=f'50325056 {0x314100:x} {name}\n'
(assets/'manifest.txt').write_text(manifest)
