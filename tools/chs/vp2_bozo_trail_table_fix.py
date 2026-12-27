"""Fix the CHS particle-trail copy table: it was ported 0x100 low instead of +0x58d0.

USA nativeParticleTrailInstruction sites live at 0x291e90..0x29201c (the mod001 copy of
the trail code, kPhysicsCopyShift 0x178fa0). CHS's kPhysicsCopyShift is 0x178ea0, so the
CHS copy sits 0x58d0 above the USA one; the port instead wrote the table 0x100 below the
USA one (0x291d90..). Shift every table pc and the copy-check bounds by +0x59d0.
"""
import re
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'chs_src/bozo/native_math.cpp'
s=p.read_text(encoding='utf-8')

# Revert the CLAIM probe if still present.
s=re.sub(r'#define CLAIMDbg\(f\)[^\n]*\n','',s)
s=re.sub(r'#define CLAIM\(f\) \(!skipClaims && \(f\)\(c,rt,pc\) && \(\(pc==0x[0-9a-f]+&&std::fprintf\(stderr,"claim %s\\n",#f\)\),mathClaimer=&f,true\)\)',
         '#define CLAIM(f) (!skipClaims && f(c,rt,pc) && (mathClaimer=&f,true))',s)
m=re.search(r'#define CLAIM\(f\) \(!skipClaims && \(f\)\(c,rt,pc\)[^\n]*\n',s)
if m: s=s[:m.start()]+'#define CLAIM(f) (!skipClaims && f(c,rt,pc) && (mathClaimer=&f,true))\n'+s[m.end():]
assert 'CLAIMDbg' not in s and 'fprintf(stderr,"claim' not in s

# Shift the table: every 0x291xxx inside nativeParticleTrailInstruction.
lo,hi=s.index('bool nativeParticleTrailInstruction'),s.index('bool mathBlock72')
body=s[lo:hi]
body2=re.sub(r'0x(291[0-9a-f]{3})',lambda m:f'0x{int(m.group(1),16)+0x59d0:x}',body)
assert body2.count('0x297760')==3 and body2.count('0x2978ec')==3, (body2.count('0x297760'),body2.count('0x2978ec'))
s=s[:lo]+body2+s[hi:]
p.write_text(s,encoding='utf-8')
print('fixed')