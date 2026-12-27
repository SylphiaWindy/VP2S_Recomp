"""Compile only the original timer record algorithm, with no hardware prefix."""
import argparse
from pathlib import Path
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('source',type=Path);ap.add_argument('out',type=Path)
ap.add_argument('--build',type=Path,required=True)
ap.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=ap.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import bindings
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
rows=[dict(Name=name,Start=hex(A(lo)),End=hex(A(hi))) for name,lo,hi in [
    ('record_transition',0x142230,0x1422f8),
    ('record_insert',0x142090,0x142114),('record_unlink',0x142118,0x142150)]]
fixture,_=prepare(data,rows,{})
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'externals.txt').write_text(f'stub 0x{A(0x1421b0):x}\nstub 0x{A(0x1422f8):x}\nstub 0x{A(0x155000):x}\n')
