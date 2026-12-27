"""Compile original CPU result consumers and complete native math wrappers.

Most references start after the original numeric result reaches the stack.
The sphere reference retains the complete CPU builder and uses independently
calculated scale/center records at its publication points. No VU instruction
or microprogram executes in either ABI/aliasing reference.
"""
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--build',type=Path,required=True)
p.add_argument('--variant',choices=['original','adapted'],required=True)
p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
import sys;sys.path.insert(0,str(a.kernel_dir))
from vp2_bozo_prepare import prepare,elf_parts
from vp2_bozo_kernel import overlay_adaptations
if not a.out.resolve().is_relative_to(a.build.resolve()):raise ValueError('private build directory required')
data=a.source.read_bytes();overlay_adaptations('mod001',data)
rows=[dict(Name='matrix',Start=hex(0x217498 if a.variant=='original' else 0x217450),End=hex(0x2174c0)),
      dict(Name='quaternion',Start=hex(0x216658 if a.variant=='original' else 0x216630),End=hex(0x216680)),
      dict(Name='object_math',Start=hex(0x2495e8 if a.variant=='original' else 0x2494f4),End=hex(0x249614)),
      dict(Name='object_update',Start=hex(0x24927c if a.variant=='original' else 0x249188),End=hex(0x24928c)),
      dict(Name='quaternion_euler',Start=hex(0x2157e0 if a.variant=='original' else 0x215770),End=hex(0x2158c0))]
rows.append(dict(Name='sphere_getter',Start=hex(0x239be0),End=hex(0x239d00)))
rows.append(dict(Name='axis_angle',Start=hex(0x215540),End=hex(0x2155c8)))
# Object pair overlap (1f8aa0): bounded spill, both basis scales, sphere test.
overlap_rows=[(0x1f8a30,0x1f8a60,0x1f8a58),(0x1f8bc8,0x1f8cbc,0x1f8cb4),(0x1f8cbc,0x1f8d64,0x1f8d5c)]
# Camera point projection (209aa0): the loop of two projections and the single one.
overlap_rows+=[(0x209ad0,0x209c54,0x209c4c),(0x209f0c,0x209f90,0x209f88)]
# Segment/sphere contact (1fc4b0) from its post-call label through its own return.
overlap_rows+=[(0x1fc3f0,0x1fc4a8,None)]
# Packed unit-quaternion keys (1f9d40): each block returns after its store.
overlap_rows+=[(0x1f9c74,0x1f9cb0,0x1f9ca8),(0x1f9cf8,0x1f9d34,0x1f9d2c),(0x2a482c,0x2a48ac,0x2a48a4),(0x2a405c,0x2a4098,0x2a4090),(0x2a4128,0x2a4164,0x2a415c),(0x2a430c,0x2a43b4,0x2a43ac),
              (0x2a44d8,0x2a4514,0x2a450c),(0x2a45d8,0x2a4614,0x2a460c),(0x2a4698,0x2a46d4,0x2a46cc)]
# Collision-tree leaf tests: whole leaf functions keep their own returns.
overlap_rows+=[(0x1f6ae0,0x1f6d10,None),(0x1f6d10,0x1f6da8,None)]
# Segment against the hit box (1f6740) with its scalar clip helper 1f6670.
overlap_rows+=[(0x1f6640,0x1f6938,None),(0x1f6570,0x1f6640,None)]
# mod001 246760 projection blocks: each span returns after its store.
overlap_rows+=[(0x246844,0x2468a8,0x2468a0),(0x2468b8,0x2468d4,0x2468cc),(0x2468d8,0x24693c,0x246934),(0x24694c,0x246968,0x246960),(0x246d1c,0x246d94,0x246d8c)]
# mod001 1fd110 chain blocks and bone aim: each span returns after its store.
overlap_rows+=[(0x1fd908,0x1fd990,0x1fd988),(0x1fd9cc,0x1fd9fc,0x1fd9f4),(0x1fda54,0x1fda80,0x1fda78),(0x1fdb48,0x1fdb74,0x1fdb6c),
               (0x1fddb0,0x1fddf4,0x1fddec),(0x1fe690,0x1fe6f4,0x1fe6ec),(0x1fe498,0x1fe58c,0x1fe584),(0x1fe58c,0x1fe5cc,0x1fe5c4)]
# mod001 1fc300 capsule pair: the placement block and the separation block.
overlap_rows+=[(0x1fc234,0x1fc2d0,0x1fc2c8),(0x1fc2f8,0x1fc384,0x1fc37c)]
# mod001 1fbd60 plane contact: the distance and projection blocks (the local transform
# 1fbdcc is the shared fragment qualified by the bones suite).
overlap_rows+=[(0x1fbc64,0x1fbcac,0x1fbca4),(0x1fbcb8,0x1fbccc,0x1fbcc4)]
# mod001 1fbad0 range test: transform and flat length; the full length.
overlap_rows+=[(0x1fb9f8,0x1fba60,0x1fba58),(0x1fba80,0x1fbaa8,0x1fbaa0)]
# mod001 2178c0 matrix build: the composition block returns after its four stores.
overlap_rows+=[(0x217848,0x2178c0,0x2178b8)]
# mod001 2202d0 cull transform: the composition (four stores) and the centre transform.
overlap_rows+=[(0x2202e0,0x220358,0x220350),(0x2203a4,0x2203d4,0x2203cc)]
# mod001 29f5e0 list box query: the node transform.
overlap_rows+=[(0x29f574,0x29f5a4,0x29f59c)]
# mod001 23e0d0 hit frame: the composition and the row product.
overlap_rows+=[(0x23e0bc,0x23e134,0x23e12c),(0x23e200,0x23e264,0x23e25c)]
# mod001 214590 plane distance: the whole function keeps its own return.
overlap_rows+=[(0x214490,0x2144c8,None)]
# mod001 20d9d0 sphere sweep: two squared differences and the row scale.
overlap_rows+=[(0x20db20,0x20db40,0x20db38),(0x20dc34,0x20dc54,0x20dc4c),(0x20e39c,0x20e3d8,0x20e3d0)]
# mod001 248e40 world position: the whole function (VCALLMS 728/ae8/830, CFC2 of VI0).
overlap_rows+=[(0x248d40,0x248ec0,None)]
# mod001 20d760 cone targets: the three store spans (|d|^2 record; cone terms; edge terms), each returns after its stores.
overlap_rows+=[(0x20d798,0x20d7d4,0x20d7cc),(0x20d7e0,0x20d7fc,0x20d7f4),(0x20d820,0x20d858,0x20d850)]
published_cone=(0x20d7c8,0x20d7ec,0x20d7f0,0x20d848,0x20d84c)
published=(0x1f8c1c,0x1f8c94,0x1f8d58,0x209b94,0x209c14,0x209f84,0x1fc470,0x1f9ca4,0x1f9d28,0x2a4894,0x2a48a0,0x2a408c,0x2a4158,0x2a4378,0x2a43a8,0x2a4508,0x2a4608,0x2a46c8,0x1f6b54,0x1f6b58,0x1f6bb4,0x1f6bb8,0x1f6c10,0x1f6c14,0x1f6c68,0x1f6ca8,0x1f6ce0,0x1f6d74,0x1f66fc,0x1f6700,0x1f68ac,0x1f68b0,0x1f68c0,0x1f68f4,0x24689c,0x2468c8,0x246930,0x24695c,0x246d7c,0x1fd970,0x1fd97c,0x1fd984,0x1fd9ec,0x1fd9f0,0x1fda74,0x1fdb68,0x1fdde4,0x1fdde8,0x1fe6e8,0x1fe53c,0x1fe580,0x1fe5c0,0x1fc2c0,0x1fc2c4,0x1fc378,0x1fbca0,0x1fbcc0,0x1fba24,0x1fba54,0x1fba9c,0x2178a8,0x2178ac,0x2178b0,0x2178b4,0x220340,0x220344,0x220348,0x22034c,0x2203c8,0x29f598,0x23e11c,0x23e120,0x23e124,0x23e128,0x23e258,0x2144b8,0x20db34,0x20dc48,0x20e3c0,0x20e3c4,0x20e3c8,0x20e3cc,0x248e18,0x248e84);vi_reads=(0x248db4,0x1f8c14,0x1f8c8c,0x209b90,0x209c10,0x209f7c)
for lo,hi,_ in overlap_rows:rows.append(dict(Name=f'vu_bounded_{lo:x}',Start=hex(lo),End=hex(hi)))
# Animated packet UVs: the original loader and its callees run unchanged in
# both variants; the test compares its scratchpad description with the native
# record rewrite (no VU or DMA execution).
for name,lo,hi in (('uv_loader',0x219520,0x21a528),('mesh_source_next',0x25ca00,0x25ca28),('mesh_packet_next',0x25ca30,0x25ca58),
                   ('mesh_source_start',0x25cb20,0x25cb80),('mesh_packet_start',0x25cb80,0x25cbf8),('uv_flags',0x29ced0,0x29ced8),('uv_descriptor',0x29cfd0,0x29d030),
                   ('skin_flags',0x236aa0,0x236aa8),('skin_table',0x2371f0,0x237210),('morph_flags',0x21b340,0x21b348),('null_data',0x1f99b0,0x1f99b8)):
    rows.append(dict(Name=name,Start=hex(lo),End=hex(hi)))
if a.variant=='adapted':
    rows.append(dict(Name='component_product',Start=hex(0x211ca0),End=hex(0x211cc0)))
    rows.append(dict(Name='inline_light_product',Start=hex(0x23c07c),End=hex(0x23c094)))
fixture,_=prepare(data,rows,{})
sites=[];_,segments,_=elf_parts(data)
if a.variant=='adapted':
    # End only this isolated four-instruction test fragment with JR/NOP.
    fixture=bytearray(fixture);_,fs,_=elf_parts(fixture)
    s=next(s for s in fs if s[0]==1 and s[2]<=0x23c18c<0x23c194<=s[2]+s[4])
    at=s[1]+0x23c18c-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
if a.variant=='original':
    # The scalar CPU reference consumes independently calculated numeric
    # records at two publication points. It executes no VU operation/call.
    fixture=bytearray(fixture);_,fs,_=elf_parts(fixture)
    segment=next(s for s in fs if s[0]==1 and s[2]<=0x239ce0<0x239e00<=s[2]+s[4])
    for pc in range(0x239be0,0x239d00,4):
        at=segment[1]+pc-segment[2];word=int.from_bytes(fixture[at:at+4],'little')
        if word>>26 in (0x12,0x36,0x3e):fixture[at:at+4]=(0x0000482d if pc==0x239c90 else 0).to_bytes(4,'little')
    sites=[f'native 0x{0x239c98:x}\n', f'native 0x{0x239cec:x}\n']
    segment=next(s for s in fs if s[0]==1 and s[2]<=0x215640<0x2156c8<=s[2]+s[4])
    for pc in (0x2155a0, 0x2155a8, 0x2155ac):
        at=segment[1]+pc-segment[2];fixture[at:at+4]=bytes(4)
    sites.append(f'native 0x{0x2155b0:x}\n')
fixture=bytearray(fixture);_,fs,_=elf_parts(fixture)
for lo,hi,stop in overlap_rows:
    s=next(s for s in fs if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    if stop is not None:at=s[1]+stop-s[2];fixture[at:at+8]=(0x03e00008).to_bytes(4,'little')+bytes(4)
    if a.variant=='original':
        # The reference executes no VU operation: COP2 words become NOPs,
        # the VI0 reads clear t1, and the publications use oracles.
        for pc in range(lo,hi if stop is None else stop,4):
            at=s[1]+pc-s[2];word=int.from_bytes(fixture[at:at+4],'little')
            if word>>26 not in (0x12,0x36,0x3e):continue
            if pc in published or pc in published_cone:sites.append(f'native 0x{pc:x}\n')
            else:fixture[at:at+4]=(0x0000482d if pc in vi_reads else 0).to_bytes(4,'little')
if a.variant=='adapted':
    for row in rows:
        lo,hi=int(row['Start'],0),int(row['End'],0)
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            at=s[1]+pc-s[2];word=int.from_bytes(data[at:at+4],'little')
            if word>>26 in (0x12,0x36,0x3e):sites.append(f'native 0x{pc:x}\n')
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(sites)+f'stub 0x{0x12e0c8:x}\nstub 0x{0x12e1c8:x}\nstub 0x{0x213ed0:x}\n')
