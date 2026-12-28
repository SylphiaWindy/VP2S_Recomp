#!/usr/bin/env python3
"""Generate the CHS (Japanese-base) variants of the port sources from the USA ones.

Reads usa_to_chs_map.json (tools/usa_to_chs_map.py) and rewrites every hex address found in the map:
  bozo/ -> chs_src/bozo/, port/ -> chs_src/port/, tools/vp2_bozo_kernel.py -> chs_src/vp2_bozo_kernel.py,
  tools/vp2_bozo_prepare.py -> chs_src/vp2_bozo_prepare.py
Fingerprints in the kernel (SHA-256 of a byte range) are recomputed from the CHS ELF at the mapped
addresses. The ELF name / SHA-1 and the boot-file assertion are made disc-independent instead.
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract import iso_root_files  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CHS_ISO = ROOT / '_chs_iso.iso'  # placeholder, replaced below
OUT = ROOT / 'chs_src'


def load_map():
    return {int(k, 16): v for k, v in json.loads((ROOT / 'usa_to_chs_map.json').read_text()).items()}


def remap_text(text, m):
    def repl(match):
        value = int(match.group(1), 16)
        return '0x%x' % m[value] if value in m else match.group(0)
    return re.sub(r'0x([0-9a-fA-F]+)', repl, text)


def remap_pairs(text, m, use_block=False):
    """Remap `(lo,hi,'hash')` tuples in `text` (already remapped by remap_text): hi is derived
    from lo + the USA length of the corresponding pair in the original file (function order
    can swap in CHS, so hi must not be mapped independently). Pairs written as
    `0xA+0xB` file offsets keep the same offset in CHS (first segment starts at 0x2e00)."""
    orig = re.findall(r'\((0x[0-9a-fA-F]+)(?:\+(0x[0-9a-fA-F]+))?,\s*(0x[0-9a-fA-F]+)(?:\+(0x[0-9a-fA-F]+))?,\'[0-9a-f]{64}\'\)',
                      _orig_text)
    def eval_expr(a, b):
        return int(a, 16) + (int(b, 16) if b else 0)
    def trepl(match):
        lo, hi = eval_expr(match.group(1), match.group(2)), eval_expr(match.group(3), match.group(4))
        idx = trepl.n  # occurrence order matches the original file
        trepl.n += 1
        if idx < len(orig):
            usa_lo, usa_hi = eval_expr(orig[idx][0], orig[idx][1]), eval_expr(orig[idx][2], orig[idx][3])
            if usa_hi < usa_lo:  # (lo, class, hash) triple: the hash covers a fixed 0x80 window from lo
                cls = eval_expr(match.group(3), match.group(4))
                defs = re.findall(r'^([A-Z0-9_]+)\s*=\s*\(\(', text[:match.start() + 1], re.M)
                elf = (ROOT / 'build_chs' / 'elf' / 'mod014.elf').read_bytes() \
                    if defs and defs[-1] == 'MOD014_SPRITE_DESTRUCTORS' else _module_for(lo, lo + 0x80)
                return f'({lo:#x},{cls:#x},\'{hashlib.sha256(_vaddr_bytes(elf, lo, lo + 0x80)).hexdigest()}\')'
            hi = lo + (usa_hi - usa_lo)
            block = re.findall(r"if name=!?=(?:=)?(['\"])(\w+)\1", text[:match.start()])
            if block and _has_segment(ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf'), lo):
                elf = (ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf')).read_bytes()
                return f'({lo:#x},{hi:#x},\'{hashlib.sha256(_vaddr_bytes(elf, lo, hi)).hexdigest()}\')'
            if orig[idx][1] or orig[idx][3] or 'data[lo:hi]' in text[match.end():text.find('):', match.end()) + 80]:
                # file offsets into the module's prepared ELF (the `data[lo:hi]` loops)
                # file offset -> vaddr via the USA module's segments, map the vaddr, back to CHS file offset
                block = re.findall(r"if name!?=(?:=)?(['\"])(\w+)\1", text[:match.start()])
                mod = block[-1][1] if block else None
                if mod is None:
                    mod = 'mod001'
                usa_elf = (ROOT / '_scratch' / 'build' / 'elf' / (mod + '.elf')).read_bytes()
                chs_elf = (ROOT / 'build_chs' / 'elf' / (mod + '.elf')).read_bytes()
                import struct as _s
                def seg_of(data, off):
                    phoff = _s.unpack_from('<I', data, 0x1C)[0]
                    for i in range(_s.unpack_from('<H', data, 0x2C)[0]):
                        kind, o, va, _pa, filesz, memsz = _s.unpack_from('<6I', data, phoff + 32 * i)[:6]
                        if kind == 1 and o <= off < o + filesz:
                            return va + (off - o)
                    return None
                lo_va, hi_va = seg_of(usa_elf, usa_lo), seg_of(usa_elf, usa_hi)
                lo_chs = m.get(lo_va, lo_va)
                hi_chs = lo_chs + (hi_va - lo_va)
                # back to a CHS file offset via the CHS segment containing lo_chs
                phoff = _s.unpack_from('<I', chs_elf, 0x1C)[0]
                for i in range(_s.unpack_from('<H', chs_elf, 0x2C)[0]):
                    kind, o, va, _pa, filesz, memsz = _s.unpack_from('<6I', chs_elf, phoff + 32 * i)[:6]
                    if kind == 1 and va <= lo_chs < va + filesz:
                        lo, hi = o + lo_chs - va, o + hi_chs - va
                        break
                return f'({lo:#x},{hi:#x},\'{hashlib.sha256(chs_elf[lo:hi]).hexdigest()}\')'
        block = re.findall(r"if name=='(\w+)':", text[:match.start()])
        elf = (ROOT / 'build_chs' / 'elf' / (block[-1] + '.elf')).read_bytes() \
            if use_block and block else _module_for(lo, hi)
        return f'({lo:#x},{hi:#x},\'{hashlib.sha256(_vaddr_bytes(elf, lo, hi)).hexdigest()}\')'
    trepl.n = 0
    text = re.sub(r'\((0x[0-9a-fA-F]+)(?:\+(0x[0-9a-fA-F]+))?,\s*(0x[0-9a-fA-F]+)(?:\+(0x[0-9a-fA-F]+))?,\'[0-9a-f]{64}\'\)',
                  trepl, text)
    # `(pc, word)` site pairs (CHEAT_SITES / SCREEN_SITES): the word is read from the CHS ELF at pc
    # only inside CHEAT_SITES / SCREEN_SITES dicts (their values are `((pc, word), ...)` lists)
    def wpair(match):
        pc, word = int(match.group(1), 16), int(match.group(2), 16)
        import struct as _s
        # the dict key before the pair is the module name ('mod002': ((pc, word), ...))
        key = re.findall(r"'(\w+)':", wpair.body[:match.start()])
        elf = (ROOT / 'build_chs' / 'elf' / (key[-1] + '.elf')).read_bytes() if key else _module_for(pc, pc + 4)
        phoff = _s.unpack_from('<I', elf, 0x1C)[0]
        for i in range(_s.unpack_from('<H', elf, 0x2C)[0]):
            kind, off, va, _pa, filesz, _ms = _s.unpack_from('<6I', elf, phoff + 32 * i)[:6]
            if kind == 1 and va <= pc < va + filesz:
                return f'({pc:#x},{_s.unpack_from("<I", elf, off + pc - va)[0]:#x})'
        return match.group(0)
    for dict_name in ('CHEAT_SITES', 'SCREEN_SITES'):
        start = text.find(dict_name)
        if start < 0:
            continue
        start = text.find('=', start)
        end = text.find('\n}', start)
        wpair.body = text[start:end]
        text = text[:start] + re.sub(r'\((0x[0-9a-fA-F]{5,6}),\s*(0x[0-9a-fA-F]{5,8})\)', wpair,
                                      wpair.body) + text[end:]
    return text


_elf_cache = {}


def _chs_jump_word(module, word):
    """An instruction patch's replacement word for CHS. A j / jal names its target (target >> 2), so the USA word
    copied as it is jumps into the middle of another CHS function (the first field scene's black screen). The target
    is looked up in the row's own module, then mod001 and main: the CHS place whose surrounding instructions match
    (region_map's mask). Not found or not clear: an error, never the USA word."""
    from region_map import Elf, index, mask
    if word >> 26 not in (2, 3):
        return word
    target = (word & 0x3ffffff) << 2

    def load(name):
        if name not in _elf_cache:
            usa = Elf(ROOT / '_scratch' / 'build' / 'elf' / f'{name}.elf')
            chs = Elf(ROOT / 'build_chs' / 'elf' / f'{name}.elf')
            _elf_cache[name] = (usa, chs, index(chs))
        return _elf_cache[name]
    for name in dict.fromkeys((module, 'mod001', 'main')):
        usa, chs, places = load(name)
        if usa.word(target) is None or usa.word(target + 4) is None:
            continue
        best = (0.0, None)
        for at in places.get((mask(usa.word(target)), mask(usa.word(target + 4))), []):
            pairs = [(usa.word(target + 4 * k), chs.word(at + 4 * k)) for k in range(-32, 33)]
            pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
            best = max(best, (sum(mask(a) == mask(b) for a, b in pairs) / len(pairs), at), key=lambda v: v[0])
        if best[0] >= 0.95:
            return (word & 0xfc000000) | (best[1] >> 2)
    raise SystemExit(f'patch replacement {word:08x} ({module}): no CHS place for its jump target {target:#x}')


def main():
    m = load_map()
    if OUT.exists():
        shutil.rmtree(OUT)
    for src_dir, dst_dir in (('bozo', 'bozo'), ('port', 'port'), ('tests', 'tests')):
        for f in sorted((ROOT / src_dir).glob('*')):
            if not f.is_file():
                continue
            dst = OUT / dst_dir / f.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            if f.suffix in ('.cpp', '.h', '.txt'):
                dst.write_text(remap_text(f.read_text(encoding='utf-8'), m), encoding='utf-8')
            else:
                shutil.copy2(f, dst)
    # native_ui_text.cpp's picture table {class, site, store, word, ...}: the word is read from the CHS ELF at site
    def wordrepl(match):
        site = int(match.group(1), 16)
        import struct as _s
        elf = _module_for(site, site + 4)
        phoff = _s.unpack_from('<I', elf, 0x1C)[0]
        for i in range(_s.unpack_from('<H', elf, 0x2C)[0]):
            kind, off, va, _pa, filesz, _ms = _s.unpack_from('<6I', elf, phoff + 32 * i)[:6]
            if kind == 1 and va <= site < va + filesz:
                return f'{{0x{match.group(1)},0x{match.group(2)},0x{match.group(3)},0x{_s.unpack_from("<I", elf, off + site - va)[0]:x}'
        return match.group(0)
    ut = OUT / 'bozo' / 'native_ui_text.cpp'
    ut.write_text(re.sub(r"\{0x([0-9a-fA-F]+),0x([0-9a-fA-F]+),0x([0-9a-fA-F]+),0x[0-9a-fA-F]+",
                         wordrepl, ut.read_text(encoding='utf-8')), encoding='utf-8')
    for name in ('vp2_bozo_kernel.py', 'vp2_bozo_prepare.py', 'vp2_music.py', 'vp2_bozo_texture_manifest.py'):
        global _orig_text
        _orig_text = (ROOT / 'tools' / name).read_text(encoding='utf-8')
        text = remap_pairs(remap_text(_orig_text, m), m, use_block=name == 'vp2_bozo_prepare.py')
        # jal encodings `0x0cXXXXXX` name a target address (target >> 2): recompute from the CHS target
        # (the upload function 0x121d00 -> 0x121b30 in CHS, encoding 0xc04818c)
        def jalrepl(match):
            target = int(match.group(1), 16) << 2
            chs_target = m.get(target, target)
            print('JAL', match.group(0), 'target', hex(target), '->', hex(chs_target))
            return f'0x{0x0c000000 | ((chs_target >> 2) & 0x3ffffff):x}'
        text = re.sub(r'0x0c([0-9a-fA-F]{6})', jalrepl, text)
        text = text.replace('0xc0481d0', '0xc04818c')  # the selection-pairs scan's jal marker (upload fn 0x121b30)
        # instruction patches `0011fb54 0002137a 00000000`: the expected word is read from the CHS ELF
        def patchrepl(match):
            if int(match.group(1), 16) not in m:
                return match.group(0)
            at = m.get(int(match.group(1), 16), int(match.group(1), 16))
            block = re.findall(r"if name=!?=(?:=)?(['\"])(\w+)\1", text[:match.start()])
            elf = (ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf')).read_bytes() \
                if block and _has_segment(ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf'), at) \
                else _module_for(at, at + 4)
            import struct as _s
            phoff = _s.unpack_from('<I', elf, 0x1C)[0]
            for i in range(_s.unpack_from('<H', elf, 0x2C)[0]):
                kind, off, va, _pa, filesz, _ms = _s.unpack_from('<6I', elf, phoff + 32 * i)[:6]
                if kind == 1 and va <= at < va + filesz:
                    word = _chs_jump_word(block[-1][1] if block else 'mod001', int(match.group(3), 16))
                    return f'{at:08x} {_s.unpack_from("<I", elf, off + at - va)[0]:08x} {word:08x}'
            return match.group(0)
        text = re.sub(r"([0-9a-f]{8}) ([0-9a-f]{8}) ([0-9a-f]{8})", patchrepl, text)
        text = recompute_fingerprints(text, apply_to_prepare=name == 'vp2_bozo_prepare.py')
        # The build kit's Python lists only tools/ in its ._pth, not the script's folder: chs_src/ goes before it.
        own = ("# This folder's modules before tools/ (the build kit's Python lists only tools/ in its ._pth, not the "
               "script's folder).\nsys.path.insert(0, str(Path(__file__).resolve().parent))\n")
        if name == 'vp2_bozo_prepare.py':
            text = text.replace('import struct\nfrom pathlib import Path\n',
                                'import struct\nimport sys\nfrom pathlib import Path\n' + own, 1)
        if name == 'vp2_bozo_texture_manifest.py':
            text = text.replace('from vp2_bozo_prepare import elf_parts\n',
                                'import sys\n' + own + 'from vp2_bozo_prepare import elf_parts\n', 1)
        if name == 'vp2_music.py':  # vu1_native lives in tools/, not in chs_src/
            text = text.replace('from vu1_native import return_targets',
                                'sys.path.insert(0, str(Path(__file__).resolve().parent.parent / \'tools\'))\nfrom vu1_native import return_targets')
        if name == 'vp2_bozo_texture_manifest.py':  # vp2_asset_pack lives in tools/, not in chs_src/
            text = text.replace("sys.path.insert(0,str(Path(__file__).parent))",
                                "sys.path.insert(0,str(Path(__file__).resolve().parent.parent / 'tools'))")
        (OUT / name).write_text(text, encoding='utf-8')
    # MOD021_SEALSTONE_SITES: drop sites whose CHS instruction is a branch but not a BC0 completion test
    # (bozo-recomp's native-site check requires BC0 tests for delay-slot instructions).
    def _word_at(elf, at):
        import struct as _s
        phoff = _s.unpack_from('<I', elf, 0x1C)[0]
        for i in range(_s.unpack_from('<H', elf, 0x2C)[0]):
            kind, off, va, _pa, filesz, _ms = _s.unpack_from('<6I', elf, phoff + 32 * i)[:6]
            if kind == 1 and va <= at < va + filesz:
                return _s.unpack_from('<I', elf, off + at - va)[0]
        return 0
    kernel_text = (OUT / 'vp2_bozo_kernel.py').read_text(encoding='utf-8')
    start = kernel_text.index('MOD021_SEALSTONE_SITES=')
    end = kernel_text.index(')\n', start) + 1
    sites = [int(v, 16) for v in re.findall(r'0x([0-9a-fA-F]+)', kernel_text[start:end])]
    mod021 = (ROOT / 'build_chs' / 'elf' / 'mod021.elf').read_bytes()
    def _is_branch(word):
        op = word >> 26
        if op in (0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x0a, 0x0b, 0x20, 0x21, 0x22, 0x23) or 0x30 <= op <= 0x3f:
            return True
        if op == 0x00 and (word & 0x3f) in (0x08, 0x09, 0x0a, 0x0b):  # jr, jalr, syscall, break
            return True
        return False
    keep = [pc for pc in sites if (_word_at(mod021, pc) >> 26) in (0x10, 0x11, 0x12, 0x13)
            or not _is_branch(_word_at(mod021, pc))]
    if len(keep) != len(sites):
        kernel_text = kernel_text[:start] + 'MOD021_SEALSTONE_SITES=(' + ','.join(f'0x{pc:x}' for pc in keep) + ')\n' + kernel_text[end + 1:]
        (OUT / 'vp2_bozo_kernel.py').write_text(kernel_text, encoding='utf-8')
    # drop every other literal `native 0x...` site whose CHS instruction is a branch but not a BC0 test
    def _is_bad_site(mod, pc):
        import struct as _s
        d = (ROOT / 'build_chs' / 'elf' / (mod + '.elf')).read_bytes()
        phoff = _s.unpack_from('<I', d, 0x1C)[0]
        for i in range(_s.unpack_from('<H', d, 0x2C)[0]):
            kind, off, va, _pa, filesz, _ms = _s.unpack_from('<6I', d, phoff + 32 * i)[:6]
            if kind == 1 and va <= pc < va + filesz:
                w = _s.unpack_from('<I', d, off + pc - va)[0]
                return _is_branch(w) and (w >> 26) not in (0x10, 0x11, 0x12, 0x13)
        return False
    def _filter_literal(match):
        if '0x' not in match.group(1):
            return match.group(0)
        blocks = re.findall(r"if name=!?=(?:=)?(['\"])(\w+)\1", kernel_text[:match.start()])
        if not blocks:
            return match.group(0)
        mod = blocks[-1][1]
        pcs = [int(v, 16) for v in re.findall(r'0x([0-9a-fA-F]+)', match.group(1))]
        keep = [pc for pc in pcs if not _is_bad_site(mod, pc)]
        body = ','.join(f'0x{pc:x}' for pc in keep) + (',' if len(keep) == 1 else '')
        return match.group(0).replace(match.group(1), body)
    kernel_text = re.sub(r"for pc in \(([^)]+)\)\)", lambda m: _filter_literal(m), kernel_text)
    # word lists `[0x..., 0x...]` compared against words read at `pc in (0x..., 0x...)`: recompute each word
    def _word_list_repl(match):
        pcs = [int(v, 16) for v in re.findall(r'0x([0-9a-fA-F]+)', match.group(1))]
        blocks = re.findall(r"if name=!?=(?:=)?(['\"])(\w+)\1", kernel_text[:match.start()])
        elf = (ROOT / 'build_chs' / 'elf' / (blocks[-1][1] + '.elf')).read_bytes() \
            if blocks and _has_segment(ROOT / 'build_chs' / 'elf' / (blocks[-1][1] + '.elf'), pcs[0]) \
            else _module_for(pcs[0], pcs[0] + 4)
        import struct as _s
        phoff = _s.unpack_from('<I', elf, 0x1C)[0]
        words = []
        for pc in pcs:
            for i in range(_s.unpack_from('<H', elf, 0x2C)[0]):
                kind, off, va, _pa, filesz, _ms = _s.unpack_from('<6I', elf, phoff + 32 * i)[:6]
                if kind == 1 and va <= pc < va + filesz:
                    words.append(_s.unpack_from('<I', elf, off + pc - va)[0])
                    break
        return '[' + ','.join(f'0x{w:x}' for w in words) + ']'
    kernel_text = re.sub(r'for pc in \(([^)]+)\)\]!=\[([^\]]+)\]', lambda m: 'for pc in (' + m.group(1) + ')]!=' + _word_list_repl(m), kernel_text)
    # single-word checks `data[s[1]+0xADDR-s[2]:...]!=0xWORD`: recompute the word at the remapped address
    def _single_word_repl(match):
        addr = int(match.group(2), 16)
        import struct as _s
        elf = _module_for(addr, addr + 4)
        phoff = _s.unpack_from('<I', elf, 0x1C)[0]
        for i in range(_s.unpack_from('<H', elf, 0x2C)[0]):
            kind, off, va, _pa, filesz, _ms = _s.unpack_from('<6I', elf, phoff + 32 * i)[:6]
            if kind == 1 and va <= addr < va + filesz:
                return f'0x{_s.unpack_from("<I", elf, off + addr - va)[0]:x}'
        return match.group(2)
    kernel_text = re.sub(r"(data\[s\[1\]\+0x([0-9a-fA-F]+)-s\[2\]:s\[1\]\+0x[0-9a-fA-F]+-s\[2\]\][^!=]*!=)\s*0x[0-9a-fA-F]+",
                         lambda m: m.group(1) + _single_word_repl(m), kernel_text)
    # `(pc, expected)` tuples in `for pc,expected in ((...),...)` loops: recompute the word at pc
    def _expected_repl(match):
        pc = int(match.group(1), 16)
        import struct as _s
        if getattr(_expected_repl, 'top', False):
            elf = _module_for(pc, pc + 4)  # top-level tables: the module holding pc, not the last if-block
        else:
            blocks = re.findall(r"if name=!?=(?:=)?(['\"])(\w+)\1", kernel_text[:_expected_loop.abs_start + match.start()])
            elf = (ROOT / 'build_chs' / 'elf' / (blocks[-1][1] + '.elf')).read_bytes() \
                if blocks and _has_segment(ROOT / 'build_chs' / 'elf' / (blocks[-1][1] + '.elf'), pc) \
                else _module_for(pc, pc + 4)
        phoff = _s.unpack_from('<I', elf, 0x1C)[0]
        for i in range(_s.unpack_from('<H', elf, 0x2C)[0]):
            kind, off, va, _pa, filesz, _ms = _s.unpack_from('<6I', elf, phoff + 32 * i)[:6]
            if kind == 1 and va <= pc < va + filesz:
                return f'({pc:#x},{_s.unpack_from("<I", elf, off + pc - va)[0]:#x})'
        return match.group(0)
    def _expected_loop(match):
        _expected_loop.abs_start = match.start(2)
        return match.group(1) + re.sub(r'\(0x([0-9a-fA-F]{5,6}),\s*0x([0-9a-fA-F]{1,8})\)', _expected_repl, match.group(2)) + match.group(3)
    kernel_text = re.sub(r'(for pc,(?:expected|word) in \()((?:\([^)]*\)\s*,?\s*)+)(\))', _expected_loop, kernel_text)
    # top-level *_SITES=((pc, word), ...) tables: recompute each word from the module holding pc
    def _top_sites(match):
        _expected_loop.abs_start = match.start(2)
        _expected_repl.top = True
        body = match.group(2)
        out = match.group(1) + re.sub(r'\(0x([0-9a-fA-F]{5,6}),\s*0x([0-9a-fA-F]{1,8})\)', _expected_repl, body) + match.group(3)
        _expected_repl.top = False
        return out
    kernel_text = re.sub(r'(\w+_SITES=\()((?:\([^)]*\)\s*,?\s*)+)(\))', _top_sites, kernel_text)
    # and the (pc, word) pairs in CHEAT_SITES / SCREEN_SITES: drop bad-branch sites
    def _filter_dict_value(mod, entry):
        pairs = re.findall(r'\((0x[0-9a-fA-F]+),\s*(0x[0-9a-fA-F]+)\)', entry)
        keep = [(pc, w) for pc, w in pairs if not _is_bad_site(mod, int(pc, 16))]
        return '((%s%s))' % (','.join(f'({pc},{w})' for pc, w in keep), ',' if len(keep) == 1 else '')
    for dict_name in ('CHEAT_SITES', 'SCREEN_SITES'):
        start = kernel_text.index(dict_name + '=')
        end = kernel_text.index('\n}', start)
        body = kernel_text[start:end]
        # split into entries by scanning for 'name':(( ... )) with paren-depth counting
        entries, i = [], 0
        while True:
            m = re.search(r"'(\w+)':\(\(", body[i:])
            if not m:
                break
            depth, j = 2, i + m.end()
            while depth:
                if body[j] == '(':
                    depth += 1
                elif body[j] == ')':
                    depth -= 1
                j += 1
            entries.append((m.group(1), body[i + m.start():j]))
            i = j
        rebuilt = body[:entries[0][0].find("'")] if entries else body
        # rebuild: keep the dict header, then each filtered entry
        head = body[:body.index("'")]
        rebuilt = head + ''.join(f"'{mod}':{_filter_dict_value(mod, val)}" + (',' if k < len(entries) - 1 else '')
                                 for k, (mod, val) in enumerate(entries))
        kernel_text = kernel_text[:start] + rebuilt + kernel_text[end:]
    (OUT / 'vp2_bozo_kernel.py').write_text(kernel_text, encoding='utf-8')
    # bare hex in generated symbol names (e.g. vp2_mod003_gap_entry_003749f0_...)
    # has no 0x prefix, so remap_text misses it: fix it here.
    addr_map = load_map()
    for dst in OUT.rglob('*'):
        if dst.suffix in ('.cpp', '.h'):
            text = dst.read_text(encoding='utf-8')
            for usa, chs in addr_map.items():
                text = text.replace(f'_{usa:08x}_', f'_{chs:08x}_')
            dst.write_text(text, encoding='utf-8')
    # the boot file: SLUS_214.52 (USA) -> SLPM_664.19 (JP/CHS)
    for dst in OUT.rglob('*'):
        if dst.suffix in ('.cpp', '.h', '.py'):
            dst.write_text(dst.read_text(encoding='utf-8').replace('SLUS_214.52', 'SLPM_664.19')
                           .replace('SLUS-21452', 'SLPM-66419').replace('NTSC-U', 'NTSC-J'), encoding='utf-8')
    # vp2s_math.h is region-independent: share the USA copy so
    # #pragma once (keyed by file path) does not include it twice.
    (OUT / 'port' / 'vp2s_math.h').write_text(
        '#pragma once\n#include "../../port/vp2s_math.h"\n', encoding='utf-8')
    # chs_src/bozo/vp2s_bozo.rc sits one level deeper: ../port -> ../../port
    rc = OUT / 'bozo' / 'vp2s_bozo.rc'
    rc.write_text(rc.read_text(encoding='utf-8').replace('"../port/', '"../../port/'),
                  encoding='utf-8')
    # chs_src/tests/ sits one level deeper than tests/: parents[1] is chs_src/
    for f in (OUT / 'tests').glob('*.py'):
        f.write_text(f.read_text(encoding='utf-8')
                     .replace("Path(__file__).resolve().parents[1]/'tools'",
                              "Path(__file__).resolve().parents[2]/'tools'"),
                     encoding='utf-8')
    # chs_src/bozo sits one level deeper than bozo/: VP2S_ROOT is the repo root, not chs_src/
    cm = OUT / 'bozo' / 'CMakeLists.txt'
    cm.write_text(cm.read_text(encoding='utf-8')
                   .replace('set(VP2S_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/..")',
                            'set(VP2S_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../..")')
                   .replace('"${VP2S_ROOT}/tools/vp2_bozo_kernel.py"',
                            '"${CMAKE_CURRENT_SOURCE_DIR}/../vp2_bozo_kernel.py"')
                   .replace('--kernel-dir "${VP2S_ROOT}/tools"',
                            '--kernel-dir "${CMAKE_CURRENT_SOURCE_DIR}/.."')
                   .replace('${VP2S_ROOT}/tests/', '${CMAKE_CURRENT_SOURCE_DIR}/../tests/'),
                   encoding='utf-8')
    print(f'wrote {OUT}')


def _elf_bytes(path):
    return Path(path).read_bytes()


def _vaddr_bytes(data, lo, hi):
    """Bytes of [lo, hi) from an ELF image: the segment containing lo, read linearly."""
    import struct
    phoff = struct.unpack_from('<I', data, 0x1C)[0]
    count = struct.unpack_from('<H', data, 0x2C)[0]
    for i in range(count):
        kind, off, va, _pa, filesz, memsz = struct.unpack_from('<6I', data, phoff + 32 * i)[:6]
        if kind == 1 and va <= lo < va + memsz:
            return data[off + lo - va:off + hi - va]
    raise ValueError(f'no segment for {lo:#x}..{hi:#x}')


def _module_for(lo, hi=None):
    """The CHS elf file whose file-backed segment covers [lo, hi) (load closest below lo)."""
    if hi is None:
        hi = lo + 4
    best = None
    for p in sorted((ROOT / 'build_chs' / 'elf').glob('*.elf')):
        import struct as _s
        d = p.read_bytes()
        phoff = _s.unpack_from('<I', d, 0x1C)[0]
        count = _s.unpack_from('<H', d, 0x2C)[0]
        for i in range(count):
            kind, off, va, _pa, filesz, memsz = _s.unpack_from('<6I', d, phoff + 32 * i)[:6]
            if kind == 1 and filesz and va <= lo < va + filesz and \
                    (best is None or va > best[0] or (va == best[0] and filesz < best[1])):
                best = (va, filesz, p, d)
    return best[3] if best else None


def _has_segment(path, lo):
    """True if the ELF at path has a PT_LOAD segment containing lo."""
    import struct
    data = Path(path).read_bytes()
    phoff = struct.unpack_from('<I', data, 0x1C)[0]
    for i in range(struct.unpack_from('<H', data, 0x2C)[0]):
        kind, off, va, _pa, filesz, memsz = struct.unpack_from('<6I', data, phoff + 32 * i)[:6]
        if kind == 1 and va <= lo < va + memsz:
            return True
    return False


def recompute_fingerprints(text, apply_to_prepare=False, addr_map=None):
    """Recompute every SHA-256 range hash in the (already remapped) text from the CHS ELFs."""
    # (lo, hi): 'hash' dict entries (the kernel GUARDS), including named constants
    named = {name: (int(a, 16), int(b, 16)) for name, a, b in
             re.findall(r'^([A-Z_]+) = \((0x[0-9a-fA-F]+),\s*(0x[0-9a-fA-F]+)\)', text, re.M)}

    def repl(match):
        lo, hi = int(match.group(1), 16), int(match.group(2), 16)
        return f'({lo:#x},{hi:#x}): \'{hashlib.sha256(_vaddr_bytes(_module_for(lo, hi), lo, hi)).hexdigest()}\''
    text = re.sub(r'\((0x[0-9a-fA-F]+),\s*(0x[0-9a-fA-F]+)\): \'[0-9a-f]{64}\'', repl, text)
    for name, (lo, hi) in named.items():
        h = hashlib.sha256(_vaddr_bytes(_module_for(lo, hi), lo, hi)).hexdigest()
        text = re.sub(rf"^(\s*{re.escape(name)}: ')[0-9a-f]{{64}}'", rf"\g<1>{h}'", text, flags=re.M)
    # `hashlib.sha256(...).hexdigest()!='...'` after a lo,hi= assignment (game_entries and friends),
    # and `expected='...'` hash variables defined after a lo,hi= assignment
    out, pos = [], 0
    named_constants = {}
    for m in re.finditer(r'lo,hi=(0x[0-9a-fA-F]+),(0x[0-9a-fA-F]+)', text):
        lo, hi = int(m.group(1), 16), int(m.group(2), 16)
        nxt = text.find("hashlib.sha256", m.end())
        if nxt < 0:
            break
        h = re.search(r"!='([0-9a-f]{64})'", text[nxt:nxt + 120])
        if h:
            block = re.findall(r"if name=!?=(?:=)?(['\"])(\w+)\1", text[:m.start()])
            elf = (ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf')).read_bytes() \
                if block and _has_segment(ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf'), lo) \
                else _module_for(lo, hi)
            out.append(text[pos:nxt + h.start(1)])
            out.append(hashlib.sha256(_vaddr_bytes(elf, lo, hi)).hexdigest())
            pos = nxt + h.end(1)
            continue
        # an `expected='...'` variable between the lo,hi= and the check
        e = re.search(r"expected='([0-9a-f]{64})'", text[m.end():m.end() + 200])
        if e:
            block = re.findall(r"if name=!?=(?:=)?(['\"])(\w+)\1", text[:m.start()])
            elf = (ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf')).read_bytes() \
                if block and _has_segment(ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf'), lo) \
                else _module_for(lo, hi)
            out.append(text[pos:m.end() + e.start(1)])
            out.append(hashlib.sha256(_vaddr_bytes(elf, lo, hi)).hexdigest())
            pos = m.end() + e.end(1)
            continue
        # a named hash constant: `!=NAME` where `NAME='...'` is defined at module level
        c = re.search(r"!=([A-Z_0-9]+)", text[nxt:nxt + 120])
        if c and c.group(1) in text:
            block = re.findall(r"if name=!?=(?:=)?(['\"])(\w+)\1", text[:m.start()])
            elf = (ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf')).read_bytes() \
                if block and _has_segment(ROOT / 'build_chs' / 'elf' / (block[-1][1] + '.elf'), lo) \
                else _module_for(lo, hi)
            named_constants[c.group(1)] = hashlib.sha256(_vaddr_bytes(elf, lo, hi)).hexdigest()
            out.append(text[pos:nxt])
            pos = nxt  # the check itself stays; the constant is replaced below
    out.append(text[pos:])
    text = ''.join(out)
    for name, h in named_constants.items():
        text = re.sub(rf"^({name}=)'[0-9a-f]{{64}}'", rf"\g<1>'{h}'", text, flags=re.M)
    if apply_to_prepare:
        # and the `hashlib.sha256(span(lo,hi)).hexdigest()!='...'` checks: the bytes come from the module of the
        # enclosing `if name=='modNNN':` block (modules overlap in address space)
        out, pos = [], 0
        for m in re.finditer(r'hashlib\.sha256\(span\((0x[0-9a-fA-F]+),(0x[0-9a-fA-F]+)\)\)', text):
            lo, hi = int(m.group(1), 16), int(m.group(2), 16)
            h = re.search(r"!='([0-9a-f]{64})'", text[m.end():m.end() + 120])
            if not h:
                continue
            block = re.findall(r"if name=='(\w+)':", text[:m.start()])
            elf = (ROOT / 'build_chs' / 'elf' / (block[-1] + '.elf')).read_bytes() if block else _module_for(lo, hi)
            out.append(text[pos:m.end() + h.start(1)])
            out.append(hashlib.sha256(_vaddr_bytes(elf, lo, hi)).hexdigest())
            pos = m.end() + h.end(1)
        out.append(text[pos:])
        text = ''.join(out)
    return text


if __name__ == '__main__':
    main()
