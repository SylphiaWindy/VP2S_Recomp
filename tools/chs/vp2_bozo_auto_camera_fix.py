"""Fix test 72 automatic camera: the CHS function is USA 0x377d20+0x57d0=0x37d4f0..0x37d5f0,
not 0x37d620..0x37d720 (a wrong 0x5900 shift). The fixture/handler/test all used the wrong range."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]

p=root/'chs_src/bozo/native_math.cpp';s=p.read_text(encoding='utf-8')
n=s.count('0x37d68c')+s.count('0x37d6ac')+s.count('0x37d620')
s=s.replace('0x37d68c','0x37d55c').replace('0x37d6ac','0x37d57c').replace('0x37d620','0x37d4f0')
p.write_text(s,encoding='utf-8');print('native_math replaced',n)

p=root/'tools/chs/vp2_bozo_field_distance_fixture.py';s=p.read_text(encoding='utf-8')
old="""dict(Name='automatic_camera_distance',Start=hex(0x37d620),End=hex(0x37d720)),
                       dict(Name='auto_camera_helper',Start=hex(0x37e610),End=hex(0x37e79c)),"""
new="dict(Name='automatic_camera_distance',Start=hex(0x37d4f0),End=hex(0x37d5f0)),"
assert s.count(old)==1
s=s.replace(old,new)
p.write_text(s,encoding='utf-8');print('fixture done')

p=root/'chs_src/tests/bozo_field_distance_main.cpp';s=p.read_text(encoding='utf-8')
n=s.count('0x37d620')
s=s.replace('0x37d620','0x37d4f0')
p.write_text(s,encoding='utf-8');print('test replaced',n)