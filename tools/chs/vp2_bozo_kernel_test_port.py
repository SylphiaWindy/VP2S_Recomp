"""Map the USA kernel-guard test's addresses onto the CHS game.

0x tokens in [0x100000, 0x2000000): exact map hit wins; otherwise the map's
interpolation (nearest mapped address below, offset by the distance) as in the
merged fixtures. Quoted eight-digit words: jal/j targets are decoded, mapped
and re-encoded; other words are game data and stay.
"""
import bisect, json, re
from pathlib import Path

root = Path(__file__).resolve().parents[2]
m = {int(k, 16): v for k, v in json.load(open(root / 'usa_to_chs_map.json')).items()}
keys = sorted(m)

def A(usa):
    if usa in m:
        return m[usa], True
    i = bisect.bisect_right(keys, usa) - 1
    return (m[keys[i]] + (usa - keys[i]), False) if i >= 0 else (usa, False)

src = (root / 'chs_src/tests/test_bozo_kernel.py').read_text(encoding='utf-8')
unmapped = []
rewritten = []

def token(mm):
    usa = int(mm.group(1), 16)
    if not 0x100000 <= usa < 0x2000000:
        return mm.group(0)
    chs, exact = A(usa)
    if not exact:
        unmapped.append((usa, chs))
    return '0x%x' % chs

src = re.sub(r'0x([0-9a-fA-F]{4,8})\b', token, src)

def word(mm):
    body, nl = mm.group(1), mm.group(2) or ''
    toks = body.split(' ')
    out = []
    for i, t in enumerate(toks):
        w = int(t, 16)
        if i == 0:
            chs, exact = A(w) if 0x100000 <= w < 0x2000000 else (w, True)
            if not exact:
                unmapped.append((w, chs))
            out.append('%08x' % chs)
        else:
            op = w >> 26
            if op in (0b000011, 0b000010):
                target = (w & 0x3ffffff) << 2
                chs, exact = A(target)
                if not exact:
                    unmapped.append((target, chs))
                out.append('%08x' % ((op << 26) | ((chs >> 2) & 0x3ffffff)))
                rewritten.append((t, out[-1]))
            else:
                out.append(t)
    return "'" + ' '.join(out) + nl + "'"

src = re.sub(r"'([0-9a-f]{8}(?: [0-9a-f]{8})+)(\\n)?'", word, src)

(root / 'chs_src/tests/test_bozo_kernel.py').write_text(src, encoding='utf-8')
print('unmapped (interpolated):')
for usa, chs in sorted(set(unmapped)):
    print('  %x -> %x' % (usa, chs))
print('jal words rewritten:', len(rewritten))
for a, b in rewritten:
    print('  %s -> %s' % (a, b))