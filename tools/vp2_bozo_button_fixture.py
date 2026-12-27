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
fixture,_=prepare(data,[dict(Name='sprite_draw',Start=hex(A(0x2eb3a0)),End=hex(A(0x2ebbdc))),dict(Name='button_sheet',Start=hex(A(0x2ec260)),End=hex(A(0x2ec31c))),
                      dict(Name='sprite_reset',Start=hex(A(0x2ec320)),End=hex(A(0x2ec38c))),dict(Name='text_icons',Start=hex(A(0x2efe40)),End=hex(A(0x2f0010))),
                      dict(Name='image_element',Start=hex(A(0x2f2df0)),End=hex(A(0x2f2fd8))),dict(Name='sprite_element',Start=hex(A(0x2eaa90)),End=hex(A(0x2eab68))),
                      dict(Name='button_element',Start=hex(A(0x2f1230)),End=hex(A(0x2f1310)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
sites=(A(0x2ec308), A(0x2ec320), A(0x2efe40), A(0x2effe8), A(0x2eb3a0), A(0x2eb5c4), A(0x2ebac4), A(0x2ebb0c), A(0x2ebb58), A(0x2ebb9c), A(0x2ebba8), A(0x2f2df0), A(0x2f2fb8), A(0x2eab28), A(0x2f12cc)) if a.variant=='adapted' else ()
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in (A(0x2f2800), A(0x2144c0), A(0x214300))))
assets=a.out/'assets';assets.mkdir(exist_ok=True);manifest='VPNT1\n'
for index in (0x41,0x3d):
    pixels=struct.pack('<I',0x80402000|index)*256
    packed=struct.pack('<III',16,16,0)+pixels+pixels
    name='c_'+hashlib.sha1(packed).hexdigest()[:16]+'.tex';(assets/name).write_bytes(packed)
    manifest+=f'00494853 {index:x} {name}\n'
(assets/'manifest.txt').write_text(manifest)
