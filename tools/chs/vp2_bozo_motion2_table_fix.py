"""Fix nativeParticleMotion2: revert the USA CLAIM probe, then shift the CHS table
from USA-0x100 (0x277210..) to USA+0x57d0 (0x27cae0..) and the shift 0x191290->0x191390."""
import re
from pathlib import Path
root=Path(__file__).resolve().parents[2]

# Revert the USA probe.
p=root/'bozo/native_math.cpp'
s=p.read_text(encoding='utf-8')
m=re.search(r'#define CLAIM\(f\) \(!skipClaims && \(f\)\(c,rt,pc\) && \(\(pc==0x[0-9a-f]+&&std::fprintf\(stderr,"claim %s\\n",#f\)\),mathClaimer=&f,true\)\)',s)
if m:
    s=s[:m.start()]+'#define CLAIM(f) (!skipClaims && f(c,rt,pc) && (mathClaimer=&f,true))'+s[m.end():]
    p.write_text(s,encoding='utf-8')
    print('USA probe reverted')

# CHS: shift the motion2 table and the copy range by +0x58d0, fix the shift.
p=root/'chs_src/bozo/native_math.cpp'
s=p.read_text(encoding='utf-8')
lo,hi=s.index('bool nativeParticleMotion2'),s.index('if(CLAIM(nativeParticleMotion2))')
body=s[lo:hi]
body2=re.sub(r'0x(277[0-9a-f]{3})',lambda m:f'0x{int(m.group(1),16)+0x58d0:x}',body)
body2=body2.replace('shift=0x191290','shift=0x191390')
assert body2.count('0x27cae0')==3 and body2.count('0x27d154')==3, (body2.count('0x27cae0'),body2.count('0x27d154'))
assert 'shift=0x191390' in body2
s=s[:lo]+body2+s[hi:]
p.write_text(s,encoding='utf-8')
print('motion2 table fixed')