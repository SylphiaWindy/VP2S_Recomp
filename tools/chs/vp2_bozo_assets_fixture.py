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
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();bindings(data)
fixture,_=prepare(data,[dict(Name='decompress',Start=hex(0x102650),End=hex(0x1029c4)),
                       dict(Name='decompress_start',Start=hex(0x105a10),End=hex(0x105b58)),
                       dict(Name='decompress_step',Start=hex(0x105920),End=hex(0x105a04)),
                       dict(Name='heap_free',Start=hex(0x1181e0),End=hex(0x1182d0))],{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
lines=(f"native 0x102650\nnative 0x102998\nnative 0x105a10\nnative 0x105b38\nnative 0x105920\nnative 0x1059f0\nnative 0x1181e0\n"+''.join(f'stub 0x{pc:x}\n' for pc in (0x132ae0, 0x132b78, 0x10d0a0, 0x1010c0, 0x1023e0, 0x101f20, 0x101950, 0x1013f0, 0x1054b0, 0x104f30, 0x104a30))) if a.variant=='adapted' else ''.join(f'stub 0x{pc:x}\n' for pc in (0x132ae0, 0x132b78, 0x10d0a0, 0x1010c0, 0x1023e0, 0x101f20, 0x101950, 0x1013f0, 0x1054b0, 0x104f30, 0x104a30))
(a.out/'externals.txt').write_text(lines)
