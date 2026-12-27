"""Round-2 region fixes: kernel duplicate entries, prepare's topology pair, the swapped graphics pair."""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]

# Kernel: the port duplicated the first entry of each pair (indent between them).
p = root / 'chs_src/vp2_bozo_kernel.py'
src = p.read_text(encoding='utf-8')
a = "(0x418340,0x4183f4,'15240ff428762b387a09d4b945e3bc96ec415084531d4c91eef4dd9ac41d1821')"
b = "(0x436430,0x4364e4,'1039333984d22ad7f163681f8eda47dc6c94f125c9c2f225cd9bd68c8152ff33')"
a2 = "(0x418550,0x418604,'e98bf86914aa7764a71de357f4b559e9c24bf9a5a124b76fbd1ea89cd50c0652')"
b2 = "(0x436678,0x43672c,'1bc8cab2b0262879ce651f9fdabcb4f84e1c9cdfa3c3bafbb31ea7243ce9334d')"
assert src.count(a) == 2 and src.count(b) == 2
src = re.sub(re.escape(a) + r',(\n\s*)' + re.escape(a), lambda m: a + ',' + m.group(1) + a2, src, count=1)
src = re.sub(re.escape(b) + r',(\n\s*)' + re.escape(b), lambda m: b + ',' + m.group(1) + b2, src, count=1)
assert '418550' in src and '436678' in src
p.write_text(src, encoding='utf-8')
print('kernel fixed')

# prepare: the topology pair after the window strips; the port shifted it -0x140
# but the CHS topology source lives at 0x35d100.
p = root / 'chs_src/vp2_bozo_prepare.py'
src = p.read_text(encoding='utf-8')
old = "(0x357820,0x357844,'2818d7cc9896cf3a9bbf4264b0aef3292989ba4b0f556aa6f28f533d1d47fb6f')"
new = "(0x35d160,0x35d184,'8212511960c6bcb9be11008e67446bae16e5fbf0f37a42af6b49ddcf9f329551')"
assert src.count(old) == 1
p.write_text(src.replace(old, new), encoding='utf-8')
print('prepare fixed')

# test: the map collided here; the CHS kernel's region 750 gives the true bounds.
p = root / 'chs_src/tests/test_bozo_kernel.py'
src = p.read_text(encoding='utf-8')
assert src.count('(0x2ee4e0,0x2be800)') == 1
p.write_text(src.replace('(0x2ee4e0,0x2be800)', '(0x2ee4e0,0x2ee820)'), encoding='utf-8')
print('test fixed')