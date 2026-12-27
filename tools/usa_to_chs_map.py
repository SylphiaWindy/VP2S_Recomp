#!/usr/bin/env python3
"""Map every game address in the port from the USA build (build_usa) to the CHS build (build_chs).

Code addresses: the masked instruction window from the address on (region_map's mask, immediates and
jump targets dropped), longest window that matches once. Data addresses: the lui/addiu pair that builds
them (region_map's map_data). Prints a JSON mapping and a miss report.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from region_map import Elf, index, mask, map_data  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def map_code(eu, us, address, idx, lengths=(6, 10, 16, 24, 40, 64, 96)):
    for length in lengths:
        pattern = []
        for k in range(length):
            w = eu.word(address + 4 * k)
            if w is None:
                break
            pattern.append(mask(w))
        if len(pattern) < 4:
            return None
        hits = [a for a in idx.get(tuple(pattern[:2]), []) if all(
            (w := us.word(a + 4 * k)) is not None and mask(w) == pattern[k] for k in range(len(pattern)))]
        if len(hits) == 1:
            return hits[0]
        if not hits:
            return None
        if length == lengths[-1]:
            return min(hits, key=lambda a: abs(a - address))
    return None


def function_map(eu, us, funcs_eu, funcs_us):
    """Map each USA function start to the CHS function with the same masked instruction sequence."""
    import csv
    out = {}
    used = set()
    for s, e in funcs_eu:
        best = None
        for cs, ce in funcs_us:
            if cs in used or ce - cs != e - s:
                continue
            ok = True
            for k in range(0, e - s, 4):
                if mask(eu.word(s + k)) != mask(us.word(cs + k)):
                    ok = False
                    break
            if ok:
                best = cs
                used.add(cs)
                break
        if best is not None:
            out[s] = best
    return out


def main():
    usa = {p.stem: Elf(p) for p in sorted((ROOT / '_scratch' / 'build' / 'elf').glob('*.elf'))}
    chs = {p.stem: Elf(p) for p in sorted((ROOT / 'build_chs' / 'elf').glob('*.elf'))}
    idxs = {n: index(e) for n, e in chs.items()}

    def load_funcs(rel, name):
        import csv
        with open(ROOT / rel / 'ghidra' / 'export' / f'{name}_functions.csv') as f:
            return sorted((int(r['Start'], 16), int(r['End'], 16)) for r in csv.DictReader(f))
    func_lists = {name: load_funcs('_scratch/build', name) for name in usa
                  if (ROOT / '_scratch' / 'build' / 'ghidra' / 'export' / f'{name}_functions.csv').is_file()}
    func_maps = {}
    for name in func_lists:
        if name in chs and (ROOT / 'build_chs' / 'ghidra' / 'export' / f'{name}_functions.csv').is_file():
            func_maps[name] = function_map(usa[name], chs[name], func_lists[name], load_funcs('build_chs', name))

    def map_one(name, addr):
        from region_map import looks_like_code
        if looks_like_code(usa[name], addr):
            m = map_code(usa[name], chs[name], addr, idxs[name])
        else:
            m = map_data(usa[name], chs[name], addr, idxs[name])
            if m is None:
                m = map_code(usa[name], chs[name], addr, idxs[name])
        if m is None and name in func_maps:  # inside a function: map by function start + offset
            for s, e in func_lists[name]:
                if s <= addr < e and s in func_maps[name]:
                    return func_maps[name][s] + (addr - s)
            # between functions: the nearest mapped function start below, plus the offset
            below = [s for s in func_maps[name] if s <= addr]
            if below:
                s = max(below)
                return func_maps[name][s] + (addr - s)
        return m

    import re
    files = [ROOT / 'tools' / n for n in ('vp2_bozo_kernel.py', 'vp2_bozo_prepare.py', 'vp2_bozo.py', 'vp2_music.py')]
    files += sorted((ROOT / 'bozo').glob('*.cpp')) + sorted((ROOT / 'bozo').glob('*.h'))
    files += sorted((ROOT / 'port').glob('*.cpp')) + sorted((ROOT / 'port').glob('*.h'))
    wanted = sorted({int(m, 16) for f in files for m in re.findall(r'0x([0-9a-fA-F]{5,8})', f.read_text(errors='replace'))
                     if 0x100000 <= int(m, 16) <= 0x560000})
    # instruction patch addresses are written without the 0x prefix ('001f048c ...')
    wanted = sorted(set(wanted) | {int(m, 16) for f in files for m in re.findall(r"([0-9a-f]{8}) [0-9a-f]{8} [0-9a-f]{8}", f.read_text(errors='replace'))
                                  if 0x100000 <= int(m, 16) <= 0x560000})
    # jal targets appear only encoded in instruction words (0x0c0481d0 -> 0x121d00)
    wanted = sorted(set(wanted) | {0x121d00})
    print(f'{len(wanted)} distinct game addresses in the port files')
    # module ranges: an address belongs to the module whose load range contains it (smallest such range)
    ranges = [(va, va + size, name) for name, e in usa.items() for va, size in e.ranges]
    result, misses = {}, []
    for addr in wanted:
        cands = [(lo, hi, name) for lo, hi, name in ranges if lo <= addr < hi]
        if not cands:
            misses.append((addr, 'no module range')); continue
        # main's BSS segment covers every overlay: try the modules first, main last
        cands.sort(key=lambda c: (c[2] == 'main', c[1] - c[0]))
        mapped = None
        for lo, hi, name in cands:
            mapped = map_one(name, addr)
            if addr == 0x306754:
                print(f'DEBUG 0x306754 via {name}: {mapped and hex(mapped)}')
            if mapped is not None:
                break
        if mapped is not None:
            result[f'{addr:x}'] = mapped
        else:
            misses.append((addr, cands[0][2]))
    Path(ROOT / 'usa_to_chs_map.json').write_text(json.dumps(result, indent=0))
    print(f'mapped {len(result)}, missed {len(misses)}')
    for a, n in misses:
        print(f'  MISS {a:#x} ({n})')
    return result


if __name__ == '__main__':
    main()
