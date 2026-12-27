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
rows=[dict(Name='matrix',Start=hex(A(0x217598 if a.variant=='original' else 0x217550)),End=hex(A(0x2175c0))),
      dict(Name='quaternion',Start=hex(A(0x216758 if a.variant=='original' else 0x216730)),End=hex(A(0x216780))),
      dict(Name='object_math',Start=hex(A(0x2496e8 if a.variant=='original' else 0x2495f4)),End=hex(A(0x249714))),
      dict(Name='object_update',Start=hex(A(0x24937c if a.variant=='original' else 0x249288)),End=hex(A(0x24938c))),
      dict(Name='quaternion_euler',Start=hex(A(0x2158e0 if a.variant=='original' else 0x215870)),End=hex(A(0x2159c0)))]
rows.append(dict(Name='sphere_getter',Start=hex(A(0x239ce0)),End=hex(A(0x239e00))))
rows.append(dict(Name='axis_angle',Start=hex(A(0x215640)),End=hex(A(0x2156c8))))
# Object pair overlap (1f8aa0): bounded spill, both basis scales, sphere test.
overlap_rows=[(A(0x1f8b30),A(0x1f8b60),A(0x1f8b58)),(A(0x1f8cc8),A(0x1f8dbc),A(0x1f8db4)),(A(0x1f8dbc),A(0x1f8e64),A(0x1f8e5c))]
# Camera point projection (209aa0): the loop of two projections and the single one.
overlap_rows+=[(A(0x209bd0),A(0x209d54),A(0x209d4c)),(A(0x20a00c),A(0x20a090),A(0x20a088))]
# Segment/sphere contact (1fc4b0) from its post-call label through its own return.
overlap_rows+=[(A(0x1fc4f0),A(0x1fc5a8),None)]
# Packed unit-quaternion keys (1f9d40): each block returns after its store.
overlap_rows+=[(A(0x1f9d74),A(0x1f9db0),A(0x1f9da8)),(A(0x1f9df8),A(0x1f9e34),A(0x1f9e2c)),(A(0x2a492c),A(0x2a49ac),A(0x2a49a4)),(A(0x2a415c),A(0x2a4198),A(0x2a4190)),(A(0x2a4228),A(0x2a4264),A(0x2a425c)),(A(0x2a440c),A(0x2a44b4),A(0x2a44ac)),
              (A(0x2a45d8),A(0x2a4614),A(0x2a460c)),(A(0x2a46d8),A(0x2a4714),A(0x2a470c)),(A(0x2a4798),A(0x2a47d4),A(0x2a47cc))]
# Collision-tree leaf tests: whole leaf functions keep their own returns.
overlap_rows+=[(A(0x1f6be0),A(0x1f6e10),None),(A(0x1f6e10),A(0x1f6ea8),None)]
# Segment against the hit box (1f6740) with its scalar clip helper 1f6670.
overlap_rows+=[(A(0x1f6740),A(0x1f6a38),None),(A(0x1f6670),A(0x1f6740),None)]
# mod001 246760 projection blocks: each span returns after its store.
overlap_rows+=[(A(0x246944),A(0x2469a8),A(0x2469a0)),(A(0x2469b8),A(0x2469d4),A(0x2469cc)),(A(0x2469d8),A(0x246a3c),A(0x246a34)),(A(0x246a4c),A(0x246a68),A(0x246a60)),(A(0x246e1c),A(0x246e94),A(0x246e8c))]
# mod001 1fd110 chain blocks and bone aim: each span returns after its store.
overlap_rows+=[(A(0x1fda08),A(0x1fda90),A(0x1fda88)),(A(0x1fdacc),A(0x1fdafc),A(0x1fdaf4)),(A(0x1fdb54),A(0x1fdb80),A(0x1fdb78)),(A(0x1fdc48),A(0x1fdc74),A(0x1fdc6c)),
               (A(0x1fdeb0),A(0x1fdef4),A(0x1fdeec)),(A(0x1fe790),A(0x1fe7f4),A(0x1fe7ec)),(A(0x1fe598),A(0x1fe68c),A(0x1fe684)),(A(0x1fe68c),A(0x1fe6cc),A(0x1fe6c4))]
# mod001 1fc300 capsule pair: the placement block and the separation block.
overlap_rows+=[(A(0x1fc334),A(0x1fc3d0),A(0x1fc3c8)),(A(0x1fc3f8),A(0x1fc484),A(0x1fc47c))]
# mod001 1fbd60 plane contact: the distance and projection blocks (the local transform
# 1fbdcc is the shared fragment qualified by the bones suite).
overlap_rows+=[(A(0x1fbd64),A(0x1fbdac),A(0x1fbda4)),(A(0x1fbdb8),A(0x1fbdcc),A(0x1fbdc4))]
# mod001 1fbad0 range test: transform and flat length; the full length.
overlap_rows+=[(A(0x1fbaf8),A(0x1fbb60),A(0x1fbb58)),(A(0x1fbb80),A(0x1fbba8),A(0x1fbba0))]
# mod001 2178c0 matrix build: the composition block returns after its four stores.
overlap_rows+=[(A(0x217948),A(0x2179c0),A(0x2179b8))]
# mod001 2202d0 cull transform: the composition (four stores) and the centre transform.
overlap_rows+=[(A(0x2203e0),A(0x220458),A(0x220450)),(A(0x2204a4),A(0x2204d4),A(0x2204cc))]
# mod001 29f5e0 list box query: the node transform.
overlap_rows+=[(A(0x29f674),A(0x29f6a4),A(0x29f69c))]
# mod001 23e0d0 hit frame: the composition and the row product.
overlap_rows+=[(A(0x23e1bc),A(0x23e234),A(0x23e22c)),(A(0x23e300),A(0x23e364),A(0x23e35c))]
# mod001 214590 plane distance: the whole function keeps its own return.
overlap_rows+=[(A(0x214590),A(0x2145c8),None)]
# mod001 20d9d0 sphere sweep: two squared differences and the row scale.
overlap_rows+=[(A(0x20dc20),A(0x20dc40),A(0x20dc38)),(A(0x20dd34),A(0x20dd54),A(0x20dd4c)),(A(0x20e49c),A(0x20e4d8),A(0x20e4d0))]
# mod001 248e40 world position: the whole function (VCALLMS 728/ae8/830, CFC2 of VI0).
overlap_rows+=[(A(0x248e40),A(0x248fc0),None)]
# mod001 20d760 cone targets: the three store spans (|d|^2 record; cone terms; edge terms), each returns after its stores.
overlap_rows+=[(A(0x20d898),A(0x20d8d4),A(0x20d8cc)),(A(0x20d8e0),A(0x20d8fc),A(0x20d8f4)),(A(0x20d920),A(0x20d958),A(0x20d950))]
published_cone=(A(0x20d8c8),A(0x20d8ec),A(0x20d8f0),A(0x20d948),A(0x20d94c))
published=(A(0x1f8d1c),A(0x1f8d94),A(0x1f8e58),A(0x209c94),A(0x209d14),A(0x20a084),A(0x1fc570),A(0x1f9da4),A(0x1f9e28),A(0x2a4994),A(0x2a49a0),A(0x2a418c),A(0x2a4258),A(0x2a4478),A(0x2a44a8),A(0x2a4608),A(0x2a4708),A(0x2a47c8),A(0x1f6c54),A(0x1f6c58),A(0x1f6cb4),A(0x1f6cb8),A(0x1f6d10),A(0x1f6d14),A(0x1f6d68),A(0x1f6da8),A(0x1f6de0),A(0x1f6e74),A(0x1f67fc),A(0x1f6800),A(0x1f69ac),A(0x1f69b0),A(0x1f69c0),A(0x1f69f4),A(0x24699c),A(0x2469c8),A(0x246a30),A(0x246a5c),A(0x246e7c),A(0x1fda70),A(0x1fda7c),A(0x1fda84),A(0x1fdaec),A(0x1fdaf0),A(0x1fdb74),A(0x1fdc68),A(0x1fdee4),A(0x1fdee8),A(0x1fe7e8),A(0x1fe63c),A(0x1fe680),A(0x1fe6c0),A(0x1fc3c0),A(0x1fc3c4),A(0x1fc478),A(0x1fbda0),A(0x1fbdc0),A(0x1fbb24),A(0x1fbb54),A(0x1fbb9c),A(0x2179a8),A(0x2179ac),A(0x2179b0),A(0x2179b4),A(0x220440),A(0x220444),A(0x220448),A(0x22044c),A(0x2204c8),A(0x29f698),A(0x23e21c),A(0x23e220),A(0x23e224),A(0x23e228),A(0x23e358),A(0x2145b8),A(0x20dc34),A(0x20dd48),A(0x20e4c0),A(0x20e4c4),A(0x20e4c8),A(0x20e4cc),A(0x248f18),A(0x248f84));vi_reads=(A(0x248eb4),A(0x1f8d14),A(0x1f8d8c),A(0x209c90),A(0x209d10),A(0x20a07c))
for lo,hi,_ in overlap_rows:rows.append(dict(Name=f'vu_bounded_{lo:x}',Start=hex(lo),End=hex(hi)))
# Animated packet UVs: the original loader and its callees run unchanged in
# both variants; the test compares its scratchpad description with the native
# record rewrite (no VU or DMA execution).
for name,lo,hi in (('uv_loader',A(0x219620),A(0x21a628)),('mesh_source_next',A(0x25cb00),A(0x25cb28)),('mesh_packet_next',A(0x25cb30),A(0x25cb58)),
                   ('mesh_source_start',A(0x25cc20),A(0x25cc80)),('mesh_packet_start',A(0x25cc80),A(0x25ccf8)),('uv_flags',A(0x29cfd0),A(0x29cfd8)),('uv_descriptor',A(0x29d0d0),A(0x29d130)),
                   ('skin_flags',A(0x236ba0),A(0x236ba8)),('skin_table',A(0x2372f0),A(0x237310)),('morph_flags',A(0x21b440),A(0x21b448)),('null_data',A(0x1f9ab0),A(0x1f9ab8))):
    rows.append(dict(Name=name,Start=hex(lo),End=hex(hi)))
if a.variant=='adapted':
    rows.append(dict(Name='component_product',Start=hex(A(0x211da0)),End=hex(A(0x211dc0))))
    rows.append(dict(Name='inline_light_product',Start=hex(A(0x23c17c)),End=hex(A(0x23c194))))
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
    for pc in range(A(0x239ce0),A(0x239e00),4):
        at=segment[1]+pc-segment[2];word=int.from_bytes(fixture[at:at+4],'little')
        if word>>26 in (0x12,0x36,0x3e):fixture[at:at+4]=(0x0000482d if pc==A(0x239d90) else 0).to_bytes(4,'little')
    sites=[f'native 0x{A(0x239d98):x}\n', f'native 0x{A(0x239dec):x}\n']
    segment=next(s for s in fs if s[0]==1 and s[2]<=0x215640<0x2156c8<=s[2]+s[4])
    for pc in (A(0x2156a0), A(0x2156a8), A(0x2156ac)):
        at=segment[1]+pc-segment[2];fixture[at:at+4]=bytes(4)
    sites.append(f'native 0x{A(0x2156b0):x}\n')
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
(a.out/'fixture.elf').write_bytes(fixture);(a.out/'externals.txt').write_text(''.join(sites)+f'stub 0x{A(0x12e1d8):x}\nstub 0x{A(0x12e2d8):x}\nstub 0x{A(0x213fd0):x}\n')
