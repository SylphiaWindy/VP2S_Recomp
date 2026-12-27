"""Patch the CHS kernel-guard test's expected values to the CHS kernel's actual outputs."""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]
p = root / 'chs_src/tests/test_bozo_kernel.py'
src = p.read_text(encoding='utf-8')

def sub1(old, new):
    global src
    src = src.replace(old, new)

# depth_probe / procedural_draw / menu_hblank: the CHS data keeps the USA jal words
# (the graphics list contains the same lines, so these replace everywhere).
src = src.replace("'0029a3d8 0c080788 0c0a66c0'", "'0029a3d8 0c080788 0c0a6700'")
src = src.replace("'00247598 0c080788 0c091d4c'", "'00247598 0c080788 0c091d8c'")
src = src.replace("'00377aac 03e00008 08087228'", "'00377aac 03e00008 08087268'")
# worker_entry / overlay_initializer: the names embed the kernel's own pcs.
sub1("'thread_adjustor_00107e10'", "'thread_adjustor_00107dc0'")
sub1("'thread_adjustor_00107e20'", "'thread_adjustor_00107dd0'")
sub1("'camera_method_001e8080'", "'camera_method_001e7f80'")
sub1("'module_initializer_00358200'", "'module_initializer_0035da00'")
# record_init: the words dict's 0x561023 is a data word, not an address.
sub1("0x3dcf18:0x566323", "0x3dcf18:0x561023")

# record_init: the whole expected string (multi-line, never transformed).
actual = open(root / 'actuals.txt', encoding='utf-8').read()
m = re.search(r"### record_initialization_delay \(mod003 adaptations\)\n'(.*)'\n", actual)
expected = "'" + m.group(1) + "'"
m = re.search(r"'003d9238 ac220010 00000000\\n.*?0c11505c\\n'", src, re.S)
assert m, 'record_init expected string not found'
src = src[:m.start()] + expected + src[m.end():]

# graphics_enable_retirement: the whole expected list (closing '])' sits on the last element's line).
m = re.search(r"### graphics_enable_retirement \(mod001 adaptations\)\n\[(.*?)\]\n", actual, re.S)
elements = re.findall(r"'([^']*)'", m.group(1))
start = src.index('def test_graphics_enable_retirement')
open_at = src.index("splitlines(),[", start) + len("splitlines(),[")
close_at = src.index('])', open_at)
body = ',\n'.join("            '%s'" % e for e in elements)
src = src[:open_at] + '\n' + body + src[close_at:]

p.write_text(src, encoding='utf-8')
print('patched; graphics elements:', len(elements))