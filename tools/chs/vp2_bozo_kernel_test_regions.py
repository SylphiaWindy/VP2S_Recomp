"""Fix the CHS kernel's duplicated region entries and the test's interpolated pairs."""
from pathlib import Path

root = Path(__file__).resolve().parents[2]

# Kernel: the port duplicated the first entry of each pair; the second is the
# region 0x5200/0x57d0 further on (verified 43/45 words against the USA one).
p = root / 'chs_src/vp2_bozo_kernel.py'
src = p.read_text(encoding='utf-8')
a = "(0x418340,0x4183f4,'15240ff428762b387a09d4b945e3bc96ec415084531d4c91eef4dd9ac41d1821')"
b = "(0x436430,0x4364e4,'1039333984d22ad7f163681f8eda47dc6c94f125c9c2f225cd9bd68c8152ff33')"
assert src.count(a) == 2 and src.count(b) == 2
a2 = "(0x418550,0x418604,'e98bf86914aa7764a71de357f4b559e9c24bf9a5a124b76fbd1ea89cd50c0652')"
b2 = "(0x436678,0x43672c,'1bc8cab2b0262879ce651f9fdabcb4f84e1c9cdfa3c3bafbb31ea7243ce9334d')"
src = src.replace(a + ',\n' + a, a + ',\n' + a2, 1)
src = src.replace(b + ',\n' + b, b + ',\n' + b2, 1)
p.write_text(src, encoding='utf-8')
print('kernel fixed')

# Test: the map's interpolation broke across gaps and a colliding entry.
p = root / 'chs_src/tests/test_bozo_kernel.py'
src = p.read_text(encoding='utf-8')
for old, new in (
        ('(0x418340,0x418604)', '(0x418550,0x418604)'),
        ('(0x436430,0x43672c)', '(0x436678,0x43672c)'),
        ('(0x333500,0x338e50),(0x338e50,0x333c20)', '(0x333500,0x333510),(0x338e50,0x339560)'),
        ('(0x357820,0x35d184)', '(0x35d160,0x35d184)')):
    assert src.count(old) >= 1, old
    src = src.replace(old, new)
p.write_text(src, encoding='utf-8')
print('test fixed')