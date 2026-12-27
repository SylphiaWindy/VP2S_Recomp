"""Private compiled decompression fixture; all CPU instructions stay unchanged."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import bindings,asset_sites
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
data=a.source.read_bytes();bindings(data)
fixture,_=prepare(data,[dict(Name='decompress',Start=hex(A(0x102650)),End=hex(A(0x1029c4))),
                       dict(Name='decompress_start',Start=hex(A(0x105a30)),End=hex(A(0x105b78))),
                       dict(Name='decompress_step',Start=hex(A(0x105940)),End=hex(A(0x105a24))),
                       dict(Name='heap_free',Start=hex(A(0x118230)),End=hex(A(0x118320)))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text((asset_sites() if a.variant=='adapted' else '')+
    ''.join(f'stub 0x{pc:x}\n' for pc in (A(0x132bf0), A(0x132c88), A(0x10d0f0), A(0x1010c0), A(0x1023e0), A(0x101f20), A(0x101950), A(0x1013f0), A(0x1054d0), A(0x104f50), A(0x104a50))))
