"""Revert the CLAIMDbg probe."""
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'chs_src/bozo/native_math.cpp'
s=p.read_text(encoding='utf-8')
dbg='#define CLAIMDbg(f) ({const bool bz_(f);if(bz_&&pc==0x4106a0)std::fprintf(stderr,"claim %s at %x\\n",#f,pc);bz_;})\n'
assert dbg in s, 'dbg missing'
s=s.replace(dbg,'').replace('CLAIMDbg(','CLAIM(')
p.write_text(s,encoding='utf-8')
print('reverted')