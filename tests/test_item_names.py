"""tools/vp2_item_names.py: the item list of a Chinese message file, read through its own font (made-up files)."""
import hashlib
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import vp2_item_names as names  # noqa: E402

STRIDE = 8


def message_file(strings, unknown=''):
    """A message file with these strings, and the glyph table of its font (but for the unknown characters)."""
    chars = sorted(set(''.join(strings)) - set('0123456789'))
    text = b''
    for s in strings:
        for c in s:
            code = int(c) + 1 if c.isdigit() else names.FIRST_GLYPH + chars.index(c)
            text += bytes([code]) if code < 0x80 else bytes([code & 0x7f | 0x80, code >> 7])
        text += b'\0'
    font = [struct.pack('<Q', k + 1) for k in range(len(chars))]
    head = bytearray(0x80)
    head[:8] = b'mcps2lib'
    struct.pack_into('<I', head, 0x28, 0x80)
    struct.pack_into('<4I', head, 0x30, 0x80 + len(text), len(font), 0, STRIDE)
    table = {hashlib.sha1(g).hexdigest()[:12]: c for g, c in zip(font, chars) if c not in unknown}
    return bytes(head) + text + b''.join(font), table


def item_list():
    out = ['长剑', '细身剑'] + ['道具%d' % k for k in range(2, names.ITEMS - 1)] + ['']
    out[0xe7] = '重生之羽'
    return out


class ItemNames(unittest.TestCase):
    def test_list_after_other_strings(self):
        data, table = message_file(['菜单', '', '无'] + item_list() + ['说明'])
        self.assertEqual(names.chinese_names_in(data, table), item_list())

    def test_unknown_picture_elsewhere(self):
        data, table = message_file(['怪'] + item_list(), unknown='怪')
        self.assertEqual(names.chinese_names_in(data, table), item_list())

    def test_unknown_picture_in_a_name(self):
        items = item_list()
        items[5] = '怪'
        self.assertIsNone(names.chinese_names_in(*message_file(items, unknown='怪')))

    def test_other_list(self):
        items = item_list()
        items[0xe7], items[0xe8] = items[0xe8], items[0xe7]
        self.assertIsNone(names.chinese_names_in(*message_file(items)))
        self.assertIsNone(names.chinese_names_in(*message_file(item_list()[:-3])))

    def test_table(self):
        table = names.load_glyphs()
        self.assertGreater(len(table), 1400)
        self.assertTrue(all(len(h) == 12 and len(c) == 1 for h, c in table.items()))


if __name__ == '__main__':
    unittest.main()
