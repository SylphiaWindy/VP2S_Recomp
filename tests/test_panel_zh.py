#!/usr/bin/env python3
"""The settings window's Chinese texts (chs_src/bozo/native_panel_zh_texts.h) against the sources that draw the English
ones: a text no source has any more, one listed twice, a pattern whose holes differ, are reported (exit 1)."""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LITERAL = r'"((?:[^"\\\n]|\\.)*)"'
JOINED = r'((?:"(?:[^"\\\n]|\\.)*"\s*)+)'


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def menu_code():
    """The functions of the camp menu's cheats list that answer a row's label or help line."""
    code = read(os.path.join(ROOT, 'chs_src/bozo/native_camp_cheats.cpp'))
    return code[code.index('std::string rowLabel('):code.index('void confirmRow(')]


def menu_words():
    """The Settings page's words, the switches' short names and help lines, the einherjar."""
    for w in re.findall(r'tr\(' + LITERAL + r'\)', read(os.path.join(ROOT, 'chs_src/bozo/native_settings_tabs.cpp'))):
        yield w
    code = read(os.path.join(ROOT, 'chs_src/bozo/native_cheats.cpp'))
    for m in re.finditer(r'\{' + LITERAL + r',&C::\w+,' + LITERAL + ',' + LITERAL + ',' + LITERAL + r'\}', code):
        yield m[3]
        yield m[4]
    code = read(os.path.join(ROOT, 'chs_src/bozo/native_camp_cheats.cpp'))
    yield from re.findall(LITERAL, code[code.index('names={'):code.index('};', code.index('names={'))])


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    table = read(os.path.join(ROOT, 'chs_src/bozo/native_panel_zh_texts.h'))
    engine = os.path.join(ROOT, 'external/BozoEngine/runtime')
    files = (glob.glob(engine + '/app/*.cpp') + glob.glob(engine + '/net/*.cpp') + glob.glob(engine + '/host/*.cpp') +
             glob.glob(os.path.join(ROOT, 'chs_src/bozo/*.cpp')))
    texts = set()
    for path in files:
        code = re.sub(r'(?m)//.*$', '', read(path)) if 'https' not in path else read(path)
        for m in re.finditer(JOINED, code):
            texts.add(''.join(re.findall(LITERAL, m[1])).split('##')[0])
    everything = '\n'.join(texts)
    plain, _, patterns = table.partition('kPanelZhPatterns[]')
    problems, count = [], 0
    for part, is_pattern in ((plain, False), (patterns, True)):
        seen = set()
        for m in re.finditer(r'\{' + JOINED + r',\s*' + JOINED + r'\}', part):
            en, zh = (''.join(re.findall(LITERAL, g)) for g in m.groups())
            count += 1
            if en in seen:
                problems.append('twice: ' + en)
            seen.add(en)
            # (a size is written by the window from its numbers: kPanelZhSizes)
            if not is_pattern and en not in texts and not re.fullmatch(r'\d+ x \d+', en):
                problems.append('in no source: ' + en)
            if is_pattern:
                if len(re.findall(r'\{\d?\}', zh)) != en.count('{}'):
                    problems.append('holes: ' + en)
                for piece in en.split('{}'):   # what stands between the holes is somewhere in the sources
                    if len(piece.strip()) > 3 and piece.strip(' .:();') not in everything:
                        problems.append('in no source: %r of %s' % (piece, en))
    # The port's entries in the game's menus: every text of the cheats list and the Settings page has its Chinese.
    words = dict(re.findall(r'\{' + LITERAL + r',' + LITERAL + r'\}', read(os.path.join(ROOT, 'chs_src/bozo/native_port_text_zh.h'))))
    shown = {w if w in words else re.sub(r' (On|Off)$', '', w) for w in re.findall(r'(?:return |[?:])' + LITERAL, menu_code())} | set(menu_words())
    known = set(words) | set(m[0] for m in re.findall(r'\{' + LITERAL + r',\s*' + LITERAL + r'\}', table))
    count += len(words)
    problems += ['no Chinese: ' + w for w in sorted(shown) if re.search('[A-Za-z]', w) and '{}' not in w and w not in known]
    print('\n'.join(problems + ['%d texts, %d problems' % (count, len(problems))]))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
