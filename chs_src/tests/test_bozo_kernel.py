"""Private USA ELF signature tests; no game bytes are checked into this file."""
import sys
import struct
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from vp2_bozo_prepare import elf_parts,overlay_entries
from vp2_bozo_kernel import SPR_WRITER_SITES,LEAFLESS_QUERY_SITES,FULL_SINE_SITES,FULL_COSINE_SITES,EULER_QUATERNION_SITES,POSITIVE_EULER_SITES,DOF_MATRIX_SITES,INVERSE_PIVOT_SITES,OBJECT_UPDATE_POINT_SITES,OBJECT_QUERY_POINT_SITES,OBJECT_LINEAR_SITES,OBJECT_CHANGE_SITES,HERMITE_VECTOR_SITES,SQUAD_SITES,PARTICLE_PUBLICATION_SITES,COOP_KEEP_SITES
from vp2_bozo_kernel import bindings, game_adaptations, frame_adaptations, game_entries, native_game_sites, GUARDS, RETIRED_RANGES,bootstrap_adaptations,bootstrap_tables,overlay_adaptations,overlay_native_sites,_overlay_native_sites,cheat_native_sites,CHEAT_SITES,SCREEN_SITES,display_adaptations,DISPLAY_STORES,startup_clear_adaptations,composition_adaptations,composition_sites,reject_performance_counter_reads

IMAGE=Path(sys.argv.pop(1))


class KernelGuardTests(unittest.TestCase):
    def test_animated_uv_sources(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        for pc in (0x219110,0x219114,0x2187d0,0x219520,0x21a520,0x29cee0,0x29cfd0,0x25ca00,0x25ca30,0x25cb20,0x25cb80):
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<s[2]+s[4])
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_movement_rotation_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x3858c0,0x385948;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)
        data=(IMAGE.parent/'mod001.elf').read_bytes()
        for at in range(0x12bbc8,0x12bc98,4):
            changed=bytearray(data);changed[at]^=1
            with self.subTest(at=hex(at)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_procedural_draw_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        self.assertIn('00247598 0c080788 0c091d4c',overlay_adaptations('mod001',data).splitlines())
        for lo,hi in ((0x247550,0x2475b0),(0x23dd88,0x23ddc8)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_procedural_point_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x2475b0,0x2479e8;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
        for at in range(0x12be08,0x12be48,4):
            changed=bytearray(data);changed[at]^=1
            with self.subTest(at=hex(at)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_procedural_projection_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x247e90,0x248184),(0x247dc0,0x247e88)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_spr_writer_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        sites=overlay_native_sites('mod001',data).splitlines()
        for pc in SPR_WRITER_SITES:self.assertIn('native 0x%x'%pc,sites)
        for lo,hi in ((0x200740,0x2008f0),(0x200d60,0x2013f0),(0x201500,0x201840)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_native_sites('mod001',changed)
    def test_depth_probe_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        self.assertIn('0029a3d8 0c080788 0c0a66c0',overlay_adaptations('mod001',data).splitlines())
        self.assertIn('native 0x29a3dc',overlay_native_sites('mod001',data).splitlines())
        for lo,hi in ((0x253260,0x25345c),(0x29a3b0,0x29a414),(0x29a420,0x29a4c4),(0x29a4d0,0x29a504),(0x299b00,0x299b28),(0x255f38,0x25608c),(0x1f81c0,0x1f8740)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_hit_point_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x3ec880,0x3ec9f0),(0x424b00,0x424c40),(0x448340,0x448390),(0x448390,0x4483c0),(0x4483c0,0x448470),(0x448470,0x448910),(0x46a220,0x46b450),(0x47a1e0,0x47a410),(0x416400,0x416570),(0x39c240,0x39c2ec),(0x41d710,0x41e198),(0x418340,0x4183f4),(0x418550,0x418604),(0x41efe8,0x41f09c),(0x436430,0x4364e4),(0x436678,0x43672c),(0x4387b8,0x43886c),(0x438aa8,0x438b5c),(0x3930c0,0x393750),(0x40eed0,0x40f658),(0x410850,0x411154),(0x392660,0x392860),(0x462f30,0x463550),(0x463a70,0x463d10),(0x463750,0x463940),(0x465250,0x4652c0),(0x465f20,0x466130),(0x467c60,0x467cc8),(0x47ee50,0x47ee84),(0x47f350,0x47f3d8),(0x47f000,0x47f06c),(0x44e6f0,0x44e780),(0x44e780,0x44eec0),(0x44dbb0,0x44e180),(0x3d7c30,0x3d88f0),(0x457240,0x4575f0),(0x4575f0,0x457698),(0x456650,0x4566f0),(0x4566f0,0x456b58),(0x456b60,0x456bf0),(0x456c60,0x456fa0)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)
    def test_particle_draw_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        self.assertIn('0022f05c 0c080788 0c08bc08',overlay_adaptations('mod001',data).splitlines())
        lo,hi=0x22f040,0x22f070;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_particle_lighting_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x22f070,0x22f7f8;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(0x22f1f8,0x22f210,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(range(0x22f200,0x22f210,4)),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_origin_sphere_getter_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x248190,0x248224;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(range(0x2481b4,0x248210,4)),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_particle_sphere_getter_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x22f8c0,0x22f950;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(range(0x22f8e0,0x22f93c,4)),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_object_facing_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x220920,0x220998;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual([0x220920,0x220924,0x220928,0x22092c,0x220938,0x220960,0x220968,0x220974,0x22098c,0x220994],actual)
        for pc in range(0x12b4a8+0xd0,0x12b4a8+0x188,4):
            changed=bytearray(data);changed[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_automatic_camera_distance_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x37d4f0,0x37d5f0;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(range(0x37d55c,0x37d580,4)),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)
    def test_particle_callback_transform_source(self):
        from vp2_bozo_kernel import PARTICLE_CALLBACK_TRANSFORM_SITES
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x415e10,0x415f94;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,0x415ef8,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(PARTICLE_CALLBACK_TRANSFORM_SITES),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)
    def test_particle_publication_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x22e550,0x22efd4;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(0x22eed8,0x22ef1c,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual([pc for pc in PARTICLE_PUBLICATION_SITES if 0x22eed8<=pc<0x22ef1c],actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_squad_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x214b40,0x214d40;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(SQUAD_SITES),sorted(actual+[0x214b40,0x214be8]))
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_hermite_vector_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x2a67a0,0x2a681c;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(HERMITE_VECTOR_SITES),actual)
        for lo,hi in ((0x2a67a0,0x2a681c),(0x2a6880,0x2a68f0)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_dof_matrix_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x2d78f0,0x2d8da8;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(DOF_MATRIX_SITES),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_inverse_pivot_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x216e50,0x21720c;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(INVERSE_PIVOT_SITES),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_object_update_point_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x227c58,0x227d10;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(OBJECT_UPDATE_POINT_SITES),actual)
        for pc in (*range(lo,hi,4),0x2261b0,0x226468,0x22b77c):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_object_query_point_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x227e00,0x227e48;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(OBJECT_QUERY_POINT_SITES),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_object_linear_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x229048,0x229220;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(OBJECT_LINEAR_SITES),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_object_change_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x229478,0x229568;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(OBJECT_CHANGE_SITES),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_euler_quaternion_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x2161c0,0x21662c;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(EULER_QUATERNION_SITES),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_leafless_query_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x1f6e40,0x1f729c;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(LEAFLESS_QUERY_SITES),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_positive_euler_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x2158c0,0x215d40;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(list(POSITIVE_EULER_SITES),actual)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_terrain_height_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x252d30,0x253244;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    def test_height_bound_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x3eb390,0x3eb504;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)
    def test_corner_bound_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x3ed664,0x3ed8c0;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)
    def test_record_initialization_delay(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes()
        words={0x3dcee8:0x3c011000,0x3dceec:0x8c360000,0x3dcf10:0x3c011000,0x3dcf14:0x8c220000,
               0x3dcf18:0x561023,0x3dcf1c:0x2c41003f,0x3dcf20:0x10200005,0x3dcf30:0x1000fff7}
        self.assertEqual(overlay_adaptations('mod003',data),'003dea08 ac220010 00000000\n00426698 0c043428 00000000\n004266a0 3c010001 10000013\n004266a4 24060002 00000000\n003ded80 ac200000 00000000\n003dae64 0c04892a 00000000\n003daf64 0c048aba 00000000\n003daf70 0c04892a 00000000\n003dcee8 3c011000 00000000\n003dceec 8c360000 00000000\n003dcf10 3c011000 00000000\n003dcf14 8c220000 00000000\n003dcf18 00561023 00000000\n003dcf1c 2c41003f 00000000\n003dcf20 10200005 00000000\n003dcf30 1000fff7 00000000\n003d8e78 dfbf0000 0c0f6344\n003d8e7c 03e00008 00000000\n003d8e80 27bd0010 dfbf0000\n003d8e84 00000000 03e00008\n003d8e88 00000000 27bd0010\n004479cc 03e00008 08111e60\n004576ec 03e00008 08115da8\n0044cf5c 0c044c5c 0c1132f8\n0044cc44 0c044c5c 0c1132f8\n00448434 0c044c5c 0c1120e4\n00463510 0c044c5c 00000000\n00463bf0 0c044c5c 00000000\n00463c10 0c044c5c 00000000\n00463790 0c0bbc90 0c087228\n003d85a8 3c010036 100000a9\n003d7fe8 8e0509c4 10000121\n003d7e30 0c044c5c 0c087228\n003d7e34 0007393e 2664ff70\n0037a400 0c048368 0c0debf0\n0037a404 8c840094 24840090\n004593b4 0c080788 0c1164dc\n')
        _,segments,_=elf_parts(data);lo,hi=0x3dced8,0x3dcf9c
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)
        lo,hi=0x3dae40,0x3dafbc
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_field_distance_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x37e0d8,0x37e198;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_field_frame_pacing_retirement(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x3dea00,0x3dea2c),(0x3ded7c,0x3ded88)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_movement_distance_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x3cb548,0x3cb608),(0x37e9f8,0x37ea5c),(0x4165c0,0x416620),(0x380cd0,0x380d48),(0x387788,0x38781c),(0x385200,0x385314),(0x38512c,0x3851a8),(0x442480,0x44255c),(0x417e70,0x418038)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_animation_movement_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x44b720,0x44bd8c;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(actual,list(range(0x44b924,0x44b948,4)))
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_particle_motion_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x40e660,0x40eda8;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        actual=[pc for pc in range(lo,hi,4) if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')>>26 in (0x12,0x36,0x3e)]
        self.assertEqual(len(actual),26)
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_particle_physics_source(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        lo,hi=0x410080,0x41084c;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_animation_precache_raster_budget(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        patches=overlay_adaptations('mod003',data)
        for patch in ('00426698 0c043428 00000000','004266a0 3c010001 10000013','004266a4 24060002 00000000'):
            self.assertIn(patch,patches)
        lo,hi=0x426460,0x426884;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_cheat_sites(self):
        # Issue #6: every cheat site is listed after the module's own sites and refuses a changed word; issue #25: the
        # screen size sites after them, the same way.
        for name in sorted({*CHEAT_SITES,*SCREEN_SITES}):
            sites=CHEAT_SITES.get(name,())+SCREEN_SITES.get(name,())
            path=IMAGE.parent/f'{name}.elf'
            if not path.exists():continue
            data=path.read_bytes();_,segments,_=elf_parts(data)
            self.assertEqual(overlay_native_sites(name,data),_overlay_native_sites(name,data)+''.join(f'native 0x{pc:x}\n' for pc,_ in sites))
            for pc,_ in sites:
                s=next(s for s in segments if s[0]==1 and s[2]<=pc<s[2]+s[4])
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(module=name,pc=hex(pc)),self.assertRaises(ValueError):cheat_native_sites(name,bytes(changed))

    def test_battle_voice_request(self):
        data=(IMAGE.parent/'mod028.elf').read_bytes();_,segments,_=elf_parts(data)
        self.assertIn('native 0x37422c\n',_overlay_native_sites('mod028',data))
        s=next(s for s in segments if s[0]==1 and s[2]<=0x37422c<s[2]+s[4])
        changed=bytearray(data);changed[s[1]+0x37422c-s[2]]^=1
        with self.assertRaises(ValueError):_overlay_native_sites('mod028',bytes(changed))

    def test_field_debug_font_owner(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        self.assertEqual(_overlay_native_sites('mod003',data),'native 0x3dba2c\nnative 0x3dc6dc\nnative 0x3dc8d4\nnative 0x3dc974\nnative 0x3decc0\nnative 0x37f004\nnative 0x3f3a58\nnative 0x468618\nnative 0x466ad8\nnative 0x468cf0\nnative 0x469094\nnative 0x4662d4\nnative 0x468620\nnative 0x466740\nnative 0x37a404\nnative 0x37a410\nnative 0x410810\nnative 0x3debc4\nnative 0x3d9104\nnative 0x3d8e6c\nnative 0x3d8e7c\nnative 0x3da1e0\nnative 0x4479c4\nnative 0x4479d0\nnative 0x4576e4\nnative 0x4576f0\nnative 0x44ccf0\nnative 0x44cd84\nnative 0x44cf60\nnative 0x44cc48\nnative 0x44d150\nnative 0x448438\nnative 0x463a70\nnative 0x463c18\nnative 0x463794\nnative 0x465250\nnative 0x466124\nnative 0x467c60\nnative 0x47f350\nnative 0x3bbd90\nnative 0x46a538\nnative 0x46ac88\nnative 0x46b058\nnative 0x44e990\nnative 0x44df70\nnative 0x47ede8\nnative 0x486a48\nnative 0x486dc0\nnative 0x46f064\nnative 0x46e9c4\nnative 0x46f8f8\nnative 0x470060\nnative 0x46fb00\nnative 0x46fb08\nnative 0x46fb38\nnative 0x46fb84\nnative 0x46fbd0\nnative 0x46fbd4\nnative 0x46fc40\nnative 0x46fc4c\nnative 0x46fca4\nnative 0x46fcc0\nnative 0x46fd00\nnative 0x46fd04\nnative 0x46fdec\nnative 0x46fdf8\nnative 0x46fe38\nnative 0x46fe64\nnative 0x46fea8\nnative 0x46feac\nnative 0x46ffd0\nnative 0x46ffd4\nnative 0x46fff8\nnative 0x46fffc\nnative 0x470024\nnative 0x470028\nnative 0x470c9c\nnative 0x470e98\nnative 0x470ff4\nnative 0x470ff8\nnative 0x47105c\nnative 0x4710a8\nnative 0x4710d0\nnative 0x471104\nnative 0x4711f0\nnative 0x4711f4\nnative 0x471200\nnative 0x471204\nnative 0x47120c\nnative 0x471210\nnative 0x471218\nnative 0x4568f0\nnative 0x456d64\nnative 0x46db20\nnative 0x46e028\nnative 0x472250\nnative 0x472708\nnative 0x4721ac\nnative 0x471c74\nnative 0x471628\nnative 0x471b7c\nnative 0x471b84\nnative 0x471bc8\nnative 0x471be8\nnative 0x471c24\nnative 0x471c44\nnative 0x46d7e4\nnative 0x46e8a0\nnative 0x3d85ac\nnative 0x3d7e60\nnative 0x3d7ec8\nnative 0x3d7d50\nnative 0x4593b8\n'+''.join(f'native 0x{pc:x}\n' for pc in (0x3eb474,0x3eb478,0x3eb47c,0x3eb484,0x3eb488,0x3eb490,*range(0x3ed6ac,0x3ed708,4),*range(0x3ed770,0x3ed7cc,4),0x46f190,0x46f374,0x46f37c,0x46f3a4,0x46f3e0,0x46f420,0x46f43c,0x46f478,0x46f480,0x46f4a4,0x46f4a8,0x46f4e4,0x46f4e8,0x46f550,0x46f558,0x46f588,0x46f58c,0x46f5c4,0x46f5cc,0x46ebd0,0x46ebd4,0x46ec20,0x46ec48,0x46ec54,0x46ec74,0x46ec80,0x46ec88,0x46ece8,0x46ed30,0x46ed34,0x46ed8c,0x46edac,0x46edb8,0x46edc0,0x46edc4,0x46edcc,0x46edd0,0x46ee30,0x46ee34,0x46ee3c,0x46ee40)))
        lo,hi=0x3debac,0x3debd0;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_native_sites('mod003',changed)

    def test_settings_tabs_sites(self):
        # The Settings page's Video / Quit tabs (bozo/native_settings_tabs.cpp): each site's word is checked.
        data=(IMAGE.parent/'mod017.elf').read_bytes();_,segments,_=elf_parts(data)
        self.assertEqual(overlay_native_sites('mod017',data),''.join(f'native 0x{pc:x}\n' for pc in (
            0x49fb6c,0x49fc04,0x49fc20,0x49fc28,0x49fc30,0x49ffa8,0x4a0158,0x4a01e8,0x4a10d4,0x4a10e0,0x4a1640,0x4a2854,0x4a2f24,0x4a3818,0x4a5e38)))
        for pc in (0x49fb6c,0x4a10e0,0x4a3818,0x4a5e38):
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_native_sites('mod017',changed)

    def test_flat_fade_sources(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        self.assertIn(dict(Name='native_flat_fade_draw',Start='0x3d8e50',End='0x3d8e90'),overlay_entries('mod003',data))
        for lo,hi in ((0x3d8e50,0x3d8e90),(0x3d8e90,0x3d9d14),(0x3da1e0,0x3da320)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in (lo,(lo+(hi-lo)//2)&~3,hi-4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_fis_resource_sources(self):
        data=(IMAGE.parent/'mod003.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x44cbe0,0x44d150),(0x44d150,0x44d2a8)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in (lo,(lo+(hi-lo)//2)&~3,hi-4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod003',changed)

    def test_bone_matrix_sources(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x2370dc,0x2371d0
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in (lo,0x237124,0x237184,hi-4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
        for at in (0x12b4a8+0x1f0,0x12b4a8+0x248,0x12b4a8+0x8a0,0x12b4a8+0x958):
            changed=bytearray(data);changed[at]^=1
            with self.subTest(at=hex(at)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_pair_distance_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x1fecc0,0x1fed10
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_camera_scale_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x20f140,0x20f1bc
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_model_parameter_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x23c140,0x23c1d0
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_inverse_selector_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x248460,0x248530
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
        for at in (0x12b4a8+0x7f0,0x12b4a8+0x800,0x12b4a8+0x834):
            changed=bytearray(data);changed[at]^=1
            with self.subTest(at=hex(at)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_column_inverse_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x216bb0,0x216c60
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_transposed_inverse_and_constraint_caller_sources(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x216c60,0x216d40),(0x1fca40,0x1fd010)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_inverse_cosine_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x214d40,0x214ff0
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_quaternion_interpolation_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x2150d0,0x2152a0
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_three_sine_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x214ff0,0x2150d0
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
        for at in range(0x12b4a8+0x9f0,0x12b4a8+0xaa8,4):
            changed=bytearray(data);changed[at]^=1
            with self.subTest(at=hex(at)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_velocity_loop_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x1fe7a8,0x1fe85c
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_point_direction_source(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data);lo,hi=0x1fb5a0,0x1fb6b8
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_full_transform_sources(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x1fb2f4,0x1fb31c),(0x1fb4ec,0x1fb514),(0x1fb77c,0x1fb7a4),
                      (0x1fbccc,0x1fbcf4),(0x1fbd60,0x1fbea8)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_motion_source(self):
        for name,lo,hi in (('mod001',0x1fc8e0,0x1fca3c),('mod001',0x1fc760,0x1fc8e0),('mod001',0x1fc5d0,0x1fc760),('mod001',0x1fdd10,0x1fdd88),('mod001',0x211fa0,0x212850),('mod001',0x1fc2dc,0x1fc388),('mod001',0x1fc4b0,0x1fc5d0),('mod001',0x1fbf30,0x1fc080),('mod001',0x1fdd88,0x1fdf24),('mod001',0x211eb0,0x211fa0),('mod001',0x1fc144,0x1fc1f8),('mod001',0x1fc3f0,0x1fc4b0),('mod001',0x1fbeb0,0x1fbf30),('mod001',0x1fe0e0,0x1fe158),('mod003',0x37a1f0,0x37a204)):
            data=(IMAGE.parent/(name+'.elf')).read_bytes();_,segments,_=elf_parts(data)
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations(name,changed)

    def test_linear_transform_sources(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x1fb0e4,0x1fb104),(0x1fb1fc,0x1fb21c),(0x1fb32c,0x1fb34c),(0x1fb524,0x1fb544)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_angle_visibility_program(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes()
        for at in (0x12b4a8+0xc90,0x12b4a8+0xd20,0x12b4a8+0xd5c):
            changed=bytearray(data);changed[at]^=1
            with self.subTest(at=hex(at)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)
    @classmethod
    def setUpClass(cls):
        cls.data=IMAGE.read_bytes()
        _,cls.segments,_=elf_parts(cls.data)

    def test_valid_binding_ranges(self):
        declarations=bindings(self.data).splitlines()
        expected={pc for lo,hi in RETIRED_RANGES for pc in range(lo,hi,4)}
        self.assertEqual({int(line.split()[1],0) for line in declarations if line.startswith('stub ')},expected)
        self.assertNotIn('stub 0x141448',declarations)
        self.assertIn('native 0x141348',declarations)
        self.assertIn('native 0x141310',declarations)
        self.assertIn('native 0x141938',declarations)
        self.assertIn('native 0x149990',declarations)
        _,_,sections=elf_parts(self.data)
        for line in declarations:
            if line.startswith('native '):
                pc=int(line.split()[1],0)
                self.assertTrue(any(s[2]&6==6 and s[3]<=pc and pc+4<=s[3]+s[5] for s in sections))
        self.assertNotIn('native 0x14132c',declarations) # jal: engine prohibits inline control hooks

    def test_display_selection_retirement(self):
        lines=display_adaptations(self.data).splitlines()
        self.assertEqual([int(line.split()[0],16) for line in lines],list(DISPLAY_STORES))
        self.assertTrue(all(line.endswith('00000000') for line in lines))
        lo,hi=0x1141f0,0x1144f4;s=next(s for s in self.segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(self.data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):display_adaptations(changed)

    def test_startup_physical_clear_retirement(self):
        self.assertEqual(startup_clear_adaptations(self.data),'00100708 0c048aba 00000000\n')
        lo,hi=0x100694,0x100744;s=next(s for s in self.segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            changed=bytearray(self.data);changed[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):startup_clear_adaptations(changed)

    def test_native_bootstrap_guards(self):
        patches=bootstrap_adaptations(self.data).splitlines()
        self.assertEqual(len(patches),7)
        self.assertEqual(bootstrap_tables(self.data)[:8],b'VPBK'+struct.pack('<I',32))
        for lo,hi in ((0x10087c,0x100930),(0x145c98,0x145cf0)):
            segment=next(s for s in self.segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                data=bytearray(self.data);data[segment[1]+pc-segment[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):bootstrap_adaptations(data)

    def test_overlay_initializer(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes()
        entries=overlay_entries('mod001',data);self.assertEqual(len(entries),54)
        self.assertIn(dict(Name='native_empty_child_draw',Start='0x2074a0',End='0x2074e0'),entries)
        self.assertIn(dict(Name='ui_transition_002ea350',Start='0x2ea210',End='0x2ea5b0'),entries)
        self.assertIn(dict(Name='camera_method_001e7f80',Start='0x1e7f80',End='0x1e7fa0'),entries)
        self.assertEqual(entries[0],dict(Name='module_initializer_0035da00',Start='0x35da00',End='0x35da30'))
        _,segments,_=elf_parts(data)
        for lo,hi in ((0x2074a0,0x2074e0),(0x35da00,0x35e210),(0x35e210,0x35e27c),(0x29e140,0x29e180),
                      (0x1e7ed0,0x1e8120),(0x1fad30,0x1fadb0),(0x2ea210,0x2ea5b0),(0x35d160,0x35d184)):
            segment=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                altered=bytearray(data);altered[segment[1]+pc-segment[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_entries('mod001',altered)
        second=(IMAGE.parent/'mod002.elf').read_bytes()
        self.assertEqual(len(overlay_entries('mod002',second)),2)

    def test_graphics_enable_retirement(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes()
        self.assertEqual(overlay_adaptations('mod001',data).splitlines(),[
            '00218130 10600005 100000ef',
            '00308b0c 0c080788 0c0c22b4',
            '00308b10 8c2435e0 24a4ff70',
            '00234f8c 0c080788 0c08d3d4',
            '00234f90 8c2435e0 00000000',
            '0021d79c 0c080788 0c0875d8',
            '0021d7a0 8c2435e0 0080202d',
            '0021da2c 0c080788 0c08767c',
            '0021da30 8c2435e0 0080202d',
            '00255a4c 0c080788 0c095684',
            '00255a50 8c2435e0 24a4fdf0',
            '00307050 0c048368 0c0c1bfc',
            '00307054 8c840094 00000000',
            '00309f10 0c0c1de4 00000000',
            '00309f20 fc220090 00000000',
            '00309fb0 0c0482ec 00000000',
            '0030cd44 3c011000 00000000',
            '0030cd4c 8c230000 00000000',
            '0030cd50 00621021 00000000',
            '0030cd54 3042000f 00000000',
            '0030cd58 00021100 00000000',
            '0030cd5c 02021021 00000000',
            '003068d0 3c011000 00000000',
            '003068d4 00102402 00000000',
            '003068d8 8c230000 00000000',
            '003068dc 00823021 00000000',
            '003068e8 000310c0 00000000',
            '003068ec 00431023 00000000',
            '003068f0 00468821 00000000',
            '003068f8 02338821 00000000',
            '00306a44 3c011000 00000000',
            '00306a4c 8c340000 00000000',
            '00306a78 3c011000 00000000',
            '00306a7c 8c220000 00000000',
            '00306a80 00541023 00000000',
            '00306a84 2c41002b 00000000',
            '00306a8c 3c011000 00000000',
            '00306a94 8c340000 00000000',
            '00249730 ac22e000 00000000',
            '002074c8 dfbf0000 0c081d20',
            '002074cc 03e00008 00000000',
            '002074d0 27bd0010 dfbf0000',
            '002074d4 00000000 03e00008',
            '002074d8 00000000 27bd0010',
            '00221200 0c0a758c 00000000',
            '00221454 4100fffa 00000000',
            '00221468 0c04df3e 00000000',
            '002215fc 0c0a756c 00000000',
            '0022162c 4100fffa 00000000',
            '00221640 0c04df3e 00000000',
            '002087ec 0c080788 00000000',
            '002cb34c 0c080788 0c087228',
            '00239eec 0c080788 0c087228',
            '002dbc8c 0c080788 0c0b6f14',
            '0029a3d8 0c080788 0c0a66c0',
            '002d920c 0c080788 0c0b6474',
            '0020599c 0c080788 0c081658',
            '0022f05c 0c080788 0c08bc08',
            '002e0a4c 0c080788 0c0b8284',
            '002b5a4c 0c080788 0c0ad684',
            '00247598 0c080788 0c091d4c',
            '0022ed50 1a600009 10000009',
            '0022ef48 1a600009 10000009',
            '00219114 184000d2 100000d2',
            '0025a92c 0c080788 0c087228',
            '002f35c0 0c0bbc90 0c087228',
            '002ec8a0 0c0bbc90 0c087228',
            '002bc118 afa2003c 080af074',
            '002bc020 3c011001 080af034',
            '002bc024 ac20b420 00000000',
            '001ef764 0c07bd4a 00000000',
            '001ef76c 0c07c0ce 00000000',
            '001ef940 0c050468 0807be78',
            '001ef9e8 ac430000 03e00008',
            '001ef9ec 0000282d 27bd0010',
            '001f038c 8ca30000 00000000',
            '001f039c 00641824 00000000',
            '001f03a4 00661825 00000000',
            '001f03a8 aca30000 00000000',
            '002020c4 3c011001 0808083a',
            '002020c8 2402fffd 00000000',
            '0029e110 4a00fc3e 00000000',
            '0029e114 4b1f043d 00000000',
            '0029e1fc 0c080788 00000000',
            '0029e0a0 a0820050 00000000',
            '0029e0ac 0c080788 00000000',
            '0029e060 a0820050 00000000',
            '0029e06c 0c080788 00000000',
            '002bedf4 4080c000 00000000',
            '002bedf8 4080c004 00000000',
            '002bedfc 4080c005 00000000',
            '002bee00 4080c006 00000000',
            '002bee04 4080c007 00000000',
            '00208990 0c080788 00000000',
            '002084c0 0c080788 00000000',
            '0029cc7c 00a0302d 0220202d',
            '0029cc80 0c044c5c 0c0402cc',
            '0029ce14 00a0302d 0260202d',
            '0029ce18 0c044c5c 0c0402cc',
            '0029cb00 00a0302d 0220202d',
            '0029cb04 0c044c5c 0c0402cc',
            '002c3b74 8c220000 00000000',
            '002c3b78 10000015 080b0ef8'])
        self.assertEqual(_overlay_native_sites('mod001',data),''.join(f'native 0x{pc:x}\n' for pc in (
        *(pc for pc,_ in COOP_KEEP_SITES),
        *LEAFLESS_QUERY_SITES,
        *FULL_SINE_SITES,
        *FULL_COSINE_SITES,
        *EULER_QUATERNION_SITES,
        *POSITIVE_EULER_SITES,
        *DOF_MATRIX_SITES,
        *INVERSE_PIVOT_SITES,
        *OBJECT_UPDATE_POINT_SITES,
        *OBJECT_QUERY_POINT_SITES,
        *OBJECT_LINEAR_SITES,
        *OBJECT_CHANGE_SITES,
        *HERMITE_VECTOR_SITES,
        *SQUAD_SITES,
        *PARTICLE_PUBLICATION_SITES,
        0x219110,
        0x22f060,0x247dc0,
        0x247600,0x247990,0x2479c0,0x24759c,0x247a40,0x247d60,0x247d90,
        0x2dbca0,0x2dbd74,0x2dc588,0x2dbc90,0x2dc5c0,
        0x2d9220,0x2ccee0,0x2d1760,0x2da840,0x2d9210,0x2da870,
        0x255a60,0x254fd0,0x2548a0,0x253670,0x256308,0x255a50,   # lens flare (native_flare.cpp)
        0x220194,   # occlusion pass close (native_occlusion.cpp)
        0x21d7a0,0x21da30,   # frame switches 1537e0 / 153880 (native_scene.cpp)
        0x23d610,0x29d8b0,   # texture lookups: slots kept for a dropped offscreen target (native_scene.cpp)
        0x1fd014,   # chain push initialisation (native_math.cpp)
        0x2e0a50,0x2b5a50,0x2084c4,
        0x2059b0,0x206708,0x2059a0,0x206730,
        *range(0x252dc8,0x252e24,4),0x252edc,0x252ee0,0x252ee4,0x252eec,0x252ef0,0x252ef8,
        0x2bef00,0x2bef18,
        0x1ffd88,
        0x29a3dc,
        *SPR_WRITER_SITES,
        0x2370e8,0x2370ec,0x2370f0,0x2370f4,0x2370fc,0x237100,0x237104,0x237108,
        0x23710c,0x237110,0x237114,0x237118,0x237124,0x237160,0x237164,0x237168,0x23716c,
        0x237170,0x237174,0x237178,0x23717c,0x237180,0x237184,0x237188,0x23718c,0x237190,
        0x23719c,0x2371b8,0x2371bc,0x2371c0,0x2371c4,0x2371c8,
        0x21812c,0x237468,0x23746c,0x237474,0x23747c,0x2374a4,
        0x2074bc,0x2074cc,0x30cd44,0x3068d0,0x306a44,0x306a84,0x306b18,
        0x30ecc0,0x30ede0,0x30edec,0x30ee04,0x30ee38,0x30ee78,0x30eeb4,0x30eee8,0x30ef30,0x30ec50,0x30c3f0,
        0x214440,0x2e9500,0x2e95cc,0x2e9a50,0x2e97e0,0x2e9490,0x2e9d50,0x2ea014,0x2ea1f8,0x2eabd0,0x2ead50,0x2eaf3c,0x2eb144,0x2eb1ac,0x2eb1c0,0x2eb1e0,0x2eb200,0x2eb238,
            0x29e0a0,0x2c3b74,0x29cb30,0x29cc7c,0x29ce14,0x29ce30,0x29cb00,0x29e060,
            0x208994,0x29ae80,0x29b1a8,0x29c9f8,0x2204c0,0x220be0,0x29e33c,0x29e344,
            0x220f6c,0x221194,0x221208,0x221440,0x221604,0x221618,0x221648,0x2087f0,
            0x221598,0x22159c,0x21c8dc,0x21c8e0,0x21c8e8,0x21c8ec,0x21c91c,0x21c920,0x21c924,0x21c928,0x2cb350,0x2f35c4,0x2ea860,
            0x2e8f80,0x2e8f98,0x2e73b0,0x2e73e0,0x2e7410,0x2e743c,0x2e7460,0x2f0c90,0x2eea20,0x2e82a4,0x2ec8a4,0x2ec1c8,0x2ec1e0,
            0x2efcf0,0x2efe98,0x2eb260,0x2ea9e8,0x2ea8e0,0x2f2ad0,0x311f50,0x2f0f00,0x2f117c,0x2f1070,0x30957c,0x308b08,0x307048,0x234f88,0x2f0680,0x2f068c,0x2ef630,0x2ef3f0,0x2eb484,0x2eb984,0x2eb9cc,0x2eba18,0x2eba5c,0x2eba68,0x2bbec0,0x2bc0d0,0x2bc0e0,0x2ba570,0x1ef5f8,0x1ef814,0x1f0338,0x1f03a0,0x1ef930,
            0x1f4490,0x1f4840,0x2bd9c0,0x2bd8b0,0x2bd4d8,0x2be2b0,0x2be920,0x239e70,0x239ef0,0x25a930,0x25a940,0x25b9d0,0x25bccc,0x25acbc,0x214288,0x2f2ca0,0x2f2e68,0x2f2c20,0x310340,0x310444,0x3101b0))+'stub 0x2b8fa0\nstub 0x2b9460\nstub 0x1f03c8\nstub 0x1f81c0\n')
        _,segments,_=elf_parts(data)
        for lo,hi in ((0x249620,0x24a338),(0x202050,0x202100),(0x29e0d0,0x29e12c),
                      (0x29e130,0x29e210),(0x338e40,0x338e50),(0x338e50,0x339560),
                      (0x29dfb0,0x29e0c4),(0x312180,0x313000),(0x314038,0x31403c),
                      (0x217450,0x2174c0),(0x215770,0x2158c0),(0x215540,0x2155c8),(0x2075a0,0x2076e0),(0x2074a0,0x2074e0),(0x216630,0x216680),(0x2493c0,0x249620),(0x249170,0x249290),(0x211ca0,0x211cc0),(0x2c3ad0,0x2c4238),(0x29cb30,0x29ce58),
                      (0x29ca20,0x29cb30),(0x2b8e90,0x2b8eb4),(0x314100,0x314500),(0x208800,0x2089ac),(0x2091f0,0x20965c),(0x2096c0,0x209718),(0x2bede0,0x2bef9c),(0x248ec0,0x24916c),(0x213ed0,0x213ff4),(0x214000,0x21410c),(0x35dc90,0x35de90),(0x216d40,0x216e4c),(0x213a50,0x213d9c),(0x216860,0x216960),
                      (0x208bd0,0x2090d8),(0x207c70,0x2080c8),(0x208260,0x208370),(0x20f340,0x20f838),(0x207bc0,0x207c70),(0x2204c0,0x220c14),
                      (0x29e210,0x29e278),(0x29e320,0x29e3a4),(0x220f30,0x220fb8),(0x221160,0x22167c),
                      (0x29d630,0x29d6ac),(0x29d5b0,0x29d62c),(0x29de60,0x29df6c),(0x2087d0,0x208800),(0x208770,0x2087c0),(0x21c8a0,0x21c950),
                      (0x2cb330,0x2cb360),(0x2cb2c0,0x2cb310),(0x2cb500,0x2cb790),
                      (0x2f35a0,0x2f35d4),(0x2f3660,0x2f37a0),(0x2ea860,0x2ea8d0),(0x220fc0,0x221160),(0x313fe0,0x314020),
                      (0x2e73b0,0x2e747c),(0x2f0c90,0x2f0d20),(0x2eea20,0x2eea80),(0x2eec30,0x2eedf8),(0x2e7d50,0x2e8538),(0x2ec880,0x2ec8c0),
                      (0x2ec120,0x2ec1e0),(0x2ec1e0,0x2ec250),(0x2ec250,0x2ec4d0),(0x2efcf0,0x2efec0),(0x2eb260,0x2ebaa0),(0x2bbec0,0x2bc0dc),(0x2bc0e0,0x2bc21c),(0x2bc230,0x2bc2f4),(0x2ba500,0x2ba5d0),(0x1f01a0,0x1f0250),(0x2ee4e0,0x2ee820),
                      (0x1ef5f8,0x1ef830),(0x1f05c8,0x1f061c),(0x1f07e8,0x1f080c),(0x1f0820,0x1f088c),(0x2ba3a0,0x2ba4f8),(0x1f0410,0x1f0444),(0x1f4890,0x1f49c0),(0x2ba2b0,0x2ba2d4),(0x313e00,0x313ea0),(0x1f0338,0x1f03b4),(0x1ef930,0x1ef9f8),
                      (0x1f1e70,0x1f2040),(0x1f2040,0x1f26e8),(0x1f26e8,0x1f4490),(0x1f4490,0x1f4870),(0x2bde28,0x2bde60),(0x35ba70,0x35ba80),(0x2b8fa0,0x2b91e0),(0x2bd8b0,0x2bdb20),(0x2b9e00,0x2b9f40),
                      (0x2b9460,0x2b9a80),(0x2bdf00,0x2be4e0),(0x2bd300,0x2bd8b0),(0x2be920,0x2be9a0),(0x2bc0e0,0x2bc230),(0x1f03b8,0x1f0410),(0x239be0,0x239d00),(0x312c50,0x312c98),(0x312d10,0x312e38),(0x23c07c,0x23c08c),(0x239e70,0x239ea8)):
            segment=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                altered=bytearray(data);altered[segment[1]+pc-segment[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',altered)

    def test_menu_hblank_retirement(self):
        data=(IMAGE.parent/'mod002.elf').read_bytes()
        self.assertEqual(overlay_adaptations('mod002',data).splitlines(),[
            '00367a4c ac220010 00000000','00367f60 ac200000 00000000','003666f4 0c048aba 00000000','00377aac 03e00008 08087228'])
        _,segments,_=elf_parts(data);lo,hi=0x366ff0,0x367f64
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            altered=bytearray(data);altered[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod002',altered)
        lo,hi=0x3665d0,0x366744
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            altered=bytearray(data);altered[s[1]+pc-s[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod002',altered)
        for lo,hi in ((0x377a80,0x377ab4),(0x377960,0x377a80),(0x377ac0,0x37823c),(0x377940,0x37795c)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                altered=bytearray(data);altered[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod002',altered)

    def test_native_model_filter_source_mutations(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x239ed0,0x239f00),(0x25a910,0x25a940),(0x25a940,0x25bd00),(0x214200,0x2142d4),(0x2142e0,0x2143bc),(0x214110,0x2141f4),(0x2f2c20,0x2f2c90),(0x2f2ca0,0x2f2e88),(0x2dbc70,0x2dbca0),(0x2dbca0,0x2dc5b4),(0x2dc710,0x2dc82c),(0x2dc850,0x2dc868),(0x2dbc50,0x2dbc6c),(0x2c8090,0x2c81e0)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_frame_copy_writer_guards(self):
        data=(IMAGE.parent/'mod001.elf').read_bytes();_,segments,_=elf_parts(data)
        for lo,hi in ((0x2c7590,0x2c8084),(0x2dc5c0,0x2dc708)):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                changed=bytearray(data);changed[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):overlay_adaptations('mod001',changed)

    def test_every_guarded_word_rejects_mutation(self):
        for lo,hi in GUARDS:
            segment=next(s for s in self.segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                data=bytearray(self.data)
                data[segment[1]+pc-segment[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                    bindings(data)

    def test_invalid_or_truncated_image_rejects(self):
        for data in [b'',bytes(80),self.data[:128]]:
            with self.assertRaises((ValueError,struct.error)):
                bindings(data)

    def test_game_timing_adaptations(self):
        self.assertEqual(game_adaptations(self.data).splitlines(),[
            '001002f4 ac220010 00000000','00100300 ac200000 00000000'])
        segment=next(s for s in self.segments if s[0]==1 and s[2]<=0x1002c0<0x100304<=s[2]+s[4])
        for pc in range(0x1002c0,0x100304,4):
            data=bytearray(self.data)
            data[segment[1]+pc-segment[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                game_adaptations(data)

    def test_worker_entry(self):
        self.assertEqual(game_entries(self.data),[
            dict(Name='worker_entry_0011d4e0',Start='0x11d400',End='0x11d6e0'),
            dict(Name='thread_adjustor_00107dc0',Start='0x107dc0',End='0x107dc8'),
            dict(Name='thread_adjustor_00107dd0',Start='0x107dd0',End='0x107dd8'),
            dict(Name='object_constructor_001013d0',Start='0x1013d0',End='0x1013ec'),
            dict(Name='object_accessor_001010a0',Start='0x1010a0',End='0x1010ac'),
            dict(Name='object_accessor_001010b0',Start='0x1010b0',End='0x1010bc'),
            dict(Name='bounded_string_compare_00134b60',Start='0x134a50',End='0x134c08'),
            dict(Name='string_search_00134ed8',Start='0x134dc8',End='0x134e38')])
        segment=next(s for s in self.segments if s[0]==1 and s[2]<=0x11d400<0x11d6e0<=s[2]+s[4])
        for pc in range(0x11d400,0x11d6e0,4):
            data=bytearray(self.data)
            data[segment[1]+pc-segment[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError): game_entries(data)
        for lo,hi in ((0x107dc0,0x107de0),(0x1013d0,0x1013f0),(0x1010a0,0x1010e0),(0x154e90,0x154f30),(0x134a50,0x134c08),(0x134dc8,0x134e38)):
            segment=next(s for s in self.segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in range(lo,hi,4):
                data=bytearray(self.data);data[segment[1]+pc-segment[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):game_entries(data)

    def test_boot_seed_site(self):
        self.assertEqual(native_game_sites(self.data),'native 0x1003c4\nnative 0x11fa70\nnative 0x11f54c\nnative 0x113170\nnative 0x102650\nnative 0x102998\nnative 0x105a10\nnative 0x105b38\nnative 0x105920\nnative 0x1059f0\nnative 0x1181e0\n'+composition_sites()+'native 0x1205a0\nnative 0x120750\nnative 0x120b20\nnative 0x120948\nnative 0x120e3c\nnative 0x120e48\nnative 0x116020\nnative 0x1157e0\n')
        segment=next(s for s in self.segments if s[0]==1 and s[2]<=0x1003bc<0x1003dc<=s[2]+s[4])
        for pc in range(0x1003bc,0x1003dc,4):
            data=bytearray(self.data);data[segment[1]+pc-segment[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):native_game_sites(data)

    def test_unused_performance_counter_admission(self):
        reject_performance_counter_reads(self.data)
        for name in ('mod001','mod002'):
            data=(IMAGE.parent/f'{name}.elf').read_bytes();reject_performance_counter_reads(data)
            _,_,sections=elf_parts(data);section=next(s for s in sections if s[2]&6==6)
            for register in (24,25):
                changed=bytearray(data);struct.pack_into('<I',changed,section[4],0x40020000 | register<<11)
                with self.assertRaises(ValueError):reject_performance_counter_reads(changed)

    def test_frame_clock_input(self):
        self.assertEqual(frame_adaptations(self.data),'0011fa74 0002137a 00000000\n')
        segment=next(s for s in self.segments if s[0]==1 and s[2]<=0x11fa60<0x11fba8<=s[2]+s[4])
        for pc in range(0x11fa60,0x11fba8,4):
            data=bytearray(self.data);data[segment[1]+pc-segment[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):frame_adaptations(data)
        lo,hi=0x11f4c0,0x11f558
        segment=next(s for s in self.segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
        for pc in range(lo,hi,4):
            data=bytearray(self.data);data[segment[1]+pc-segment[2]]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):native_game_sites(data)

    def test_frame_composition(self):
        patches=composition_adaptations(self.data).splitlines()
        self.assertEqual({int(line.split()[0],16) for line in patches},{0x1145a4,0x1145e0,0x1146c0,0x114a24,0x114720,0x114758,0x114a64,0x114a70})
        for lo,hi in ((0x114500,0x114d80),(0x116690,0x1170d0),(0x1178a0,0x117ab0)):
            s=next(s for s in self.segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
            for pc in (lo,(lo+(hi-lo)//2)&~3,hi-4):
                data=bytearray(self.data);data[s[1]+pc-s[2]]^=1
                with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):composition_adaptations(data)


if __name__=='__main__': unittest.main()
