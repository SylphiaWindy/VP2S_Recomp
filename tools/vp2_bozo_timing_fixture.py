"""Private original/adapted game timing-prefix fixtures; unchanged ELF load bytes."""
import argparse
from pathlib import Path

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('source',type=Path)
ap.add_argument('out',type=Path)
ap.add_argument('--build',type=Path,required=True)
ap.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
args=ap.parse_args()
import sys;sys.path.insert(0,str(args.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import game_adaptations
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
    raise ValueError('fixtures must stay in the private build tree')
data=args.source.read_bytes()
patches=game_adaptations(data)
fixture,_=prepare(data,[dict(Name='timing_prefix',Start=hex(A(0x1002c0)),End=hex(A(0x100304)))],{})
args.out.mkdir(parents=True,exist_ok=True)
(args.out/'fixture.elf').write_bytes(fixture)
(args.out/'externals.txt').write_text('stub 0x1211d0\n')
(args.out/'patches.txt').write_text(patches)
