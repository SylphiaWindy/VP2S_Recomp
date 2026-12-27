"""Private compiled debug-font initializer and CPU writer flush fixtures."""
import argparse,hashlib,struct
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--kind',choices=['init','flush','defaults','empty','fade'],required=True);p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare
from vp2_bozo_kernel import bindings,overlay_adaptations,debug_font_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes()
if a.kind=='init':
    overlay_adaptations('mod001',data);lo,hi=0x29ae80,0x29b1c4
    native=f'native 0x{0x29ae80:x}\nnative 0x{0x29b1a8:x}\n';patches='';stubs=(0x112810,0x120e90,0x113470,0x120e60)
elif a.kind=='defaults':
    overlay_adaptations('mod001',data);lo,hi=0x29c890,0x29ca18
    native=f'native 0x{0x29c9f8:x}\n';patches='';stubs=(0x120e90,0x120e60)
elif a.kind=='empty':
    all_patches=overlay_adaptations('mod001',data);lo,hi=0x2074a0,0x2074e0
    patches=''.join(line+'\n' for line in all_patches.splitlines() if lo<=int(line.split()[0],16)<hi).replace('0c081d60','0c081d20')
    native=f'native 0x{0x2074bc:x}\nnative 0x{0x2074cc:x}\n';stubs=(0x120da0,0x1130a0)
    for pc,word in ((0x21c8dc,0x8c220000),(0x21c8e0,0x8e0340cc),(0x21c8e8,0x00431023),(0x21c8ec,0xae0240a4),
                    (0x21c91c,0x8cc440cc),(0x21c920,0x8c230000),(0x21c924,0x00641823),(0x21c928,0xacc340a4)):
        patches+=f'{pc:08x} {word:08x} 00000000\n'
elif a.kind=='fade':
    all_patches=overlay_adaptations('mod003',data);lo,hi=0x3d8e50,0x3d8e90
    patches=''.join(line+'\n' for line in all_patches.splitlines() if lo<=int(line.split()[0],16)<hi).replace('0c0f4d38','0c0f6344')
    native=f'native 0x{0x3d9104:x}\nnative 0x{0x3d8e6c:x}\nnative 0x{0x3d8e7c:x}\n'
    stubs=(0x120da0,0x21c8a0,0x120750,0x120e90,0x120e60,0x120970,0x3da810,0x124f80)
else:
    bindings(data);lo,hi=0x120da0,0x120e5c
    native=f'native 0x{0x120e3c:x}\nnative 0x{0x120e48:x}\n';patches=debug_font_adaptations(data);stubs=(0x113170,)
rows=[dict(Name='font_'+a.kind,Start=hex(lo),End=hex(hi))]
if a.kind=='empty':rows += [dict(Name='main_completion',Start=hex(0x2074a0),End=hex(0x2074e0)),dict(Name='completion_entry',Start=hex(0x207480),End=hex(0x20749c)),dict(Name='scene_completion',Start=hex(0x21c8a0),End=hex(0x21c950))]
if a.kind=='empty' and a.variant in ('original','adapted'):rows += [dict(Name='completion_ref',Start=hex(0x207480),End=hex(0x2074a0))]
if a.kind=='fade':rows += [dict(Name='fade_completion',Start=hex(0x3d8d10),End=hex(0x3d8d2c)),dict(Name='fade_builder',Start=hex(0x3d8e90),End=hex(0x3d9d14))]
if a.kind=='flush':rows += [dict(Name='solid_rectangle',Start=hex(0x120970),End=hex(0x120b34)),dict(Name='rectangle_blend',Start=hex(0x120750),End=hex(0x1207e0))]
fixture,_=prepare(data,rows,{})
a.out.mkdir(parents=True,exist_ok=True);(a.out/'fixture.elf').write_bytes(fixture)
(a.out/'patches.txt').write_text(patches)
(a.out/'externals.txt').write_text((native if a.variant=='adapted' or a.kind in ('defaults','empty','fade') else '')+''.join(f'stub 0x{pc:x}\n' for pc in stubs))
assets=a.out/'assets';assets.mkdir(exist_ok=True)
linear=struct.pack('<I',0x80332211)*256
packed=struct.pack('<III',16,16,0)+linear+bytes(1024)
name='c_'+hashlib.sha1(packed).hexdigest()[:16]+'.tex';(assets/name).write_bytes(packed)
(assets/'manifest.txt').write_text(f'VPNT1\n464b4e41 0 {name}\n')
