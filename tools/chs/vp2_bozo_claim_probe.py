"""Claim-chain probe: print which handler claims the given pc. Usage: script <pc> [chs|usa]."""
import sys
from pathlib import Path
pc=int(sys.argv[1],16); which=sys.argv[2] if len(sys.argv)>2 else 'chs'
p=(Path(__file__).resolve().parents[2]/'chs_src/bozo/native_math.cpp') if which=='chs' else (Path(__file__).resolve().parents[2]/'bozo/native_math.cpp')
s=p.read_text(encoding='utf-8')
old='    return CLAIM(nativeBoundsFold) || CLAIM(nativeConeTargets) || CLAIM(nativeBattleBox) || CLAIM(nativeSlotBlend) || CLAIM(nativeSlotCarry) || CLAIM(nativeSlotTurnPoint) || CLAIM(nativeVectorSlerp) || CLAIM(nativeSolverRegisters) || CLAIM(nativeSolver490f30) || CLAIM(nativeSegmentPair) || CLAIM(nativeTriangleProject) || CLAIM(nativeTriangleOverlap) || CLAIM(nativeParticleStep) || CLAIM(nativeParticleBox) || CLAIM(nativeTrailEmitter) || CLAIM(nativeProgramEmitter) || CLAIM(nativeSnowEmitter) || CLAIM(nativeSnowShift) || CLAIM(nativeSimpleEmitter) || CLAIM(nativeLinearEmitter) || CLAIM(nativeCameraOffset) || CLAIM(nativeCollisionShape) || CLAIM(nativeHeightNormals) || CLAIM(nativeSpriteMove) || CLAIM(nativeRowPoints) || CLAIM(nativeRowEmitter) || CLAIM(nativeEmitterClock) || CLAIM(nativeConstantStore) || CLAIM(nativeLengthIdiom) || CLAIM(nativeMacroIdiom) || CLAIM(nativeInverseIdiom) || nativeQuaternionIdiom(c,rt,pc);'
assert s.count(old)==1
new=old.replace('CLAIM(','CLAIMDbg(')
dbg=f'#define CLAIMDbg(f) ({{const bool bz_=(f)(c,rt,pc);if(bz_&&pc==0x{pc:x})std::fprintf(stderr,"claim %s at %x\\n",#f,pc);bz_;}})\n'
p.write_text(s.replace(old,dbg+new),encoding='utf-8')
print(f'{which}: probing {pc:x}')