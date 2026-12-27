"""Test 72: CHS actionFlags zero-case constant 0x30fec0 should be 0x310000 (USA), and drop the debug probes."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]

p=root/'chs_src/tests/bozo_field_distance_main.cpp';s=p.read_text(encoding='utf-8')
assert s.count('0x30fec0')==1
s=s.replace('0x30fec0','0x310000')
s=s.replace('std::fprintf(stderr,"ac r4=%x r5=%x r6=%x flags=%x\\n",c->r[4].uw[0],c->r[5].uw[0],c->r[6].uw[0],actionFlags);','')
s=s.replace('std::fprintf(stderr,"anim seed %u\\n",seed);','')
assert 'ac r4=' not in s and 'anim seed' not in s and '0x310000' in s
p.write_text(s,encoding='utf-8');print('chs test fixed')

p=root/'tests/bozo_field_distance_main.cpp';s=p.read_text(encoding='utf-8')
s=s.replace('std::fprintf(stderr,"ac r4=%x r5=%x r6=%x flags=%x\\n",c->r[4].uw[0],c->r[5].uw[0],c->r[6].uw[0],actionFlags);','')
assert 'ac r4=' not in s
p.write_text(s,encoding='utf-8');print('usa test fixed')