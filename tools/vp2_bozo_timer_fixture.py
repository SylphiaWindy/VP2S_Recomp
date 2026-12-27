"""Prepare a private original-code timer fixture, without altering load bytes."""
import argparse
from pathlib import Path

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('source',type=Path)
ap.add_argument('out',type=Path)
ap.add_argument('--build',type=Path,default=Path(__file__).resolve().parents[1]/'build_usa')
ap.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
args=ap.parse_args()
import sys;sys.path.insert(0,str(args.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import bindings
import json
_addr_map={int(k,16):v for k,v in json.loads((args.kernel_dir.resolve().parent/'usa_to_chs_map.json').read_text()).items()} \
    if args.kernel_dir.resolve().name=='chs_src' else {}
_addr_keys=sorted(_addr_map)
def A(usa):
    if usa in _addr_map:
        return _addr_map[usa]
    import bisect
    i=bisect.bisect_right(_addr_keys,usa)-1
    return _addr_map[_addr_keys[i]]+(usa-_addr_keys[i]) if i>=0 else usa
if not args.out.resolve().is_relative_to(args.build.resolve()):
    raise ValueError('private original-code fixtures must stay in the private build tree')
data=args.source.read_bytes()
bindings(data) # full audited USA source guards, including initializer/helper/IRQ
rows=[dict(Name=name,Start=hex(lo),End=hex(hi)) for name,lo,hi in [
    ('timer_original',0x141bb0,0x141d04),
    ('rearm_original',0x141f00,0x142090),
    ('callback_pool_original',0x142e80,0x142ecc),
    ('critical_original',0x1412a0,0x1412f0)]]
fixture,_=prepare(data,rows,{})
args.out.mkdir(parents=True,exist_ok=True)
(args.out/'fixture.elf').write_bytes(fixture)
(args.out/'externals.txt').write_text('stub 0x132e40\nstub 0x136ed0\n')
