#!/usr/bin/env python3
"""Item names for the F2 cheats' item search, from your own disc's assets (game data: build tree only).

The battle and town message files (mcps) hold every item name, in item-id order (id 0 "Long Sword" .. 750),
NUL-separated, in the game's text encoding: byte + 0x1f for letters and digits, with 0x0b '-', 0x0e ' ',
0x0f and 0x14 an apostrophe, 0x10 '"'. Ids are the inventory's (the u32 slots at [0x35ec18]) and the item table's
([0x35ec08], 0x38 bytes per item); checked against the Lost Forest's Union Plume (id 0xe7).

The two Chinese discs hold the same list (ids 0..749, then an empty name) in the message files' other text encoding: a code
is the number of a picture in the file's own font (code - 101; codes 1..10 are the digits), which differs from file to
file. tools/vp2_item_glyphs.txt names the pictures the item names use.

  tools/vp2_item_names.py --assets build_usa/extract/assets --out build_usa/bozo/item_names.txt
"""
import argparse
import hashlib
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vp2_asset_store  # noqa: E402

SPECIAL = {0x0b: '-', 0x0e: ' ', 0x0f: "'", 0x10: '"', 0x14: "'"}
ITEMS = 0x2ef   # the item table's ids (mod003 bounds every item id below this)


def encode(text):
    return bytes(0x0e if c == ' ' else ord(c) - 0x1f for c in text)


def decode(raw):
    return ''.join(SPECIAL.get(b, chr(b + 0x1f) if 0x11 <= b < 0x60 else '?') for b in raw)


def names_in(data):
    """The item names of one message file, or None: the list that starts with "Long Sword\\0Rapier"."""
    at = data.find(b'\0' + encode('Long Sword') + b'\0' + encode('Rapier') + b'\0')
    if at < 0:
        return None
    parts = data[at + 1:].split(b'\0')[:ITEMS]
    if len(parts) < ITEMS or not all(len(p) <= 48 for p in parts):
        return None
    names = [decode(p) for p in parts]
    return names if names[0xe7] == 'Union Plume' else None


GLYPHS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vp2_item_glyphs.txt')
FIRST_GLYPH = 101   # the code of the file's first picture


def load_glyphs(path=GLYPHS):
    """{picture's hash: character} of tools/vp2_item_glyphs.txt."""
    with open(path, encoding='utf-8') as f:
        words = [w for line in f if not line.startswith('#') for w in line.split()]
    return {h: ' ' if c == '_' else c for h, c in zip(words[::2], words[1::2])}


def chinese_names_in(data, glyphs):
    """The item names of one Chinese message file, or None: the list that starts with 长剑, 细身剑."""
    if len(data) < 0x80 or data[:8] != b'mcps2lib':
        return None
    base, = struct.unpack_from('<I', data, 0x28)
    offset, count, _, stride = struct.unpack_from('<4I', data, 0x30)
    if not count or not 0x80 <= base < offset or offset + count * stride > len(data):
        return None
    font = [glyphs.get(hashlib.sha1(data[at:at + stride]).hexdigest()[:12])
            for at in range(offset, offset + count * stride, stride)]
    names, name, at = [], '', base     # a name with a picture the table lacks: None
    while at < offset:
        code = data[at]
        at += 1
        if code == 0:
            names.append(name)
            name = ''
            continue
        if code & 0x80 and at < offset:
            code = (code & 0x7f) | data[at] << 7
            at += 1
        c = str(code - 1) if 1 <= code <= 10 else font[code - FIRST_GLYPH] if 0 <= code - FIRST_GLYPH < count else None
        name = None if name is None or c is None else name + c
    for first in range(len(names) - ITEMS + 1):
        if names[first:first + 2] == ['长剑', '细身剑']:
            found = names[first:first + ITEMS]
            if None in found or found[-1] or '' in found[:-1] or found[0xe7] != '重生之羽':
                return None
            return [n.strip() for n in found]
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--assets', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    store = vp2_asset_store.Assets(a.assets)
    glyphs = load_glyphs()
    for asset in store.names():
        if not asset.endswith('.mcps'):
            continue
        path = store.display(asset)
        if store.size(asset) > 1 << 20:
            continue
        data = store.read(asset)
        names = names_in(data) or chinese_names_in(data, glyphs)
        if names:
            os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
            with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
                f.write('\n'.join(names) + '\n')
            print(f'{len(names)} item names from {path}')
            return 0
    print('no item name list found in the assets')
    return 1


if __name__ == '__main__':
    sys.exit(main())
