"""Freeze A() calls in fixture scripts into CHS literal addresses.

Reads usa_to_chs_map.json, resolves every A(0x...) call in each
vp2_bozo_*_fixture.py that defines A(), removes the A() definition and
map-loading block, and writes the result to tools/chs/.

Usage: python3 tools/freeze_chs.py
"""
import bisect
import glob
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAP = json.loads((ROOT.parent / 'usa_to_chs_map.json').read_text())
MP = {int(k, 16): v for k, v in MAP.items()}
KEYS = sorted(MP)


def A(usa):
    if usa in MP:
        return MP[usa]
    i = bisect.bisect_right(KEYS, usa) - 1
    return MP[KEYS[i]] + (usa - KEYS[i]) if i >= 0 else usa


def freeze(text):
    # Remove the A() definition block FIRST: the _addr_map assignment
    # (2 lines), _addr_keys, and the def A body (5 lines). Doing this
    # before the A(usa)->usa replacement keeps 'def A(usa):' intact.
    lines = text.splitlines(True)
    keep = []
    i = 0
    while i < len(lines):
        if lines[i].startswith('_addr_map='):
            i += 2  # assignment + continuation line
        elif lines[i].startswith('_addr_keys='):
            i += 1
        elif lines[i].startswith('def A(usa):'):
            i += 6  # def + 5 body lines
        else:
            keep.append(lines[i])
            i += 1
    text = ''.join(keep)
    # Bare US addresses in ('name',0x...,0x...) tuples (timer/timer_record
    # only) must be mapped BEFORE the A(0x...) pass, or math_fixture tuples
    # (already wrapped in A()) get mapped twice.
    text = re.sub(r"\('(\w+)',0x([0-9a-fA-F]+),0x([0-9a-fA-F]+)\)",
                  lambda m: f"('{m.group(1)}',0x{A(int(m.group(2), 16)):x},0x{A(int(m.group(3), 16)):x})",
                  text)
    # Replace every A(0x...) call with the resolved literal.
    text = re.sub(r'A\(0x([0-9a-fA-F]+)\)',
                  lambda m: '0x%x' % A(int(m.group(1), 16)), text)
    # A conditional inside A(): A(0x... if cond else 0x...).
    text = re.sub(r'A\(0x([0-9a-fA-F]+) if (.+?) else 0x([0-9a-fA-F]+)\)',
                  lambda m: f'0x{A(int(m.group(1), 16)):x} if {m.group(2)} else 0x{A(int(m.group(3), 16)):x}',
                  text)
    # J(0x...) calls: resolve the US address; J(usa) itself drops A().
    text = re.sub(r'J\(0x([0-9a-fA-F]+)\)',
                  lambda m: 'J(0x%x)' % A(int(m.group(1), 16)), text)
    text = text.replace('A(usa)', 'usa')
    # timer_record: A(lo)/A(hi) over a list of US addresses.
    text = text.replace('Start=hex(A(lo)),End=hex(A(hi))', 'Start=hex(lo),End=hex(hi)')
    # 'import json' is now unused in the frozen scripts (only used by A()).
    out = []
    for l in text.splitlines(True):
        if l.rstrip() == 'import json':
            continue
        out.append(l.replace('import json,sys', 'import sys'))
    return ''.join(out)


def main():
    out = ROOT / 'chs'
    out.mkdir(exist_ok=True)
    done = 0
    for src in sorted(glob.glob(str(ROOT / 'vp2_bozo_*_fixture.py'))):
        text = Path(src).read_text()
        if 'def A(usa):' not in text:
            continue
        frozen = freeze(text)
        assert 'def A(' not in frozen, src
        assert 'A(0x' not in frozen, src
        (out / Path(src).name).write_text(frozen)
        done += 1
    print(f'froze {done} fixture scripts into {out}')


if __name__ == '__main__':
    main()
