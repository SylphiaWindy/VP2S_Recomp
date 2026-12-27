"""Claim probe v2: instrument the CLAIM macro itself. Usage: script <pc> [chs|usa]."""
import re
import sys
from pathlib import Path
pc=int(sys.argv[1],16); which=sys.argv[2] if len(sys.argv)>2 else 'chs'
p=(Path(__file__).resolve().parents[2]/'chs_src/bozo/native_math.cpp') if which=='chs' else (Path(__file__).resolve().parents[2]/'bozo/native_math.cpp')
s=p.read_text(encoding='utf-8')
new=f'#define CLAIM(f) (!skipClaims && (f)(c,rt,pc) && ((pc==0x{pc:x}&&std::fprintf(stderr,"claim %s\\n",#f)),mathClaimer=&f,true))'
m=re.search(r'#define CLAIM\(f\) \(!skipClaims && \(f\)\(c,rt,pc\) && \(\(pc==0x[0-9a-f]+&&std::fprintf\(stderr,"claim %s\\n",#f\)\),mathClaimer=&f,true\)\)',s)
if m:
    s=s[:m.start()]+new+s[m.end():]
else:
    old='#define CLAIM(f) (!skipClaims && f(c,rt,pc) && (mathClaimer=&f,true))'
    assert s.count(old)==1
    s=s.replace(old,new)
p.write_text(s,encoding='utf-8')
print(f'{which}: probing {pc:x}')