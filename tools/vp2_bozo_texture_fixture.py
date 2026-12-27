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
import json,sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import overlay_adaptations,overlay_native_sites
# The addresses below are USA ones; translate them through usa_to_chs_map.json
# when the CHS kernel (chs_src/) is in use.
_addr_map={int(k,16):v for k,v in json.loads((a.kernel_dir.resolve().parent/'usa_to_chs_map.json').read_text()).items()} \
    if a.kernel_dir.resolve().name=='chs_src' else {}
_addr_keys=sorted(_addr_map)
def A(usa):
    if usa in _addr_map:
        return _addr_map[usa]
    import bisect
    i=bisect.bisect_right(_addr_keys,usa)-1
    return _addr_map[_addr_keys[i]]+(usa-_addr_keys[i]) if i>=0 else usa
def J(usa):
    # A jal encoding for the (possibly remapped) target address.
    return 0x0c000000 | ((A(usa) >> 2) & 0x3ffffff)
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
fixture,_=prepare(data,[dict(Name='texture_publication',Start=hex(A(0x29cc30)),End=hex(A(0x29cf58))),
                       dict(Name='static_palette',Start=hex(A(0x29cb20)),End=hex(A(0x29cc30))),
                       dict(Name='fixed_image',Start=hex(A(0x2f36f0)),End=hex(A(0x2f3724))),
                       dict(Name='image_completion',Start=hex(A(0x21c9a0)),End=hex(A(0x21ca50)))],{})
patches=''.join(line+'\n' for line in overlay_adaptations('mod001',data).splitlines() if A(0x29cb20)<=int(line.split()[0],16)<A(0x29cf58))
if a.variant=='original':patches=''
sites=[A(0x29cc30),A(0x29cf30)] if a.variant=='original' else [A(0x29cc30),A(0x29cd7c),A(0x29cf14),A(0x29cf30),A(0x29cc00)]
patches+=f'{A(0x2f3710):08x} {J(0x2ef390):08x} {J(0x21c9a0):08x}\n'
sites += [A(0x2f3714),A(0x21c9dc),A(0x21c9e0),A(0x21c9e8),A(0x21c9ec),A(0x21ca1c),A(0x21ca20),A(0x21ca24),A(0x21ca28)]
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
manifest+=f'50325056 {A(0x314200):x} {name}\n'
(assets/'manifest.txt').write_text(manifest)
