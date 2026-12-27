"""Temporary: print which CLAIM in the default chain handles 0x4106a0."""
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'chs_src/bozo/native_math.cpp'
s=p.read_text(encoding='utf-8')
old='    return CLAIM(nativeBoundsFold) || CLAIM(nativeConeTargets) || CLAIM(nativeBattleBox) || CLAIM(nativeSlotBlend) || CLAIM(nativeSlotCarry) || CLAIM(nativeSlotTurnPoint) || CLAIM(nativeVectorSlerp) || CLAIM(nativeSolverRegisters) || CLAIM(nativeSolver490f30) || CLAIM(nativeSegmentPair) || CLAIM(nativeTriangleProject) || CLAIM(nativeTriangleOverlap) || CLAIM(nativeParticleStep) || CLAIM(nativeParticleBox) || CLAIM(nativeTrailEmitter) || CLAIM(nativeProgramEmitter) || CLAIM(nativeSnowEmitter) || CLAIM(nativeSnowShift) || CLAIM(nativeSimpleEmitter) || CLAIM(nativeLinearEmitter) || CLAIM(nativeCameraOffset) || CLAIM(nativeCollisionShape) || CLAIM(nativeHeightNormals) || CLAIM(nativeSpriteMove) || CLAIM(nativeRowPoints) || CLAIM(nativeRowEmitter) || CLAIM(nativeEmitterClock) || CLAIM(nativeConstantStore) || CLAIM(nativeLengthIdiom) || CLAIM(nativeMacroIdiom) || CLAIM(nativeInverseIdiom) || nativeQuaternionIdiom(c,rt,pc);'
assert s.count(old)==1, s.count(old)
new=old.replace('CLAIM(','CLAIMDbg(')
dbg='#define CLAIMDbg(f) ({const bool bz_(f);if(bz_&&pc==0x4106a0)std::fprintf(stderr,"claim %s at %x\\n",#f,pc);bz_;})\n'
p.write_text(s.replace(old,dbg+new),encoding='utf-8')
print('patched')