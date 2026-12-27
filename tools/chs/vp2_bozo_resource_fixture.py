"""Private original FIS resource loader and real software completion fixture."""
import argparse
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path)
p.add_argument('--build',type=Path,required=True)
p.add_argument('--kind',choices=('resource','helpers'),required=True)
p.add_argument('--variant',choices=('reference','adapted'),required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes()
if a.kind=='resource':
    patches=''.join(s+'\n' for s in overlay_adaptations('mod003',data).splitlines() if 0x44cbe0<=int(s.split()[0],16)<0x44d150)
    rows=[dict(Name='resource_callback',Start=hex(0x44cbe0),End=hex(0x44cc10)),
          dict(Name='resource_draw',Start=hex(0x44cc10),End=hex(0x44cc58)),
          dict(Name='resource_load',Start=hex(0x44ccf0),End=hex(0x44d150))]
    sites=(0x44ccf0, 0x44cd84, 0x44cf60, 0x44cc48)
    stubs=(0x29c780,0x21c8a0,0x100b30,0x100cb0,0x1184d0,0x102650,0x137360,0x112b50)
else:
    overlay_adaptations('mod001',data)
    rows=[dict(Name='resource_metadata',Start=hex(0x29c780),End=hex(0x29c7e8)),
          dict(Name='resource_completion',Start=hex(0x21c8a0),End=hex(0x21c950))]
    sites=();stubs=(0x1130f0,)
    # These original writes only collect physical timer profiling; the actual
    # scene pending-object checks and software notification remain compiled.
    patches=''.join(f'{pc:08x} {word:08x} 00000000\n' for pc,word in (
        (0x21c8dc,0x8c220000),(0x21c8e0,0x8e0340cc),(0x21c8e8,0x00431023),(0x21c8ec,0xae0240a4),
        (0x21c91c,0x8cc440cc),(0x21c920,0x8c230000),(0x21c924,0x00641823),(0x21c928,0xacc340a4)))
fixture,_=prepare(data,rows,{})
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text(''.join(f'native 0x{pc:x}\n' for pc in sites)+''.join(f'stub 0x{pc:x}\n' for pc in stubs))
