#!/usr/bin/env python3
"""Compares src/zh.h with the texts of L(en, fr) in src/main.cpp: the missing and the unused translations, and the ones
whose %-formats or "##" id differ. Run after changing a text: python launcher/check_zh.py (exit 1 when one is wrong)."""
import os
import re
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
LITERAL = r'((?:"(?:[^"\\]|\\.)*"\s*)+)'
# Texts that reach L() through a variable (language names, the Languages tab's first pill).
INDIRECT = {'French', 'German', 'Italian', 'Spanish', 'Japanese', 'Simplified Chinese'}


def value(literal):
    text = ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', literal))
    text = re.sub(r'(?:\\x[0-9A-Fa-f]{2})+', lambda m: bytes.fromhex(m[0].replace('\\x', '')).decode('utf-8'), text)
    return text.replace('\\"', '"').replace('\\n', '\n')


def read(name):
    with open(os.path.join(SRC, name), encoding='utf-8') as f:
        return f.read()


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    used = {value(m[1]) for m in re.finditer(r'\bL\(\s*' + LITERAL + ',', read('main.cpp'))} | INDIRECT
    pairs = [(value(m[1]), value(m[2])) for m in re.finditer(r'\{\s*' + LITERAL + r',\s*' + LITERAL + r'\}', read('zh.h'))]
    zh = dict(pairs)
    problems = ['twice: %s' % en for en in zh if sum(e == en for e, _z in pairs) > 1]
    problems += ['missing: %s' % en for en in sorted(used - set(zh))] + ['unused: %s' % en for en in sorted(set(zh) - used)]
    fmt = lambda s: re.findall(r'%(?:%|[-+0-9.]*[a-z])', s)  # noqa: E731
    problems += ['format or id: %s' % en for en, z in zh.items()
                 if fmt(en) != fmt(z) or en.partition('##')[2] != z.partition('##')[2]]
    print('\n'.join(problems + ['%d texts, %d translated, %d problems' % (len(used), len(zh), len(problems))]))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
