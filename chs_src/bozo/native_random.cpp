#include "native_cast.h"
#include "native_random.h"
#include "bozo/ee/dispatcher.h"
#include <stdexcept>
#include <cstdio>
#include <cstring>
#include <map>
#include <optional>
namespace vp2s {
bool nativeRandomSeed(uint8_t *,R5900Context *ctx,Runtime *rt,uint32_t pc){
    if(pc!=0x29e10c && pc!=0x29e110 && pc!=0x29e114)return false;
    auto *dispatcher=rt?vp2s::nativeCast<bozo::ee::Dispatcher>(rt->services):nullptr;
    auto *owner=dispatcher?vp2s::nativeCast<RandomOwner>(&dispatcher->host()):nullptr;
    if(!ctx || !owner)throw std::runtime_error("native procedural random initialization requires per-run ownership");
    if(pc==0x29e10c){owner->proceduralRandom().seed(ctx->r[2].uw[0]);std::fprintf(stderr,"[vp2s:random] seeded %06x\n",owner->proceduralRandom().bits());}
    // Following initialization/read instructions are retired. The read has no
    // game-data output; no VU vector, random register or pipeline is retained.
    // Every procedural consumer remains guarded until lowered to this stream.
    return true;
}
// RNEXT.x vf31 (4b1f043c) advances the stream and puts it in vf31.x; the QMFC2(.I) that
// follows moves vf31 into a GPR. Each listed site's compiled code reads only that GPR's low
// word (mtc1), the random float in [1, 2); the other lanes are written 0 (RNEXT writes x only
// and those lanes are never read there).
//   mod028 4a45d8 / 4a45dc (v1): the angle 2 pi (r - 1) of a battle effect's random turn.
//   mod028 4a41b0 (the same effect spawn), nine more v1 pairs: its size 1 + (r - 1)/4, the
//   offset direction and length, and the turn vector (each v1 read only by an mtc1, checked offline).
bool nativeRandomNext(uint8_t *,R5900Context *ctx,Runtime *rt,uint32_t pc){
    struct Site{uint32_t next,move;unsigned reg;};
    // mod001 2439f0 (the general particle emitter's step, class 154810): its program opcodes 0x20..0x29
    // and the jitter (+132 = 1) draw this way; each QMFC2.I target (a0, a1 or v1) is read only by an
    // mtc1 before it is written again (checked offline over the whole function).
    // mod028 4a73b0 (constructor of battle class 173010, frame 72200): a0 = r, read only by the mtc1 at 4a7434;
    // +3d4 = 0.13865 + 0.17453 (r - 1). The branch at 4a7464 returns without reading a0. Four more
    // there: 4a75b4 (a0, mtc1 4a75e0, then a0 = s1): +a0 = 0.9 + 0.3 (r - 1); 4a77ec (v1, mtc1
    // 4a7800): sp+78 = 0.5 - (r - 1); 4a7894 / 4a78dc (v1, mtc1 4a78a8 / 4a78f0): +3d8 = 2 + 5 (r - 1),
    // +3dc = 0.5 + 3 (r - 1). No v1 reader follows any of them before it is written again.
    // mod028 4a7b0c (class 173010, frame 72240): a0 = r, mtc1 4a7be0 (then a0 = s3); int(-201.2 + 507.2 (r - 1)).
    // mod028 3e6b94's victory scatter (battle frame 75420): 3e6c90 / 3e6cc0 (v1, mtc1 3e6ca8 / 3e6cd4): sp+140 and
    // sp+140 again = 0.5 - (r - 1), then normalised with sp+144 = 0 (the normalize25 words); v1 is not read again.
    // mod028 48da30 (the victory's scatter, battle frame 75460): ten draws (a0, a1 or v1), each target read only by
    // the mtc1 after it before it is written again (checked over the function's listing).
    // mod028 48c380 (the victory's burst): 48c5d8 (a0, mtc1 48c5f4; a0 is written again at 48c648 before any read).
    // mod138 532e68 (battle 0x30's effect): four draws, v1 (532e70, mtc1 532e88), v1 (532ed8, mtc1 532ef8, then lui v1), a0 (532f90,
    // mtc1 532fa8), a0 (532fd8, mtc1 532ffc, then addiu a0); none of the targets is read otherwise before it is written again.
    // mod134 5336b8 (battles 0x1c / 0x32): two draws, v1 (5336d8, mtc1 5336fc, then lui v1 at 533708) and v1 (5337b4,
    // mtc1 5337d8, then lui v1 at 5337ec); no branch between, v1 is not read otherwise.
    // mod028 48d7e4 (battle 0x18 started with flags 0x0300, frame ~63400): v1 = r, read only by the mtc1 at 48d800
    // (f3 = r; sp+34 = sp+44 - 0.25 (r - 1)); v1 is not read again before the lui at 48d86c.
    // mod164 (slot 0x532100, battles 0xba / 0xbb): its 21 draws (532e70 is listed below with another module's); each target
    // is read only by the next mtc1 before it is written again or the code branches to where it is written first (a scan of
    // the module, the four branching ones checked by hand: 532d00, 533b80, 533e8c, 535f40; 533ffc's v1 waits across a call).
    // mod166 (slot 0x532100, field encounter 0xd7 on map 423) 5335dc: one draw, v1 (mtc1 533608 makes r - 1, then lui v1
    // at 53361c). mod211 (slot 0x53a280, the same encounter) 53b75c: the same draw (mtc1 53b788, lui v1 at 53b79c).
    // mod157 (slot 0x532100, scripted battle 0x73) 53373c / 533774 / 5337ac and mod139 (same slot, encounter 0x79) 532c48 /
    // 532c8c / 532d84: v1 each time, read only by one mtc1 before it is written again (strong-party sweep 2026-11-27).
    // mod028 4849b4 (a battle effect's jitter): three v1 draws (4849d8 / 4849f8 / 484a18), each read only by the mtc1 after it
    // (sp+10.. = r - 1); v1 is not read again before the +20 method call. mod028 495c70: three v1 draws (495c90 / 495cb8 /
    // 495ce0), each read only by the next mtc1 (r - 1.5), then v1 = s0+5d0 is written before any read.
    // mod028 48d510 (48d6a4) and 49cee0 (49db68 / 49dba8 / 49dbe8): v1 draws, each read only by the next mtc1 before calls
    // and later writes (checked over the listings).
    // mod068 (5273e0: six draws, 527e80: three), mod112, mod152, mod169, mod194, mod202, mod214 (field encounter effects): each
    // target (v1, or a1 before the object's +28 getter, which takes a0 only) is read only by the mtc1 after it before it is
    // written again or a call (checked over the listings).
    // mod047 5169a8 (map 468): s3 = r, read only by the mtc1 at 5169b8; the loop's head (lw 516930) or the epilogue
    // (lq 516ae0) writes s3 before any other read.
    static constexpr Site sites[]={{0x51bca8,0x51bcac,19},{0x5297c0,0x5297c4,4},{0x52c90c,0x52c910,3},{0x52ca30,0x52ca34,3},{0x52ca80,0x52ca84,3},{0x52cb58,0x52cb5c,3},{0x52cba0,0x52cba4,3},{0x52cbe8,0x52cbec,3},{0x52dbc4,0x52dbc8,3},{0x52dbfc,0x52dc00,3},{0x52dc34,0x52dc38,3},{0x537ba8,0x537bac,5},{0x537c10,0x537c14,3},{0x538e28,0x538e2c,3},{0x538e58,0x538e5c,3},{0x538eb0,0x538eb4,3},{0x53fd28,0x53fd2c,5},{0x53fd90,0x53fd94,3},{0x5400c8,0x5400cc,3},{0x54010c,0x540110,3},{0x540204,0x540208,3},{0x540fa8,0x540fac,3},{0x540fd8,0x540fdc,3},{0x541030,0x541034,3},{0x5431a8,0x5431ac,5},{0x543210,0x543214,3},
        {0x492a04,0x492a08,3},{0x4a2ec8,0x4a2ecc,3},{0x4a2f08,0x4a2f0c,3},{0x4a2f48,0x4a2f4c,3},{0x489e68,0x489e6c,3},{0x489e88,0x489e8c,3},{0x489ea8,0x489eac,3},{0x49aff0,0x49aff4,3},{0x49b018,0x49b01c,3},{0x49b040,0x49b044,3},
        {0x538a3c,0x538a40,3},{0x538a74,0x538a78,3},{0x538aac,0x538ab0,3},{0x537f48,0x537f4c,3},{0x537f8c,0x537f90,3},{0x538084,0x538088,3},
        {0x5388dc,0x5388e0,3},{0x540a5c,0x540a60,3},{0x538000,0x538004,3},{0x53819c,0x5381a0,3},{0x5381c8,0x5381cc,3},{0x538220,0x538224,3},{0x538dec,0x538df0,3},{0x538e34,0x538e38,3},{0x538e80,0x538e84,3},{0x539018,0x53901c,3},{0x539048,0x53904c,4},{0x539160,0x539164,4},{0x53918c,0x539190,4},{0x5392a4,0x5392a8,3},{0x5392d0,0x5392d4,3},{0x5392fc,0x539300,3},{0x539358,0x53935c,4},{0x5393c8,0x5393cc,5},{0x539428,0x53942c,4},{0x539474,0x539478,4},{0x5394fc,0x539500,4},{0x53b240,0x53b244,4},{0x492b44,0x492b48,3},{0x5389d8,0x5389dc,3},{0x538ab4,0x538ab8,3},{0x538170,0x538174,3},{0x5381d8,0x5381dc,3},{0x538290,0x538294,4},{0x5382d8,0x5382dc,4},{0x491938,0x49193c,4},{0x492e38,0x492e3c,4},{0x493074,0x493078,5},{0x493158,0x49315c,4},{0x493184,0x493188,4},{0x4931b4,0x4931b8,4},
        {0x493240,0x493244,3},{0x493318,0x49331c,3},{0x4933c4,0x4933c8,4},{0x4933e4,0x4933e8,4},{0x493404,0x493408,4},
        // Pack overlays built in since ea5961b (2026-12-03; static audit 2026-12-11), 80 more pairs: mod051, 053, 064, 066,
        // 074, 079, 081, 083, 089, 094, 096, 098, 104, 109, 205, 239, 247, 250, 256, 258, 267. Each target is read only by
        // mtc1s before it is written again, a return (a0 / a1) or a call that does not take it (v1; mod258 541360's a1 goes
        // to the +28 getter, which takes a0 only, as mod112's): every path checked by a script over the module listings.
        {0x528d0c,0x528d10,3},{0x528e30,0x528e34,3},{0x528e80,0x528e84,3},{0x528f58,0x528f5c,3},{0x528fa0,0x528fa4,3},{0x528fe8,0x528fec,3},{0x529480,0x529484,4},{0x5297a4,0x5297a8,3},{0x5297dc,0x5297e0,3},{0x529814,0x529818,3},{0x529b98,0x529b9c,4},{0x529ebc,0x529ec0,3},{0x529ef4,0x529ef8,3},{0x529f2c,0x529f30,3},{0x529fc4,0x529fc8,3},{0x529ffc,0x52a000,3},{0x52a034,0x52a038,3},{0x52d080,0x52d084,4},{0x52d3a4,0x52d3a8,3},{0x52d3c0,0x52d3c4,4},{0x52d3dc,0x52d3e0,3},{0x52d414,0x52d418,3},{0x52d798,0x52d79c,4},{0x52dabc,0x52dac0,3},{0x52daf4,0x52daf8,3},{0x52db2c,0x52db30,3},{0x53050c,0x530510,3},{0x530630,0x530634,3},{0x530680,0x530684,3},{0x530758,0x53075c,3},{0x5307a0,0x5307a4,3},{0x5307e8,0x5307ec,3},{0x530c80,0x530c84,4},{0x530fa4,0x530fa8,3},{0x530fc0,0x530fc4,4},{0x530fdc,0x530fe0,3},{0x531014,0x531018,3},{0x531398,0x53139c,4},{0x5316bc,0x5316c0,3},{0x5316f4,0x5316f8,3},{0x53172c,0x531730,3},{0x5317c4,0x5317c8,3},{0x5317fc,0x531800,3},{0x531834,0x531838,3},{0x53410c,0x534110,3},{0x534230,0x534234,3},{0x534280,0x534284,3},{0x534358,0x53435c,3},{0x5343a0,0x5343a4,3},{0x5343e8,0x5343ec,3},{0x534880,0x534884,4},{0x534ba4,0x534ba8,3},{0x534bc0,0x534bc4,4},{0x534bdc,0x534be0,3},{0x534c14,0x534c18,3},{0x534f98,0x534f9c,4},{0x5352bc,0x5352c0,3},{0x5352f4,0x5352f8,3},{0x53532c,0x535330,3},{0x5353c4,0x5353c8,3},{0x5353fc,0x535400,3},{0x535434,0x535438,3},{0x540bbc,0x540bc0,3},{0x540bf4,0x540bf8,3},{0x540c2c,0x540c30,3},{0x543548,0x54354c,3},{0x54358c,0x543590,3},{0x543684,0x543688,3},{0x543edc,0x543ee0,3},{0x54403c,0x544040,3},{0x544074,0x544078,3},{0x5440ac,0x5440b0,3},{0x544428,0x54442c,3},{0x544458,0x54445c,3},{0x5444b0,0x5444b4,3},{0x546628,0x54662c,5},{0x546690,0x546694,3},{0x5469c8,0x5469cc,3},{0x546a0c,0x546a10,3},{0x546b04,0x546b08,3},
        {0x3ec360,0x3ec364,3},{0x3ec390,0x3ec394,3},{0x4a9938,0x4a993c,3},{0x4acf2c,0x4acf30,4},{0x4ac77c,0x4ac780,4},{0x4ac914,0x4ac918,4},{0x4acb4c,0x4acb50,3},{0x4acbf4,0x4acbf8,3},{0x4acc3c,0x4acc40,3},
        {0x4a95fc,0x4a9600,3},{0x4a96b0,0x4a96b4,3},{0x4a96dc,0x4a96e0,3},{0x4a9708,0x4a970c,3},{0x4a9754,0x4a9758,3},{0x4a97d0,0x4a97d4,3},{0x4a97fc,0x4a9800,3},{0x4a9828,0x4a982c,3},{0x4a9854,0x4a9858,3},
        {0x243e2c,0x243e30,4},{0x243e6c,0x243e70,4},{0x243eb0,0x243eb4,4},{0x243efc,0x243f00,4},{0x243f3c,0x243f40,4},{0x243f80,0x243f84,4},{0x243fcc,0x243fd0,4},{0x24400c,0x244010,4},{0x244050,0x244054,4},{0x24409c,0x2440a0,4},{0x2440dc,0x2440e0,4},{0x244120,0x244124,4},{0x24416c,0x244170,4},{0x2441ac,0x2441b0,4},{0x2441f0,0x2441f4,4},{0x24423c,0x244240,4},{0x24427c,0x244280,4},{0x2442c0,0x2442c4,4},{0x24430c,0x244310,5},{0x24434c,0x244350,5},{0x244390,0x244394,5},{0x2443d4,0x2443d8,5},{0x244424,0x244428,5},{0x244464,0x244468,5},{0x2444a8,0x2444ac,5},{0x2444ec,0x2444f0,5},{0x24454c,0x244550,4},{0x2445a4,0x2445a8,4},{0x2445e4,0x2445e8,4},{0x244a70,0x244a74,3},{0x244aa8,0x244aac,3},{0x244ae0,0x244ae4,3},{0x244b18,0x244b1c,3}};
    // mod059 (slot 0x523100, the final battle on event map 533) 5244b0: a0 = r, read only by the mtc1 at 5244c8
    // (+1250 += 0.02 (r - 1)); the code then branches to the epilogue 524520, which does not read a0.
    // mod001 2961a0, the general emitter's step compiled again for class 1585f0 (battle 0x1c): the same draws,
    // each pair 527a8 higher, with the same readers (see nativeProgramEmitter).
    // mod003 40d1b0, the same step for the field classes 162330 / 163fa0: each pair 1c97c0 higher.
    // mod047 (slot 0x513f80, chapter 4's snowfield map 468): the same step at 51bee0, every pair 2d84f0 higher.
    const auto canonical=pc>=0x243e2c+0x527a8 && pc<=0x244b1c+0x527a8?pc-0x527a8:pc>=0x243e2c+0x1cf090 && pc<=0x244b1c+0x1cf090?pc-0x1cf090:
        pc>=0x243e2c+0x2dd8f0 && pc<=0x244b1c+0x2dd8f0?pc-0x2dd8f0:pc;
    const Site *site=nullptr;bool move=false;
    for(const auto &s:sites){if(canonical==s.next)site=&s;else if(canonical==s.move){site=&s;move=true;}}    if(!site || !rt)return false;
    uint32_t word=0;if(const auto *p=rt->memory.hostPointer(pc,4))std::memcpy(&word,p,4);
    if(word!=(move?(0x4820f801u|site->reg<<16):0x4b1f043cu))return false;   // another overlay at these addresses
    auto *dispatcher=vp2s::nativeCast<bozo::ee::Dispatcher>(rt->services);
    auto *owner=dispatcher?vp2s::nativeCast<RandomOwner>(&dispatcher->host()):nullptr;
    if(!ctx || !owner)throw std::runtime_error("native procedural random draw requires per-run ownership");
    static std::map<const Runtime *,std::optional<float>> drawn;auto &value=drawn[rt];
    if(!move){value=owner->proceduralRandom().next();return true;}
    if(!value)throw std::runtime_error("native procedural random move without its draw");
    uint32_t bits;std::memcpy(&bits,&*value,4);ctx->r[site->reg].uw[0]=bits;ctx->r[site->reg].uw[1]=ctx->r[site->reg].uw[2]=ctx->r[site->reg].uw[3]=0;
    value.reset();return true;
}
}
