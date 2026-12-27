#include "native_particles.h"
#include "native_math.h"
#include "native_float_oracle.h"
#include "bozo/ops_vu0.h"
#include "bozo/ee/dispatcher.h"
#include "bozo/port.h"
#include "particles_original_functions.h"
#include "particles_adapted_functions.h"
#include <cstdio>
#include <bit>
#include <cstring>
#include <cmath>
#include <algorithm>
#include <immintrin.h>
#include <set>
#include <source_location>
#include <stdexcept>
namespace {
void check(bool v,std::source_location at=std::source_location::current()){if(!v)throw std::runtime_error("particle assertion at "+std::to_string(at.line()));}
template<class T>T read(Runtime &rt,uint32_t at){T v;auto *p=rt.memory.hostPointer(at,sizeof(v));check(p);std::memcpy(&v,p,sizeof(v));return v;}
template<class T>void write(Runtime &rt,uint32_t at,T v){auto *p=rt.memory.hostPointer(at,sizeof(v));check(p);std::memcpy(p,&v,sizeof(v));}
struct Host:bozo::ee::Host,bozo::port::Host,vp2s::ParticleOwner,vp2s::AssetOwner {
    bool reference=false,ready=true,dirty=true;vp2s::NativeParticles particles;vp2s::NativeAssets assets;std::set<uint32_t> sites;
    unsigned total=0,emitted=0,group=1,publications=0,points=0,finished=0;
    std::optional<vp2s::ParticleBounds> box;
    vp2s::NativeParticles &nativeParticles()override{return particles;}
    vp2s::NativeAssets &nativeAssets()override{return assets;}
    bozo::libs::Libraries &libraries()override{throw std::runtime_error("libraries");}
    bool nativeGraphics()const override{return true;}
    bool nativeInstruction(uint8_t *,R5900Context *c,Runtime *rt,uint32_t pc)override{
        sites.insert(pc);
        if(pc==0x22ed88){++publications;points+=c->r[2].uw[0];}
        if(!reference){const auto handled=vp2s::nativeParticleInstruction(c,rt,pc);check(handled.has_value());return *handled;}
        if(pc==0x22e9e0){box.reset();return true;}
        if(pc==0x22eb9c){box=vp2s::ParticleBounds{read<std::array<float,4>>(*rt,0x3633c0),read<std::array<float,4>>(*rt,0x3633e0)};return true;}
        if(pc==0x22eba0 || pc==0x22ed94 || pc==0x22ed9c || pc==0x22eda4 || pc==0x22edbc)return true;
        if(std::find(std::begin(vp2s::particleSphereSites),std::end(vp2s::particleSphereSites),pc)!=std::end(vp2s::particleSphereSites)){
            if(pc==0x22ef18){check(box.has_value());const auto fp=_mm_getcsr();
                const auto bits=[](float v){return std::bit_cast<uint32_t>(v);};std::array<uint32_t,4> sphere;uint32_t square[3];
                const auto padding=read<uint32_t>(*rt,c->r[29].uw[0]+0xf0);
                for(unsigned i=0;i<3;++i){sphere[i]=vp2s::test::product(vp2s::test::sum(bits(box->minimum[i]),bits(box->maximum[i])),bits(box->maximum[3]));
                    const auto extent=vp2s::test::sum(vp2s::test::sum(bits(box->maximum[i]),sphere[i]^0x80000000u),padding);square[i]=vp2s::test::product(extent,extent);}
                const auto sum=vp2s::test::sum(vp2s::test::sum(square[0],square[1]),vp2s::test::product(0x3f800000,square[2]));
                volatile float root=static_cast<float>(std::sqrt(std::abs(double(std::bit_cast<float>(sum)))));sphere[3]=vp2s::test::product(0x3f800000,bits(root));
                const auto object=c->r[21].uw[0];write(*rt,object+0xa40,box->minimum);write(*rt,object+0xa50,box->maximum);write(*rt,object+0xa60,sphere);_mm_setcsr(fp);
            }return true;
        }
        if(pc==0x22efa0)return false;
        check(pc==0x22ed88);const auto stack=c->r[29].uw[0],to=read<uint32_t>(*rt,stack+0xe0),source=c->r[16].uw[0];
        const auto count=read<uint32_t>(*rt,source+0x10);check(count==c->r[2].uw[0]);
        // Independent typed point-chunk publication. No device register or
        // packed transfer command is inspected by either test path.
        const auto bytes=32+count*48;std::vector<uint8_t> record(bytes);std::memcpy(record.data(),rt->memory.hostPointer(source,bytes),bytes);
        std::memcpy(rt->memory.hostPointer(to,bytes),record.data(),bytes);return true;
    }
    void frameEnd(Runtime *,R5900Context *)override{throw std::runtime_error("frame");}
    bool callLibrary(Runtime *,R5900Context *,uint32_t)override{return false;}
    void libraryCall(bozo::ee::Dispatcher &d,R5900Context *c,uint32_t pc)override{
        auto &rt=d.runtime();const auto object=c->r[4].uw[0];
        // Bounded software emitter/pose callbacks. They isolate the original
        // complete buffer writer, not the emitter's animation/physics internals.
        if(pc==0x172000)c->r[2].ud[0]=ready; // ready
        else if(pc==0x172010 || pc==0x2a1130 || pc==0x137c90 || pc==0x137cf8){}
        else if(pc==0x172020)c->r[2].ud[0]=dirty;
        else if(pc==0x172030)c->r[2].ud[0]=group;
        else if(pc==0x172040)emitted=0; // begin substep
        else if(pc==0x172050 || pc==0x172060){}
        else if(pc==0x172070){check(object==0x190000 && c->r[7].uw[0]==0 && c->r[6].uw[0]>=0x70000020 && c->r[6].uw[0]<=0x70000a20);
            const auto count=std::min(c->r[5].uw[0],total-emitted);check(count%group==0);
            for(unsigned i=0;i<count;++i){std::array<uint32_t,12> point;
                for(unsigned j=0;j<12;++j)point[j]=0x3f000000u+(emitted+i)*192+j*17;point[3]=0x3f800000;point[11]=(emitted+i)%16;
                std::memcpy(rt.memory.hostPointer(c->r[6].uw[0]+i*48,48),point.data(),48);
                std::array<float,4> position;std::memcpy(position.data(),point.data(),16);
                if(reference){if(box)for(unsigned j=0;j<3;++j){box->minimum[j]=std::min(box->minimum[j],position[j]);box->maximum[j]=std::max(box->maximum[j],position[j]);}}
                else particles.includePoint(c->r[29].uw[0],object,position);
            }
            emitted+=count;c->r[2].ud[0]=count;
        }
        else if(pc==0x171f80){}
        else if(pc==0x172090)++finished;
        else if(pc==0x1720a0)c->f[0]=.125f;
        else throw std::runtime_error("unsupported particle software callback");
        c->pc=c->r[31].uw[0];
    }
    void vu0Microprogram(bozo::ee::Dispatcher &,R5900Context *,uint32_t)override{throw std::runtime_error("VU");}
    void ioRead(bozo::ee::Dispatcher &,R5900Context *,uint32_t,uint32_t,uint64_t[2])override{throw std::runtime_error("device read");}
    void ioWrite(bozo::ee::Dispatcher &,R5900Context *,uint32_t,uint32_t,const uint64_t[2])override{throw std::runtime_error("device write");}
    void fault(bozo::ee::Dispatcher &,R5900Context *,const std::string &s)override{throw std::runtime_error(s);}
};
// cls: the owner class (154180, or battle 0x1b's 175920, a 1725d0 subclass with the same producer).
void initialize(Runtime &rt,unsigned index,uint32_t cls=0x154080){
    constexpr uint32_t object=0x180000,emitter=0x190000,table=0x1a0000;
    std::memset(rt.memory.flat(),0x51,bozo::kFlatBytes);std::memset(rt.memory.hostPointer(object,0xb10),0,0xb10);
    std::memset(rt.memory.hostPointer(emitter,0x100),0,0x100);std::memset(rt.memory.hostPointer(table,0x200),0,0x200);
    write(rt,object,cls);write(rt,cls+0x64,uint32_t(0x172010));
    write(rt,object+0xa90,emitter);write(rt,emitter,table);write(rt,object+0xaa0,uint32_t(0x1fff00));write(rt,object+0xaa4,uint32_t(0x21ff00));
    write(rt,object+0xaf9,uint8_t(index));write(rt,object+0xaff,uint8_t(3));write(rt,object+0xad0,1.f);
    write(rt,0x3636d8,1.f);write(rt,0x3636e8,.25f);write(rt,0x3635c8,uint32_t(0x1b0000));
    write(rt,table+0xf0,uint32_t(0x172000));write(rt,table+0x2c,uint32_t(0x172020));write(rt,table+0x38,uint32_t(0x172030));
    write(rt,table+0xc,uint32_t(0x172040));write(rt,table+0x10,uint32_t(0x172050));write(rt,table+0x14,uint32_t(0x172060));
    write(rt,table+0x18,uint32_t(0x172070));write(rt,table+0xfc,uint32_t(0x171f80));write(rt,table+0x28,uint32_t(0x172090));
    write(rt,table+0x48,uint32_t(0x1720a0));
    write(rt,0x3633c0,std::array<uint32_t,4>{0x7f800000,0x7f800000,0x7f800000,0x7fa01234});
    write(rt,0x3633e0,std::array<uint32_t,4>{0xff800000,0xff800000,0xff800000,0x3f000000});
}
}
int main(){try{
    Host old,now;old.reference=true;bozo::ee::Dispatcher a(old),b(now);
    a.setFunctions(particles_original_function_table,particles_original_function_count,particles_original_resume_table,particles_original_resume_count);
    b.setFunctions(particles_adapted_function_table,particles_adapted_function_count,particles_adapted_resume_table,particles_adapted_resume_count);
    a.runtime().port=&old;b.runtime().port=&now;
    for(auto *d:{&a,&b}){for(uint32_t pc=0x172000;pc<0x1720b0;pc+=0x10)d->bindLibrary(pc);for(uint32_t pc:{0x2a1130u,0x137c90u,0x137cf8u})d->bindLibrary(pc);}
    const auto saved=_mm_getcsr();unsigned callers=0,chunks=0,points=0;
    for(unsigned mode:{_MM_ROUND_NEAREST,_MM_ROUND_DOWN,_MM_ROUND_UP,_MM_ROUND_TOWARD_ZERO})for(unsigned seed=0;seed<128;++seed){
        auto &x=a.runtime(),&y=b.runtime();initialize(x,seed&1,seed&8?0x175820u:0x154080u);
        write(x,0x190004,uint8_t(seed&4?1:0));write(x,0x180ab4,float(seed%3)/16);write(x,0x180ab0,float(seed%5)/8);write(x,0x180ab8,float(seed%7)/4);
        std::memcpy(y.memory.flat(),x.memory.flat(),bozo::kFlatBytes);
        old.group=now.group=1+seed%3;old.total=now.total=(seed%20)*old.group;
        old.publications=now.publications=old.points=now.points=old.finished=now.finished=0;
        R5900Context p{};for(unsigned i=1;i<32;++i){p.r[i].ud[0]=seed*32+i;p.r[i].ud[1]=~p.r[i].ud[0];p.f[i]=float(i)/8;}
        std::memset(p.vu0_vf,0x45,sizeof(p.vu0_vf));std::memset(&p.vu0_acc,0x56,sizeof(p.vu0_acc));p.vu0_status=0x1234;
        p.r[4].ud[0]=0x180000;p.r[29].ud[0]=seed&2?0x70003f00:0x1fff000;p.r[31].ud[0]=0x16ff00;auto q=p;
        const auto control=(saved&~(_MM_ROUND_MASK|0x8040|0x3f))|mode|(seed&1?0x8040:0);_mm_setcsr(control);
        x.functions.generated(0x22e550)(x.memory.flat(),&p,&x);const auto fp=_mm_getcsr();_mm_setcsr(control);
        try{y.functions.generated(0x22e550)(y.memory.flat(),&q,&y);}catch(const std::exception &e){std::fprintf(stderr,"particle seed=%u mode=%x: %s\n",seed,mode,e.what());throw;}
        check(_mm_getcsr()==fp);_mm_setcsr(saved);p.cycleLimit=q.cycleLimit;
        if(std::memcmp(&p,&q,sizeof(p)) || std::memcmp(x.memory.flat(),y.memory.flat(),bozo::kFlatBytes)){
            std::fprintf(stderr,"particle pair seed=%u mode=%x\n",seed,mode);
            for(unsigned i=0;i<sizeof(p);++i)if(reinterpret_cast<uint8_t *>(&p)[i]!=reinterpret_cast<uint8_t *>(&q)[i]){std::fprintf(stderr,"CPU byte %x old=%02x new=%02x\n",i,reinterpret_cast<uint8_t *>(&p)[i],reinterpret_cast<uint8_t *>(&q)[i]);break;}
            for(unsigned i=0;i<bozo::kFlatBytes;++i)if(x.memory.flat()[i]!=y.memory.flat()[i]){std::fprintf(stderr,"RAM byte %x old=%02x new=%02x\n",i,x.memory.flat()[i],y.memory.flat()[i]);break;}
        }
        check(p.pc==0x16ff00 && !std::memcmp(&p,&q,sizeof(p)) && !std::memcmp(x.memory.flat(),y.memory.flat(),bozo::kFlatBytes));
        check(now.particles.outstanding()==0 && old.publications==now.publications && now.points==now.total && old.points==now.points && now.finished==1);
        check(read<uint8_t>(y,0x180af9)==((seed&1)^1) && read<uint32_t>(y,0x180ac0+(seed&1)*4)==now.publications);
        if((seed&4) && now.total){check(read<float>(y,0x180a4c)==1.f && read<float>(y,0x180a5c)==.5f);
            for(unsigned j=0;j<3;++j){check(read<uint32_t>(y,0x180a40+j*4)==0x3f000000u+j*17);check(read<uint32_t>(y,0x180a50+j*4)==0x3f000000u+(now.total-1)*192+j*17);}
            check(read<float>(y,0x180a6c)>=read<float>(y,0x180ab8));}
        chunks+=now.publications;points+=now.points;++callers;
    }
    check(old.sites==now.sites && now.sites.size()==24);
    for(unsigned seed=0;seed<64;++seed){
        auto &x=a.runtime(),&y=b.runtime();initialize(x,seed&1,seed&8?0x175820u:0x154080u);old.ready=now.ready=seed%4!=0;old.dirty=now.dirty=seed%4!=1;
        if(seed%4==2)write(x,0x180a90,uint32_t(0));if(seed%4==3)write(x,0x3636d8,0.f);
        std::memcpy(y.memory.flat(),x.memory.flat(),bozo::kFlatBytes);R5900Context p{};p.r[4].uw[0]=0x180000;p.r[29].uw[0]=0x1fff000;p.r[31].uw[0]=0x16ff00;auto q=p;
        old.publications=now.publications=0;x.functions.generated(0x22e550)(x.memory.flat(),&p,&x);y.functions.generated(0x22e550)(y.memory.flat(),&q,&y);
        p.cycleLimit=q.cycleLimit;check(!std::memcmp(&p,&q,sizeof(p)) && !std::memcmp(x.memory.flat(),y.memory.flat(),bozo::kFlatBytes));
        check(!now.publications && !old.publications && now.particles.outstanding()==0);
    }
    // mod003 3649f0's box sites (the game's words): LQC2 vf1 from a2, VMINI, VMAX join
    // the point to the driver frame's bounds (the method's frame is the driver's - 0x40).
    {auto &rt=b.runtime();initialize(rt,0);now.particles=vp2s::NativeParticles{};now.assets=vp2s::NativeAssets{};
        R5900Context c{};c.pc=0x22e9dc;c.r[21].uw[0]=0x180000;c.r[29].uw[0]=0x1fff000;write(rt,0x1fff0e0,uint32_t(0x1fff20));
        check(*vp2s::nativeParticleInstruction(&c,&rt,0x22e9e0));const auto frame=c.r[29].uw[0];
        write(rt,0x3633c0,std::array<float,4>{1,1,1,0});write(rt,0x3633e0,std::array<float,4>{2,2,2,.5f});c.r[3].uw[0]=0x3633c0;c.r[2].uw[0]=0x3633e0;
        check(*vp2s::nativeParticleInstruction(&c,&rt,0x22eb9c));check(*vp2s::nativeParticleInstruction(&c,&rt,0x22eba0));
        for(const auto &[pc,w]:{std::pair{0x36a284u,0xd8c10000u},{0x36a2c4u,0x4bc1d6afu},{0x36a2c8u,0x4bc1deebu}})write(rt,pc,w);
        R5900Context m{};m.r[29].uw[0]=frame-0x40;m.r[4].uw[0]=0x190000;m.r[6].uw[0]=0x1d0000;write(rt,0x1d0000,std::array<float,4>{-4,7,1.5f,9});
        auto math=[&](uint32_t pc){return vp2s::nativeMathInstruction(rt.memory.flat(),&m,&rt,pc);};
        bool order=false;try{math(0x36a2c4);}catch(const std::runtime_error &){order=true;}check(order);
        check(math(0x36a284));order=false;try{math(0x36a2c8);}catch(const std::runtime_error &){order=true;}check(order);
        check(math(0x36a2c4) && math(0x36a2c8));
        const auto grown=now.particles.bounds(frame,0x190000);
        check(grown.minimum[0]==-4 && grown.maximum[0]==2 && grown.minimum[1]==1 && grown.maximum[1]==7 && grown.minimum[2]==1 && grown.maximum[2]==2 && grown.maximum[3]==.5f);
        m.r[4].uw[0]=0x190010;order=false;try{math(0x36a284);}catch(const std::runtime_error &){order=true;}check(order);
        write(rt,0x36a2c4,uint32_t(0));check(!math(0x36a2c4));
        // 38cea0, a leaf method: the same words at 38cfec/38d010/38d018, frame = its sp.
        for(const auto &[pc,w]:{std::pair{0x3927acu,0xd8c10000u},{0x3927d0u,0x4bc1d6afu},{0x3927d8u,0x4bc1deebu}})write(rt,pc,w);
        m.r[29].uw[0]=frame;m.r[4].uw[0]=0x190000;write(rt,0x1d0000,std::array<float,4>{5,-3,2.5f,9});
        order=false;try{math(0x3927d8);}catch(const std::runtime_error &){order=true;}check(order);
        check(math(0x3927ac) && math(0x3927d0) && math(0x3927d8));
        const auto leaf=now.particles.bounds(frame,0x190000);
        check(leaf.minimum[0]==-4 && leaf.maximum[0]==5 && leaf.minimum[1]==-3 && leaf.maximum[1]==7 && leaf.maximum[2]==2.5f);
        m.r[29].uw[0]=frame-0x40;order=false;try{math(0x3927ac);}catch(const std::runtime_error &){order=true;}check(order);   // wrong frame
        // 44aef0 (forest emitter class): the same words at 44af7c/44afa4/44afa8, frame 0x40 as 3649f0.
        for(const auto &[pc,w]:{std::pair{0x45017cu,0xd8c10000u},{0x4501a4u,0x4bc1d6afu},{0x4501a8u,0x4bc1deebu}})write(rt,pc,w);
        m.r[29].uw[0]=frame-0x40;m.r[4].uw[0]=0x190000;write(rt,0x1d0000,std::array<float,4>{0,11,-1,9});
        check(math(0x45017c) && math(0x4501a4) && math(0x4501a8));
        const auto third=now.particles.bounds(frame,0x190000);
        check(third.minimum[0]==-4 && third.maximum[1]==11 && third.minimum[2]==-1 && third.maximum[0]==5);
        // mod028 48a820 (a battle emitter's +18, frame 0xf0): the point at v0 (word d8410000), the
        // emitter in s6 (a0 reused), MINI/MAX at 48aa10/48aa14.
        for(const auto &[pc,w]:{std::pair{0x48fd2cu,0xd8410000u},{0x48fd70u,0x4bc1d6afu},{0x48fd74u,0x4bc1deebu}})write(rt,pc,w);
        R5900Context e{};e.r[29].uw[0]=frame-0xf0;e.r[22].uw[0]=0x190000;e.r[4].uw[0]=0x1a0000;e.r[2].uw[0]=0x1d0010;write(rt,0x1d0010,std::array<float,4>{-9,3,12,9});
        auto bmath=[&](uint32_t pc){return vp2s::nativeMathInstruction(rt.memory.flat(),&e,&rt,pc);};
        check(bmath(0x48fd2c) && bmath(0x48fd70) && bmath(0x48fd74));
        const auto fourth=now.particles.bounds(frame,0x190000);
        check(fourth.minimum[0]==-9 && fourth.maximum[2]==12 && fourth.maximum[1]==11);
        e.r[22].uw[0]=0x1a0000;order=false;try{bmath(0x48fd2c);}catch(const std::runtime_error &){order=true;}check(order);   // not the frame's emitter
        // mod001 2847e0 (frame 0x240, emitter in s5): ten triplets, the point at r3 (the output)
        // or r4 (the record); two of them here, one per source register.
        for(const auto &[pc,w]:{std::pair{0x284e14u,0xd8610000u},{0x284e58u,0x4bc1d6afu},{0x284e5cu,0x4bc1deebu},
                {0x284f50u,0xd8810000u},{0x284fa8u,0x4bc1d6afu},{0x284facu,0x4bc1deebu}})write(rt,pc,w);
        R5900Context f{};f.r[29].uw[0]=frame-0x240;f.r[21].uw[0]=0x190000;f.r[4].uw[0]=0x1d0030;f.r[3].uw[0]=0x1d0020;
        write(rt,0x1d0020,std::array<float,4>{-13,0,0,1});write(rt,0x1d0030,std::array<float,4>{0,14,-6,1});
        auto fmath=[&](uint32_t pc){return vp2s::nativeMathInstruction(rt.memory.flat(),&f,&rt,pc);};
        check(fmath(0x284e14) && fmath(0x284e58) && fmath(0x284e5c) && fmath(0x284f50) && fmath(0x284fa8) && fmath(0x284fac));
        const auto fifth=now.particles.bounds(frame,0x190000);
        check(fifth.minimum[0]==-13 && fifth.maximum[1]==14 && fifth.minimum[2]==-6 && fifth.maximum[2]==12);
        order=false;try{fmath(0x284e58);}catch(const std::runtime_error &){order=true;}check(order);   // MINI without its load
        // mod003 3fbbe0 (maps 160 / 199 / 202; frame 0x240, emitter s5, 48 triplets): its first, at 3fbd34 / 3fbd8c / 3fbd90.
        {for(const auto &[pc,w]:{std::pair{0x4013b0u,0x27bdfdc0u},{0x403f80u,0x03e00008u},{0x401504u,0xd8610000u},{0x40155cu,0x4bc1d6afu},{0x401560u,0x4bc1deebu}})write(rt,pc,w);
         f.r[3].uw[0]=0x1d0040;write(rt,0x1d0040,std::array<float,4>{3,-15,20,1});
         check(fmath(0x401504) && fmath(0x40155c) && fmath(0x401560));
         const auto sixth=now.particles.bounds(frame,0x190000);check(sixth.minimum[1]==-15 && sixth.maximum[2]==20 && sixth.minimum[0]==-13);
         write(rt,0x4013b0,uint32_t(0));check(!fmath(0x401504));write(rt,0x4013b0,uint32_t(0x27bdfdc0u));}   // another overlay
        // mod001 23fa40 (the general emitter's +14, same frame and emitter register): three of its 48
        // triplets, one per source register r3, r6, r7.
        for(const auto &[pc,w]:{std::pair{0x23fa94u,0xd8610000u},{0x23faecu,0x4bc1d6afu},{0x23faf0u,0x4bc1deebu},{0x241ebcu,0xd8c10000u},{0x241f08u,0x4bc1d6afu},{0x241f0cu,0x4bc1deebu},
                {0x2422b4u,0xd8e10000u},{0x2422d8u,0x4bc1d6afu},{0x2422dcu,0x4bc1deebu}})write(rt,pc,w);
        f.r[3].uw[0]=0x1d0040;f.r[6].uw[0]=0x1d0050;f.r[7].uw[0]=0x1d0060;
        write(rt,0x1d0040,std::array<float,4>{-20,0,0,1});write(rt,0x1d0050,std::array<float,4>{0,21,0,1});write(rt,0x1d0060,std::array<float,4>{0,0,22,1});
        check(fmath(0x23fa94) && fmath(0x23faec) && fmath(0x23faf0) && fmath(0x241ebc) && fmath(0x241f08) && fmath(0x241f0c) && fmath(0x2422b4) && fmath(0x2422d8) && fmath(0x2422dc));
        const auto sixth=now.particles.bounds(frame,0x190000);
        check(sixth.minimum[0]==-20 && sixth.maximum[1]==21 && sixth.maximum[2]==22 && sixth.minimum[2]==-6);
        order=false;try{fmath(0x2422dc);}catch(const std::runtime_error &){order=true;}check(order);   // MAX without its load
        // mod001 28e290, 23fa40 compiled again for class 1585f0 (battle 0x1c): its triplets map one to one (here the first and the r7 one).
        for(const auto &[pc,w]:{std::pair{0x28e2e4u,0xd8610000u},{0x28e33cu,0x4bc1d6afu},{0x28e340u,0x4bc1deebu},{0x290a7cu,0xd8e10000u},{0x290aa0u,0x4bc1d6afu},{0x290aa4u,0x4bc1deebu}})write(rt,pc,w);
        write(rt,0x1d0040,std::array<float,4>{-30,0,0,1});write(rt,0x1d0060,std::array<float,4>{0,0,33,1});
        check(fmath(0x28e2e4) && fmath(0x28e33c) && fmath(0x28e340) && fmath(0x290a7c) && fmath(0x290aa0) && fmath(0x290aa4));
        const auto seventh=now.particles.bounds(frame,0x190000);check(seventh.minimum[0]==-30 && seventh.maximum[2]==33);
        write(rt,0x28e2e4,uint32_t(0));check(!fmath(0x28e2e4));   // another overlay's word there
        // mod001 287c30, a fifth compilation (battles 0x1c, 0x32): the first and the r7 triplet.
        for(const auto &[pc,w]:{std::pair{0x287c84u,0xd8610000u},{0x287cdcu,0x4bc1d6afu},{0x287ce0u,0x4bc1deebu},{0x28a41cu,0xd8e10000u},{0x28a440u,0x4bc1d6afu},{0x28a444u,0x4bc1deebu}})write(rt,pc,w);
        write(rt,0x1d0040,std::array<float,4>{-40,0,0,1});write(rt,0x1d0060,std::array<float,4>{0,0,44,1});
        check(fmath(0x287c84) && fmath(0x287cdc) && fmath(0x287ce0) && fmath(0x28a41c) && fmath(0x28a440) && fmath(0x28a444));
        {const auto eighth=now.particles.bounds(frame,0x190000);check(eighth.minimum[0]==-40 && eighth.maximum[2]==44);}
        // mod001 2814e0 (battle 0x4d's mode-1 emitter), one of five more compilations: the first and the r7 triplet.
        for(const auto &[pc,w]:{std::pair{0x281534u,0xd8610000u},{0x28158cu,0x4bc1d6afu},{0x281590u,0x4bc1deebu},{0x283bd4u,0xd8e10000u},{0x283bf8u,0x4bc1d6afu},{0x283bfcu,0x4bc1deebu}})write(rt,pc,w);
        write(rt,0x1d0040,std::array<float,4>{-50,0,0,1});write(rt,0x1d0060,std::array<float,4>{0,0,55,1});
        check(fmath(0x281534) && fmath(0x28158c) && fmath(0x281590) && fmath(0x283bd4) && fmath(0x283bf8) && fmath(0x283bfc));
        {const auto ninth=now.particles.bounds(frame,0x190000);check(ninth.minimum[0]==-50 && ninth.maximum[2]==55);}
        now.particles=vp2s::NativeParticles{};
    }
    // mod003 40b080, the trail emitter: every VU0 site with the game's word at its address. A
    // test-only oracle executes each word through the engine's VU0 reference ops (bozo::vu0) on
    // its own copy of RAM; the native semantic step must leave identical records, outputs,
    // stack publications and box, over all six mode branches, the three trail kinds and 0..2
    // curve rows, two particles per call.
    {auto &y=b.runtime(),&x=a.runtime();initialize(y,0);now.particles=vp2s::NativeParticles{};now.assets=vp2s::NativeAssets{};
        R5900Context c{};c.pc=0x22e9dc;c.r[21].uw[0]=0x180000;c.r[29].uw[0]=0x1fff000;write(y,0x1fff0e0,uint32_t(0x1fff20));
        check(*vp2s::nativeParticleInstruction(&c,&y,0x22e9e0));const auto frame=c.r[29].uw[0];
        write(y,0x3633c0,std::array<float,4>{1e9f,1e9f,1e9f,0});write(y,0x3633e0,std::array<float,4>{-1e9f,-1e9f,-1e9f,.5f});c.r[3].uw[0]=0x3633c0;c.r[2].uw[0]=0x3633e0;
        check(*vp2s::nativeParticleInstruction(&c,&y,0x22eb9c));check(*vp2s::nativeParticleInstruction(&c,&y,0x22eba0));
        // The game's words (from the mod003 listing) at their addresses.
        const std::pair<uint32_t,uint32_t> words[]={
            {0x4108f4,0x48a22800},{0x4108fc,0xd8540000},{0x410938,0x4be00798},{0x410940,0xd85d0000},
            {0x410a28,0xda410000},{0x410a30,0xda220000},{0x410a38,0xd9040000},{0x410a40,0xdac30000},{0x410a48,0xda060000},{0x410a50,0xd8670000},{0x410a58,0xd8480000},
            {0x410ae8,0xd88b0000},{0x410af4,0x48a46000},{0x410af8,0x4bc00abc},{0x410afc,0x4bcc5848},
            {0x410b34,0x4bc00abc},{0x410b38,0x4bc0a0bf},{0x410b3c,0x4bc51048},{0x410b40,0x4bfe32bc},{0x410b44,0x4be53988},{0x410b48,0x4bc022bc},{0x410b4c,0x4bc51108},
            {0x410b50,0x4bc012bc},{0x410b54,0x4bc51888},{0x410b58,0x4a251084},{0x410b5c,0x4be03190},{0x410b60,0x4a252100},{0x410b64,0x4be039bf},{0x410b68,0x4be541c8},
            {0x410b6c,0x4bc1d6af},{0x410b70,0x4bfd3194},{0x410b74,0x4bc1deeb},{0x410b78,0xfae10000},{0x410b7c,0xfae60010},
            {0x410be0,0xf9040000},{0x410be4,0xfa410000},{0x410be8,0xfa220000},{0x410bec,0xfa060000},{0x410bf0,0xf8670000},
            {0x410c58,0xf9040000},{0x410c5c,0xfa410000},{0x410c60,0xfa220000},{0x410c64,0xfa060000},{0x410c68,0xf8670000},
            {0x410ce0,0x4bc007c3},{0x410ce4,0xf9040000},{0x410ce8,0x4bc4212a},{0x410cec,0xfa410000},{0x410cf0,0xfa220000},{0x410cf4,0xfa060000},{0x410cf8,0xf8670000},
            {0x410cfc,0x4b04203d},{0x410d00,0x4b04f90a},{0x410d0c,0xf8440000},
            {0x410d7c,0xd8480000},{0x410d80,0xd8490010},{0x410d84,0xd84a0020},{0x410d88,0xd84b0030},{0x410d8c,0x4be141bc},{0x410d90,0x4be148bd},{0x410d94,0x4be150be},{0x410d98,0x4be05c8b},
            {0x410d9c,0xf9040000},{0x410da0,0xfa410000},{0x410da4,0xfa220000},{0x410da8,0xfa060000},{0x410dac,0xf8670000},{0x410db4,0xf8520000},
            {0x410e20,0xf9040000},{0x410e24,0xfa410000},{0x410e28,0xfa220000},{0x410e2c,0xfa060000},{0x410e30,0xf8670000},
            {0x410ec0,0xf9040000},{0x410ec4,0xfa410000},{0x410ec8,0xfa220000},{0x410ecc,0xfa060000},{0x410ed0,0xf8670000},
            {0x410f08,0xd8810000},{0x410f18,0x48a21800},{0x410f1c,0x4be40b3c},{0x410f38,0xd8420000},{0x410f3c,0x4be111ac},{0x410f40,0x4be1133c},{0x410f44,0x4bc007c3},
            {0x410f48,0x4bc631ea},{0x410f4c,0x4b07383d},{0x410f50,0x4b07f9ca},{0x410f54,0x4a6703be},{0x410f58,0x4a0003bf},{0x410f5c,0x4bc0321c},{0x410f60,0x4bc022bc},
            {0x410f64,0x4bc030bf},{0x410f68,0x4bc34108},{0x410f6c,0xf8440000},{0x410f70,0x4bc4d6af},{0x410f74,0x4bc4deeb},
            {0x410fa8,0xd8810000},{0x410fb8,0x48a21800},{0x410fbc,0x4be40b3c},{0x410fd8,0xd8420000},{0x410fdc,0x4be111ac},{0x410fe0,0x4be1133c},{0x410fe4,0x4bc007c3},
            {0x410fe8,0x4bc631ea},{0x410fec,0x4b07383d},{0x410ff0,0x4b07f9ca},{0x410ff4,0x4a6703be},{0x410ff8,0x4a0003bf},{0x410ffc,0x4bc0319c},{0x411000,0x4bc022bc},
            {0x411004,0x4bc33108},{0x411008,0xf8440000},{0x41100c,0x4bc4d6af},{0x411010,0x4bc4deeb},
            {0x411048,0xd8810000},{0x411058,0x48a21800},{0x41105c,0x4be40b3c},{0x411078,0xd8420000},{0x41107c,0x4be111ac},{0x411080,0x4be1133c},{0x411084,0x4bc022bc},
            {0x411088,0x4bc33108},{0x41108c,0xf8440000},{0x411090,0x4bc4d6af},{0x411094,0x4bc4deeb}};
        for(const auto &[pc,w]:words)write(y,pc,w);
        // Test-only oracle: one COP2 macro word through the engine's VU0 reference.
        R5900Context o{};uint32_t q=0;
        const auto oracle=[&](uint32_t w){
            namespace v=bozo::vu0;auto &vf=o.vu0_vf;auto &acc=o.vu0_acc;const unsigned op=w>>26;
            const auto ea=[&]{return o.r[(w>>21)&31].uw[0]+uint32_t(int32_t(int16_t(w&0xffff)));};
            if(op==0x36){const unsigned t=(w>>16)&31;if(t)std::memcpy(vf[t].u,x.memory.hostPointer(ea(),16),16);return;}
            if(op==0x3e){std::memcpy(x.memory.hostPointer(ea(),16),vf[(w>>16)&31].u,16);return;}
            check(op==0x12);
            if(!(w&(1u<<25))){check(((w>>21)&31)==5);const unsigned d=(w>>11)&31;if(d)std::memcpy(vf[d].u,o.r[(w>>16)&31].uw,16);return;}
            const unsigned dest=(w>>21)&15,ft=(w>>16)&31,fs=(w>>11)&31,fd=(w>>6)&31,f=w&63;
            if(f>=0x3c){const unsigned sub=((w>>6)&31)<<2|(f&3);
                if(sub<=3)v::add(&o,acc,vf[fs],v::bc(vf[ft],sub&3),dest);
                else if(sub>=8 && sub<=0xb)v::madd(&o,acc,acc,vf[fs],v::bc(vf[ft],sub&3),dest);
                else if(sub>=0x18 && sub<=0x1b)v::mul(&o,acc,vf[fs],v::bc(vf[ft],sub&3),dest);
                else if(sub==0x28)v::add(&o,acc,vf[fs],vf[ft],dest);
                else if(sub==0x30){auto d=vf[ft];v::move(d,vf[fs],dest);if(ft)vf[ft]=d;}
                else if(sub==0x3a)q=v::rsqrt(&o,vf[fs].u[(w>>21)&3],vf[ft].u[(w>>23)&3]);
                else check(sub==0x3b);
                return;}
            auto d=vf[fd];
            if(f<0x1c){const auto t=v::bc(vf[ft],f&3);
                switch(f>>2){case 0:v::add(&o,d,vf[fs],t,dest);break;case 1:v::sub(&o,d,vf[fs],t,dest);break;case 2:v::madd(&o,d,acc,vf[fs],t,dest);break;case 3:v::msub(&o,d,acc,vf[fs],t,dest);break;
                    case 4:v::max(d,vf[fs],t,dest);break;case 5:v::mini(d,vf[fs],t,dest);break;case 6:v::mul(&o,d,vf[fs],t,dest);break;default:check(false);}}
            else switch(f){case 0x1c:v::mul(&o,d,vf[fs],v::broadcast(q),dest);break;case 0x28:v::add(&o,d,vf[fs],vf[ft],dest);break;case 0x2a:v::mul(&o,d,vf[fs],vf[ft],dest);break;
                case 0x2b:v::max(d,vf[fs],vf[ft],dest);break;case 0x2c:v::sub(&o,d,vf[fs],vf[ft],dest);break;case 0x2f:v::mini(d,vf[fs],vf[ft],dest);break;default:check(false);}
            if(fd)vf[fd]=d;
        };
        R5900Context m{};
        const auto run=[&](uint32_t pc){
            std::memcpy(o.r,m.r,sizeof(m.r));std::memcpy(o.f,m.f,sizeof(m.f));oracle(read<uint32_t>(y,pc));
            check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,pc));};
        o.vu0_vf[0].u[3]=0x3f800000u;
        std::memcpy(o.vu0_vf[26].u,y.memory.hostPointer(0x3633c0,16),16);std::memcpy(o.vu0_vf[27].u,y.memory.hostPointer(0x3633e0,16),16);
        constexpr uint32_t E=0x190000,B=0x1c0000,T=0x1c8000,O=0x1d0000;const uint32_t S=frame-0x170;
        unsigned trailCases=0,points=0;
        for(unsigned seed=0;seed<72;++seed){
            uint32_t state=seed*2246822519u+5;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
            const auto value=[&](unsigned lo=105,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
            const auto vec=[&](uint32_t at){for(unsigned i=0;i<4;++i)write(y,at+4*i,value());};
            const uint32_t dt=value(118,6)&0x7fffffffu;write(y,0x3636e8,dt);vec(E+0xc0);write(y,E+0x54,value(122,6));
            write(y,E+0x14,B);write(y,E+0x68,T);for(unsigned i=0;i<4;++i)vec(E+0x80+16*i);for(unsigned i=0;i<16;++i)vec(T+16*i);
            for(unsigned i=0;i<4;++i)write(y,S+0x160+4*i,0x437f0000u);
            for(uint32_t at=B;at<B+0xb0*10;at+=16)vec(at);for(uint32_t at=O;at<O+0x30*8;at+=16)vec(at);
            std::memcpy(x.memory.flat(),y.memory.flat(),bozo::kFlatBytes);
            const auto random=[&](unsigned r,uint32_t low){m.r[r].uw[0]=low;for(unsigned i=1;i<4;++i)m.r[r].uw[i]=rnd();};
            m=R5900Context{};m.r[29].uw[0]=S;m.r[21].uw[0]=E;
            random(2,dt);run(0x4108f4);m.r[2].uw[0]=E+0xc0;run(0x4108fc);run(0x410938);m.r[2].uw[0]=S+0x160;run(0x410940);
            const unsigned mode=std::array{1u,3u,2u,5u,6u,0u}[seed%6],trail=seed%4,rows=(seed/4)%3,n=2+seed%3;
            for(unsigned k=0;k<2;++k){
                const unsigned index=seed%5+3*k;const uint32_t rec=B+index*0xb0,out=O+k*0x30*4;
                m.r[20].uw[0]=index;m.r[18].uw[0]=rec+0x10;m.r[17].uw[0]=rec+0x30;m.r[8].uw[0]=rec+0x50;m.r[22].uw[0]=rec+0x40;m.r[16].uw[0]=rec+0x20;m.r[3].uw[0]=rec+0x60;m.r[2].uw[0]=rec+0x70;
                for(uint32_t pc=0x410a28;pc<=0x410a58;pc+=8)run(pc);
                for(unsigned j=0;j<rows;++j){const unsigned t1=j+seed%5;m.r[9].uw[0]=t1;m.r[4].uw[0]=T+16*t1;run(0x410ae8);
                    const auto fraction=value(115,8)&0x7fffffffu;m.f[1]=std::bit_cast<float>(fraction);random(4,fraction);run(0x410af4);run(0x410af8);run(0x410afc);}
                for(uint32_t pc=0x410b34;pc<=0x410b74;pc+=4)run(pc);
                m.r[23].uw[0]=out;run(0x410b78);run(0x410b7c);
                const auto stores=[&](uint32_t first){for(unsigned i=0;i<5;++i)run(first+4*i);};
                if(mode==1)stores(0x410be0);else if(mode==3)stores(0x410c58);else if(mode==6)stores(0x410e20);else if(mode==0)stores(0x410ec0);
                else if(mode==2){for(uint32_t pc:{0x410ce0u,0x410ce4u,0x410ce8u,0x410cecu,0x410cf0u,0x410cf4u,0x410cf8u,0x410cfcu,0x410d00u})run(pc);m.r[2].uw[0]=S+0x150;run(0x410d0c);}
                else{m.r[2].uw[0]=E+0x80;for(uint32_t pc=0x410d7c;pc<=0x410d98;pc+=4)run(pc);stores(0x410d9c);m.r[2].uw[0]=S+0x140;run(0x410db4);}
                if(trail){
                    const uint32_t head=trail==2?0x410f08:trail==1?0x410fa8:0x411048,first=trail==2?0x410f38:trail==1?0x410fd8:0x411078,last=trail==2?0x410f74:trail==1?0x411010:0x411094;
                    m.r[19].uw[0]=n;m.r[23].uw[0]=out+n*0x30;m.r[4].uw[0]=out;run(head);random(2,read<uint32_t>(y,E+0x54));run(head+0x10);run(head+0x14);
                    for(unsigned i=1;i<n;++i){m.r[3].uw[0]=i;m.r[2].uw[0]=out+i*0x30;for(uint32_t pc=first;pc<=last;pc+=4)run(pc);++points;}
                }
            }
            // Identical records, outputs, publications and box.
            check(!std::memcmp(x.memory.hostPointer(B,0xb0*10),y.memory.hostPointer(B,0xb0*10),0xb0*10));
            check(!std::memcmp(x.memory.hostPointer(O,0x30*8),y.memory.hostPointer(O,0x30*8),0x30*8));
            check(!std::memcmp(x.memory.hostPointer(S+0x140,0x20),y.memory.hostPointer(S+0x140,0x20),0x20));
            const auto box=now.particles.bounds(frame,E);
            for(unsigned i=0;i<3;++i)check(std::bit_cast<uint32_t>(box.minimum[i])==o.vu0_vf[26].u[i] && std::bit_cast<uint32_t>(box.maximum[i])==o.vu0_vf[27].u[i]);
            trailCases+=2;
        }
        // Out of order (a main site before the loads), a wrong record address, and another word reject.
        m=R5900Context{};m.r[29].uw[0]=S;m.r[21].uw[0]=E;m.r[2].uw[0]=read<uint32_t>(y,0x3636e8);
        check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x4108f4));
        bool rejected=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x4108fc);}catch(const std::runtime_error &){rejected=true;}check(rejected);   // drift source not +c0
        m.r[2].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x4108f4));
        m.r[2].uw[0]=E+0xc0;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x4108fc));
        rejected=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x410b34);}catch(const std::runtime_error &){rejected=true;}check(rejected);
        m.r[2].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x4108f4));m.r[2].uw[0]=E+0xc0;
        check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x4108fc) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x410938));
        m.r[2].uw[0]=S+0x160;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x410940));
        m.r[20].uw[0]=1;m.r[18].uw[0]=B+0xb0+0x20;rejected=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x410a28);}catch(const std::runtime_error &){rejected=true;}check(rejected);
        write(y,0x410b34,uint32_t(0));check(!vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x410b34));
        std::printf("%u trail emitter particles (%u trail points, six modes, three trail kinds, curves) match the VU0 reference\n",trailCases,points);
        // mod003 40b990, the orbit emitter: the trail step on 0x120-byte records with an
        // orbit (radius/angles advanced before the main step, their rates after; the
        // scalar offset at sp+1a0 joins P and A), output through *(sp+160), all modes,
        // trail kinds and curves, against the same VU0 reference.
        {const std::pair<uint32_t,uint32_t> orbit[]={
            {0x411218,0x48a22800},{0x411220,0xd8540000},{0x41125c,0x4be00798},{0x411264,0xd85d0000},{0x411338,0xda410000},{0x411350,0xd8490000},{0x411358,0xd84a0000},{0x411360,0xdaeb0000},
            {0x411368,0xdbcd0000},{0x411374,0x4bc04abc},{0x411378,0x4bc55a48},{0x41137c,0x4bc052bc},{0x411380,0x4bc56a88},{0x411388,0xf8490000},{0x411390,0xf84a0000},{0x411424,0xda220000},
            {0x41142c,0xd9040000},{0x41143c,0xd8430000},{0x411444,0xda060000},{0x41144c,0xd8670000},{0x411454,0xd8480000},{0x41145c,0xd84f0000},{0x411464,0xd84c0000},{0x41146c,0xd84e0000},
            {0x411470,0xdaeb0000},{0x411474,0xdbcd0000},{0x411500,0xd8900000},{0x41150c,0x48a48800},{0x411510,0x4bc00abc},{0x411514,0x4bd18048},{0x41154c,0x4bc00abc},{0x411550,0x4bc078bf},
            {0x411554,0x4bc0a0bf},{0x411558,0x4bc51048},{0x41155c,0x4bfe32bc},{0x411560,0x4be53988},{0x411564,0x4bc022bc},{0x411568,0x4bc078bf},{0x41156c,0x4bc51108},{0x411570,0x4bc012bc},
            {0x411574,0x4bc51888},{0x411578,0x4a251084},{0x41157c,0x4be03190},{0x411580,0x4a252100},{0x411584,0x4be039bf},{0x411588,0x4be541c8},{0x41158c,0x4bc1d6af},{0x411590,0x4bfd3194},
            {0x411594,0x4bc1deeb},{0x411598,0x4bc05abc},{0x41159c,0x4bc562c8},{0x4115a0,0x4bc06abc},{0x4115a4,0x4bc57348},{0x4115ac,0xf8810000},{0x4115b4,0xf8860010},{0x411620,0xf9040000},
            {0x411624,0xfa410000},{0x411628,0xfa220000},{0x41162c,0xfa060000},{0x411630,0xf8670000},{0x411634,0xfaeb0000},{0x411638,0xfbcd0000},{0x4116a8,0xf9040000},{0x4116ac,0xfa410000},
            {0x4116b0,0xfa220000},{0x4116b4,0xfa060000},{0x4116b8,0xf8670000},{0x4116bc,0xfaeb0000},{0x4116c0,0xfbcd0000},{0x411738,0x4bc007c3},{0x41173c,0xf9040000},{0x411740,0x4bc4212a},
            {0x411744,0xfa410000},{0x411748,0xfa220000},{0x41174c,0xfa060000},{0x411750,0xf8670000},{0x411754,0xfaeb0000},{0x411758,0xfbcd0000},{0x41175c,0x4b04203d},{0x411760,0x4b04f90a},
            {0x41176c,0xf8440000},{0x4117e0,0xfaeb0000},{0x4117e4,0xfbcd0000},{0x4117ec,0xd8480000},{0x4117f0,0xd8490010},{0x4117f4,0xd84a0020},{0x4117f8,0xd84b0030},{0x4117fc,0x4be141bc},
            {0x411800,0x4be148bd},{0x411804,0x4be150be},{0x411808,0x4be05c8b},{0x41180c,0xf9040000},{0x411810,0xfa410000},{0x411814,0xfa220000},{0x411818,0xfa060000},{0x41181c,0xf8670000},
            {0x411824,0xf8520000},{0x411898,0xf9040000},{0x41189c,0xfa410000},{0x4118a0,0xfa220000},{0x4118a4,0xfa060000},{0x4118a8,0xf8670000},{0x4118ac,0xfaeb0000},{0x4118b0,0xfbcd0000},
            {0x411948,0xf9040000},{0x41194c,0xfa410000},{0x411950,0xfa220000},{0x411954,0xfa060000},{0x411958,0xf8670000},{0x41195c,0xfaeb0000},{0x411960,0xfbcd0000},{0x41199c,0xd8810000},
            {0x4119ac,0x48a21800},{0x4119b0,0x4be40b3c},{0x4119d0,0xd8420000},{0x4119d4,0x4be111ac},{0x4119d8,0x4be1133c},{0x4119dc,0x4bc007c3},{0x4119e0,0x4bc631ea},{0x4119e4,0x4b07383d},
            {0x4119e8,0x4b07f9ca},{0x4119ec,0x4a6703be},{0x4119f0,0x4a0003bf},{0x4119f4,0x4bc0321c},{0x4119f8,0x4bc022bc},{0x4119fc,0x4bc030bf},{0x411a00,0x4bc34108},{0x411a04,0xf8440000},
            {0x411a08,0x4bc4d6af},{0x411a0c,0x4bc4deeb},{0x411a44,0xd8810000},{0x411a54,0x48a21800},{0x411a58,0x4be40b3c},{0x411a78,0xd8420000},{0x411a7c,0x4be111ac},{0x411a80,0x4be1133c},
            {0x411a84,0x4bc007c3},{0x411a88,0x4bc631ea},{0x411a8c,0x4b07383d},{0x411a90,0x4b07f9ca},{0x411a94,0x4a6703be},{0x411a98,0x4a0003bf},{0x411a9c,0x4bc0319c},{0x411aa0,0x4bc022bc},
            {0x411aa4,0x4bc33108},{0x411aa8,0xf8440000},{0x411aac,0x4bc4d6af},{0x411ab0,0x4bc4deeb},{0x411aec,0xd8810000},{0x411afc,0x48a21800},{0x411b00,0x4be40b3c},{0x411b20,0xd8420000},
            {0x411b24,0x4be111ac},{0x411b28,0x4be1133c},{0x411b2c,0x4bc022bc},{0x411b30,0x4bc33108},{0x411b34,0xf8440000},{0x411b38,0x4bc4d6af},{0x411b3c,0x4bc4deeb}};
        for(const auto &[pc,w]:orbit)write(y,pc,w);
        const uint32_t S2=frame-0x1e0;unsigned orbitCases=0,orbitPoints=0;
        const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};
        for(unsigned seed=0;seed<72;++seed){
            uint32_t state=seed*2654435761u+11;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
            const auto value=[&](unsigned lo=105,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
            const auto vec=[&](uint32_t at){for(unsigned i=0;i<4;++i)write(y,at+4*i,value());};
            const uint32_t dt=value(118,6)&0x7fffffffu;write(y,0x3636e8,dt);vec(E+0xc0);write(y,E+0x54,value(122,6));
            write(y,E+0x14,B);write(y,E+0x68,T);for(unsigned i=0;i<4;++i)vec(E+0x80+16*i);for(unsigned i=0;i<16;++i)vec(T+16*i);
            for(unsigned i=0;i<4;++i)write(y,S2+0x1d0+4*i,0x437f0000u);
            for(uint32_t at=B;at<B+0x120*10;at+=16)vec(at);for(uint32_t at=O;at<O+0x30*8;at+=16)vec(at);
            std::memcpy(x.memory.flat(),y.memory.flat(),bozo::kFlatBytes);
            const auto random=[&](unsigned r,uint32_t low){m.r[r].uw[0]=low;for(unsigned i=1;i<4;++i)m.r[r].uw[i]=rnd();};
            m=R5900Context{};m.r[29].uw[0]=S2;m.r[21].uw[0]=E;
            random(2,dt);run(0x411218);m.r[2].uw[0]=E+0xc0;run(0x411220);run(0x41125c);m.r[2].uw[0]=S2+0x1d0;run(0x411264);
            const unsigned mode=std::array{1u,3u,2u,5u,6u,0u}[seed%6],trail=seed%4,rows=(seed/4)%3,n=2+seed%3;
            for(unsigned k=0;k<2;++k){
                const unsigned index=seed%5+3*k;const uint32_t rec=B+index*0x120,out=O+k*0x30*4;
                m.r[20].uw[0]=index;m.r[18].uw[0]=rec+0x10;run(0x411338);
                m.r[2].uw[0]=rec+0xb0;run(0x411350);m.r[2].uw[0]=rec+0x80;run(0x411358);m.r[23].uw[0]=rec+0xc0;run(0x411360);m.r[30].uw[0]=rec+0x90;run(0x411368);
                for(uint32_t pc=0x411374;pc<=0x411380;pc+=4)run(pc);m.r[2].uw[0]=rec+0xb0;run(0x411388);m.r[2].uw[0]=rec+0x80;run(0x411390);
                for(unsigned i=0;i<4;++i)both(S2+0x1a0+4*i,value());   // the scalar orbit offset
                m.r[17].uw[0]=rec+0x30;run(0x411424);m.r[8].uw[0]=rec+0x50;run(0x41142c);m.r[2].uw[0]=rec+0x40;run(0x41143c);m.r[16].uw[0]=rec+0x20;run(0x411444);
                m.r[3].uw[0]=rec+0x60;run(0x41144c);m.r[2].uw[0]=rec+0x70;run(0x411454);m.r[2].uw[0]=S2+0x1a0;run(0x41145c);m.r[2].uw[0]=rec+0xd0;run(0x411464);
                m.r[2].uw[0]=rec+0xa0;run(0x41146c);run(0x411470);run(0x411474);
                for(unsigned j=0;j<rows;++j){const unsigned a3=j+seed%5;m.r[7].uw[0]=a3;m.r[4].uw[0]=T+16*a3;run(0x411500);
                    const auto fraction=value(115,8)&0x7fffffffu;m.f[1]=std::bit_cast<float>(fraction);random(4,fraction);run(0x41150c);run(0x411510);run(0x411514);}
                for(uint32_t pc=0x41154c;pc<=0x4115a4;pc+=4)run(pc);
                both(S2+0x160,out);m.r[4].uw[0]=out;run(0x4115ac);run(0x4115b4);both(S2+0x160,out+n*0x30);
                const auto stores=[&](uint32_t first){for(unsigned i=0;i<7;++i)run(first+4*i);};
                if(mode==1)stores(0x411620);else if(mode==3)stores(0x4116a8);else if(mode==6)stores(0x411898);else if(mode==0)stores(0x411948);
                else if(mode==2){for(uint32_t pc=0x411738;pc<=0x411760;pc+=4)run(pc);m.r[2].uw[0]=S2+0x190;run(0x41176c);}
                else{run(0x4117e0);run(0x4117e4);m.r[2].uw[0]=E+0x80;for(uint32_t pc=0x4117ec;pc<=0x41181c;pc+=4)run(pc);m.r[2].uw[0]=S2+0x180;run(0x411824);}
                if(trail){
                    const uint32_t head=trail==2?0x41199c:trail==1?0x411a44:0x411aec,first=trail==2?0x4119d0:trail==1?0x411a78:0x411b20,last=trail==2?0x411a0c:trail==1?0x411ab0:0x411b3c;
                    m.r[22].uw[0]=n;m.r[4].uw[0]=out;run(head);random(2,read<uint32_t>(y,E+0x54));run(head+0x10);run(head+0x14);
                    for(unsigned i=1;i<n;++i){m.r[3].uw[0]=i;m.r[2].uw[0]=out+i*0x30;for(uint32_t pc=first;pc<=last;pc+=4)run(pc);++orbitPoints;}
                }
            }
            check(!std::memcmp(x.memory.hostPointer(B,0x120*10),y.memory.hostPointer(B,0x120*10),0x120*10));
            check(!std::memcmp(x.memory.hostPointer(O,0x30*8),y.memory.hostPointer(O,0x30*8),0x30*8));
            check(!std::memcmp(x.memory.hostPointer(S2+0x180,0x20),y.memory.hostPointer(S2+0x180,0x20),0x20));
            const auto box=now.particles.bounds(frame,E);
            for(unsigned i=0;i<3;++i)check(std::bit_cast<uint32_t>(box.minimum[i])==o.vu0_vf[26].u[i] && std::bit_cast<uint32_t>(box.maximum[i])==o.vu0_vf[27].u[i]);
            orbitCases+=2;
        }
        // The orbit step must follow the position load; a store to the wrong record field rejects.
        m=R5900Context{};m.r[29].uw[0]=S2;m.r[21].uw[0]=E;m.r[2].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x411218));
        m.r[2].uw[0]=E+0xc0;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x411220) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x41125c));
        m.r[2].uw[0]=S2+0x1d0;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x411264));
        m.r[2].uw[0]=B+0xb0;bool refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x411350);}catch(const std::runtime_error &){refused=true;}check(refused);
        m.r[2].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x411218));
        m.r[2].uw[0]=S2+0x160;refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x411220);}catch(const std::runtime_error &){refused=true;}check(refused);   // drift not +c0
        std::printf("%u orbit emitter particles (%u trail points, six modes, three trail kinds, curves) match the VU0 reference\n",orbitCases,orbitPoints);}
        // mod001 2451d0 + 2439f0, the general emitter (class 154810): prepare's constant registers,
        // then per particle of 0x170 bytes the end-condition ops (|A|^2, row transforms with the
        // dt/drift reloads), offset, jitter, loads, parent push, curves, the main step, output,
        // collision, stores and the three trail kinds (kind 2's last direction becomes the next
        // particle's drift), against the same VU0 reference.
        {const std::pair<uint32_t,uint32_t> program[]={
            {0x2446e4,0xd8440000},{0x2446e8,0x4bc007c3},{0x2446ec,0x4bc4206a},{0x2446f0,0x4b01083d},{0x2446f4,0x4b01f84a},{0x2446fc,0xf8410000},{0x2447d8,0xda050000},{0x2447dc,0xd8610000},
            {0x2447e0,0xd8620010},{0x2447e4,0xd8630020},{0x2447e8,0xd8640030},{0x2447ec,0x4be509bc},{0x2447f0,0x4be510bd},{0x2447f4,0x4be518be},{0x2447f8,0x4be0214b},{0x2447fc,0xf8450000},
            {0x244840,0x48a22800},{0x24484c,0xd8480000},{0x244858,0xda050000},{0x24485c,0xd8610000},{0x244860,0xd8620010},{0x244864,0xd8630020},{0x244868,0xd8640030},{0x24486c,0x4be509bc},
            {0x244870,0x4be510bd},{0x244874,0x4be518be},{0x244878,0x4be0214b},{0x24487c,0xf8450000},{0x2448a8,0x48a22800},{0x2448b4,0xd8480000},{0x244a50,0x4bcf033c},{0x244b58,0xd8500000},
            {0x244be0,0x4be00418},{0x244be8,0xda010000},{0x244bec,0xdbc20000},{0x244bf4,0xd8430000},{0x244bfc,0xd8440000},{0x244c04,0xd8460000},{0x244c0c,0xdac70000},{0x244c14,0xdab40000},
            {0x244c44,0xd8510000},{0x244cd0,0xd8550000},{0x244cdc,0x48a2b000},{0x244ce0,0x4bc00abc},{0x244ce4,0x4bd6a848},{0x244d1c,0x4bc00abc},{0x244d20,0x4bc078bf},{0x244d24,0x4bc040bf},
            {0x244d28,0x4bc51048},{0x244d2c,0x4bfe32bc},{0x244d30,0x4be080bf},{0x244d34,0x4be53988},{0x244d38,0x4bc01abc},{0x244d3c,0x4bc590c8},{0x244d40,0x4bc022bc},{0x244d44,0x4bc078bf},
            {0x244d48,0x4bc51108},{0x244d4c,0x4bc012bc},{0x244d50,0x4bc588bc},{0x244d54,0x4bc51888},{0x244d58,0x4a251084},{0x244d5c,0x4be03190},{0x244d60,0x4a252100},{0x244d64,0x4be039bf},
            {0x244d68,0x4be5a1c8},{0x244d6c,0x4bc1d6af},{0x244d70,0x4bfd3194},{0x244d74,0x4bc1deeb},{0x244d7c,0xfae10000},{0x244d8c,0xfbc20000},{0x244dcc,0xd84b0000},{0x244dd4,0xd8410000},
            {0x244de0,0x4bcb10a8},{0x244de8,0xfae60010},{0x244df0,0xf8440000},{0x244df4,0xfa010000},{0x244df8,0xfbc20000},{0x244e00,0xf8430000},{0x244e08,0xf8460000},{0x244e0c,0xfac70000},
            {0x244e68,0xd8810000},{0x244e78,0x48a21800},{0x244e7c,0x4be40b3c},{0x244e98,0xd8420000},{0x244e9c,0x4be111ac},{0x244ea0,0x4be1133c},{0x244ea4,0x4bc007c3},{0x244ea8,0x4bc631ea},
            {0x244eac,0x4b07383d},{0x244eb0,0x4b07f9ca},{0x244eb4,0x4a6703be},{0x244eb8,0x4a0003bf},{0x244ebc,0x4bc0321c},{0x244ec0,0x4bc022bc},{0x244ec4,0x4bc030bf},{0x244ec8,0x4bc34108},
            {0x244ecc,0xf8440000},{0x244ed0,0x4bc4d6af},{0x244ed4,0x4bc4deeb},{0x244f08,0xd8810000},{0x244f18,0x48a21800},{0x244f1c,0x4be40b3c},{0x244f38,0xd8420000},{0x244f3c,0x4be111ac},
            {0x244f40,0x4be1133c},{0x244f44,0x4bc007c3},{0x244f48,0x4bc631ea},{0x244f4c,0x4b07383d},{0x244f50,0x4b07f9ca},{0x244f54,0x4a6703be},{0x244f58,0x4a0003bf},{0x244f5c,0x4bc0319c},
            {0x244f60,0x4bc022bc},{0x244f64,0x4bc33108},{0x244f68,0xf8440000},{0x244f6c,0x4bc4d6af},{0x244f70,0x4bc4deeb},{0x244fac,0xd8810000},{0x244fbc,0x48a21800},{0x244fc0,0x4be40b3c},
            {0x244fe0,0xd8420000},{0x244fe4,0x4be111ac},{0x244fe8,0x4be1133c},{0x244fec,0x4bc022bc},{0x244ff0,0x4bc33108},{0x244ff4,0xf8440000},{0x244ff8,0x4bc4d6af},{0x244ffc,0x4bc4deeb},
            {0x245140,0xd8720000},{0x245148,0x4bd2033c},{0x245150,0x4bd1033c},{0x245164,0x48a32800},{0x24516c,0xd8680000},{0x2451a8,0x4be00798},{0x2451b0,0xd87d0000}
        };
        const uint32_t P0=frame-0x40,S3=frame-0x270,PARENT=0x1e0000;unsigned programCases=0,programPoints=0;
        const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};
        // Pass 1: mod003's copy for the field classes 162330 / 163fa0 (prepare 40e990, step 40d1b0), every site 1c97c0
        // higher, with the same 0x170-byte records. Pass 0 last, so the refusals below run against mod001's words.
        for(const uint32_t D:{0x1cf090u,0u}){
        const auto go=[&](uint32_t pc){run(pc+D);};
        for(const auto &[pc,w]:program){write(y,pc+D,w);write(x,pc+D,w);}
            for(unsigned seed=0;seed<96;++seed){
                uint32_t state=seed*2246822519u+29;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
                const auto value=[&](unsigned lo=105,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
                const auto vec=[&](uint32_t at){for(unsigned i=0;i<4;++i)both(at+4*i,value());};
                const uint32_t dt=value(118,6)&0x7fffffffu;both(0x3636e8,dt);vec(E+0xc0);both(E+0x54,value(122,6));
                both(E+0x14,B);both(E+0x68,T);both(E+0xf8,seed&1?PARENT:0);vec(PARENT+0x10);
                for(unsigned i=0;i<4;++i)vec(E+0x80+16*i);for(unsigned i=0;i<16;++i)vec(T+16*i);
                for(uint32_t at=B;at<B+0x170*10;at+=16)vec(at);for(uint32_t at=O;at<O+0x30*8;at+=16)vec(at);
                const auto random=[&](unsigned r,uint32_t low){m.r[r].uw[0]=low;for(unsigned i=1;i<4;++i)m.r[r].uw[i]=rnd();};
                m=R5900Context{};m.r[29].uw[0]=P0;m.r[16].uw[0]=E;
                if(seed&1){m.r[3].uw[0]=PARENT+0x10;go(0x245140);}else go(0x245148);
                go(0x245150);random(3,dt);go(0x245164);m.r[3].uw[0]=E+0xc0;go(0x24516c);go(0x2451a8);
                for(unsigned i=0;i<4;++i)both(P0+0x30+4*i,0x437f0000u);m.r[3].uw[0]=P0+0x30;go(0x2451b0);
                m=R5900Context{};m.r[29].uw[0]=S3;m.r[20].uw[0]=E;
                const unsigned trail=seed%4,rows=(seed/4)%3,n=2+seed%3;
                for(unsigned k=0;k<2;++k){
                    const unsigned index=seed%5+3*k,ops=(seed/2+k)%4;const uint32_t rec=B+index*0x170,out=O+k*0x30*4;
                    m.r[19].uw[0]=index;m.r[17].uw[0]=rec;m.r[16].uw[0]=rec+0x10;m.r[30].uw[0]=rec+0x30;
                    if(ops==1){m.r[2].uw[0]=rec+0x50;for(uint32_t pc=0x2446e4;pc<=0x2446f4;pc+=4)go(pc);m.r[2].uw[0]=S3+0x210;go(0x2446fc);}
                    if(ops==2 || ops==3){const uint32_t base=ops==2?0x2447d8:0x244858,store=ops==2?0x200:0x1f0,reload=ops==2?0x244840:0x2448a8;
                        m.r[3].uw[0]=E+0x80;for(uint32_t pc=base;pc<base+0x24;pc+=4)go(pc);m.r[2].uw[0]=S3+store;go(base+0x24);
                        random(2,dt);go(reload);m.r[2].uw[0]=E+0xc0;go(reload+0xc);}
                    go(0x244a50);
                    if(seed%3==0){vec(S3+0x1e0);m.r[2].uw[0]=S3+0x1e0;go(0x244b58);}else go(0x244be0);
                    go(0x244be8);go(0x244bec);m.r[2].uw[0]=rec+0x40;go(0x244bf4);m.r[2].uw[0]=rec+0x50;go(0x244bfc);m.r[2].uw[0]=rec+0x20;go(0x244c04);
                    m.r[22].uw[0]=rec+0x60;go(0x244c0c);m.r[21].uw[0]=rec+0x70;go(0x244c14);
                    if(seed&2){vec(S3+0x260);m.r[2].uw[0]=S3+0x260;go(0x244c44);}
                    for(unsigned j=0;j<rows;++j){const unsigned a1=j+seed%5;m.r[5].uw[0]=a1;m.r[2].uw[0]=T+16*a1;go(0x244cd0);
                        const auto fraction=value(115,8)&0x7fffffffu;m.f[1]=std::bit_cast<float>(fraction);random(2,fraction);go(0x244cdc);go(0x244ce0);go(0x244ce4);}
                    for(uint32_t pc=0x244d1c;pc<=0x244d74;pc+=4)go(pc);
                    m.r[23].uw[0]=out;go(0x244d7c);
                    if(seed%4==3 || (seed%7==2 && k)){go(0x244d8c);vec(S3+0x260);vec(S3+0x250);m.r[2].uw[0]=S3+0x260;go(0x244dcc);m.r[2].uw[0]=S3+0x250;go(0x244dd4);go(0x244de0);}
                    go(0x244de8);m.r[2].uw[0]=rec+0x50;go(0x244df0);go(0x244df4);go(0x244df8);m.r[2].uw[0]=rec+0x40;go(0x244e00);m.r[2].uw[0]=rec+0x20;go(0x244e08);go(0x244e0c);
                    if(trail){
                        const uint32_t head=trail==2?0x244e68:trail==1?0x244f08:0x244fac,first=trail==2?0x244e98:trail==1?0x244f38:0x244fe0,last=trail==2?0x244ed4:trail==1?0x244f70:0x244ffc;
                        m.r[4].uw[0]=out;go(head);random(2,read<uint32_t>(y,E+0x54));go(head+0x10);go(head+0x14);
                        for(unsigned i=1;i<n;++i){m.r[3].uw[0]=i;m.r[2].uw[0]=out+i*0x30;for(uint32_t pc=first;pc<=last;pc+=4)go(pc);++programPoints;}
                    }
                }
                check(!std::memcmp(x.memory.hostPointer(B,0x170*10),y.memory.hostPointer(B,0x170*10),0x170*10));
                check(!std::memcmp(x.memory.hostPointer(O,0x30*8),y.memory.hostPointer(O,0x30*8),0x30*8));
                check(!std::memcmp(x.memory.hostPointer(S3+0x1f0,0x20),y.memory.hostPointer(S3+0x1f0,0x20),0x20));
                check(!std::memcmp(x.memory.hostPointer(S3+0x210,12),y.memory.hostPointer(S3+0x210,12),12));   // .w of the |A|^2 store is never read
                const auto box=now.particles.bounds(frame,E);
                for(unsigned i=0;i<3;++i)check(std::bit_cast<uint32_t>(box.minimum[i])==o.vu0_vf[26].u[i] && std::bit_cast<uint32_t>(box.maximum[i])==o.vu0_vf[27].u[i]);
                programCases+=2;
            }
        }
        // A main site before the loads, a step without its prepare frame, a wrong record and another word reject.
        m=R5900Context{};m.r[29].uw[0]=S3;m.r[20].uw[0]=E;
        bool refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x244d1c);}catch(const std::runtime_error &){refused=true;}check(refused);
        refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x244a50);}catch(const std::runtime_error &){refused=true;}check(refused);   // state reset: no prepare
        m.r[29].uw[0]=P0;m.r[16].uw[0]=E;both(E+0xf8,0);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x245148) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x245150));
        m.r[3].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x245164));m.r[3].uw[0]=E+0xc0;
        check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x24516c) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2451a8));m.r[3].uw[0]=P0+0x30;
        check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2451b0));
        m.r[29].uw[0]=S3;m.r[20].uw[0]=E;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x244a50) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x244be0));
        m.r[19].uw[0]=2;m.r[17].uw[0]=B+0x170;m.r[16].uw[0]=B+0x180;refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x244be8);}catch(const std::runtime_error &){refused=true;}check(refused);
        write(y,0x244d1c,uint32_t(0));check(!vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x244d1c));
        // The same emitter compiled again for class 1585f0 (battle 0x1c): prepare 297970 (sites 527a0 higher), step 2961a0 (527a8 higher).
        for(const auto &[pc,w]:{std::pair{0x2978e8u,0x4bd2033cu},{0x2978f0u,0x4bd1033cu},{0x297904u,0x48a32800u},{0x29790cu,0xd8680000u},{0x297948u,0x4be00798u},
                {0x297950u,0xd87d0000u},{0x2971f8u,0x4bcf033cu},{0x297388u,0x4be00418u}})write(y,pc,w);
        m=R5900Context{};m.r[29].uw[0]=P0;m.r[16].uw[0]=E;both(E+0xf8,0);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2978e8) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2978f0));
        m.r[3].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x297904));m.r[3].uw[0]=E+0xc0;
        check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x29790c) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x297948));m.r[3].uw[0]=P0+0x30;
        check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x297950));
        m.r[29].uw[0]=S3;m.r[20].uw[0]=E;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2971f8) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x297388));
        // The copy's records are 0x140 bytes (2962fc: (5i)64), not 0x170: its first particle load (297490) takes record 2 there.
        write(y,0x297390,0xda010000u);m.r[19].uw[0]=2;m.r[17].uw[0]=read<uint32_t>(y,E+0x14)+2*0x140;m.r[16].uw[0]=m.r[17].uw[0]+0x10;
        check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x297390));
        write(y,0x2971f8,uint32_t(0));check(!vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2971f8));
        std::printf("%u general emitter particles (both copies, %u trail points, end conditions, jitter, push, curves, collision, three trail kinds) match the VU0 reference\n",programCases,programPoints);}
        // mod001 29eb48, height-grid normals: the pipelined loop (LQC2 vf1 = sp+80, VCALLMS 0x9b0, SQC2 vf3 one point
        // behind) against the main image's 0x9b0 transcribed through the VU0 reference (mul, adday.x, maddz.x with vf31 = 1,
        // rsqrt, mulq; vf3.w = vf0.w).
        {for(const auto &[pc,w]:{std::pair{0x29eca4u,0x4bc007c3u},{0x29ed10u,0xd8810000u},{0x29ed18u,0x4a004db8u},{0x29ed84u,0x48c00001u},{0x29ed88u,0xd8410000u},
                {0x29ed8cu,0x48490001u},{0x29ed90u,0xf8e30000u},{0x29ed98u,0x4a004db8u},{0x29edc0u,0x48490001u},{0x29edc4u,0xf8e30000u}})write(y,pc,w);
         namespace v=bozo::vu0;constexpr uint32_t SPn=0x1b8000,OUT=0x1b9000;unsigned normals=0;
         const auto call=[&](uint32_t pc){check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,pc));};
         for(unsigned seed=0;seed<40;++seed){
            uint32_t state=seed*2246822519u+7;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
            const auto uni=[&](float lo,float hi){return lo+(hi-lo)*float(rnd()%100000)/100000.f;};
            const unsigned n=2+seed%6;std::vector<std::array<float,4>> g(n);for(auto &e:g)e={uni(-3,3),-uni(0.2f,4),uni(-3,3),uni(-9,9)};
            m=R5900Context{};m.r[29].uw[0]=SPn;m.r[4].uw[0]=SPn+0x80;m.r[2].uw[0]=SPn+0x80;call(0x29eca4);
            for(unsigned k=0;k<n;++k){std::memcpy(y.memory.hostPointer(SPn+0x80,16),g[k].data(),16);
                if(!k){call(0x29ed10);call(0x29ed18);continue;}
                call(0x29ed84);call(0x29ed88);m.r[9].ud[0]=77;call(0x29ed8c);check(m.r[9].ud[0]==0);m.r[7].uw[0]=OUT+16*(k-1);call(0x29ed90);call(0x29ed98);}
            m.r[7].uw[0]=OUT+16*(n-1);call(0x29edc0);call(0x29edc4);
            R5900Context o{};
            for(unsigned k=0;k<n;++k){v::Vec v1,v2,v3,one;std::memcpy(v1.u,g[k].data(),16);for(unsigned i=0;i<3;++i)one.u[i]=0x3f800000u;one.u[3]=0;
                v2=v1;v::mul(&o,v2,v1,v1,0xe);v3=v1;v3.u[3]=0x3f800000u;v::Vec acc{};v::add(&o,acc,v2,v::bc(v2,1),0x8);v::madd(&o,v2,acc,one,v::bc(v2,2),0x8);
                const uint32_t q=v::rsqrt(&o,0x3f800000u,v2.u[0]);v::mul(&o,v3,v3,v::broadcast(q),0xe);
                if(std::memcmp(v3.u,y.memory.hostPointer(OUT+16*k,16),16)){for(unsigned i=0;i<4;++i)std::fprintf(stderr,"normal %u.%u ref %08x native %08x\n",k,i,v3.u[i],read<uint32_t>(y,OUT+16*k+4*i));check(false);}
                ++normals;}
         }
         std::printf("%u height-grid normals match the VU0 reference (0x9b0, pipelined)\n",normals);}
        // mod003 3cb370, sprite-particle motion: each of the four blocks through the VU0 reference (QMTC2 dt, LQC2 p / v, ADDA,
        // MADDx, two SQC2) and the native handler; both destinations compared whole (w is p.w).
        {const struct {uint32_t pc,word;} words[]={{0x3d0c20,0x48a31800},{0x3d0e1c,0x48b11800},
                {0x3d0c94,0xda010000},{0x3d0c98,0xd8620000},{0x3d0cb8,0x4bc00abc},{0x3d0cbc,0x4bc31048},{0x3d0cc8,0xf8610000},{0x3d0ccc,0xfa010000},
                {0x3d0d7c,0xd8610000},{0x3d0d80,0xd9220000},{0x3d0da0,0x4bc00abc},{0x3d0da4,0x4bc31048},{0x3d0db0,0xf9210000},{0x3d0db4,0xf8610000},
                {0x3d0eb8,0xda610000},{0x3d0ec0,0xdaa20000},{0x3d0fc4,0x4bc00abc},{0x3d0fc8,0x4bc31048},{0x3d0fd4,0xfa410000},{0x3d0fdc,0xfa610000},
                {0x3d10b4,0xda610000},{0x3d10b8,0xda020000},{0x3d11cc,0x4bc00abc},{0x3d11d0,0x4bc31048},{0x3d11dc,0xfa010000},{0x3d11e4,0xfa610000},
                {0x367720,0x48a31800},{0x3678fc,0x48b11800},
                {0x36778c,0xda010000},{0x367790,0xd8620000},{0x3677a8,0x4bc00abc},{0x3677ac,0x4bc31048},{0x3677b8,0xf8610000},{0x3677bc,0xfa010000},
                {0x367864,0xd8610000},{0x367868,0xd9220000},{0x367880,0x4bc00abc},{0x367884,0x4bc31048},{0x367890,0xf9210000},{0x367894,0xf8610000},
                {0x367990,0xda610000},{0x367998,0xdaa20000},{0x367a94,0x4bc00abc},{0x367a98,0x4bc31048},{0x367aa4,0xfa410000},{0x367aac,0xfa610000},
                {0x367b7c,0xda610000},{0x367b80,0xda020000},{0x367c8c,0x4bc00abc},{0x367c90,0x4bc31048},{0x367c9c,0xfa010000},{0x367ca4,0xfa610000},
                {0x524100,0x48a31800},{0x524328,0x48b01800},
                {0x52417c,0xd9410000},{0x524180,0xd8620000},{0x5241a8,0x4bc00abc},{0x5241ac,0x4bc31048},{0x5241b8,0xf8610000},{0x5241bc,0xf9410000},
                {0x52426c,0xd8610000},{0x524270,0xd9220000},{0x52429c,0x4bc00abc},{0x5242a0,0x4bc31048},{0x5242ac,0xf9210000},{0x5242b0,0xf8610000},
                {0x5243d8,0xdac10000},{0x5243e0,0xda020000},{0x52453c,0x4bc00abc},{0x524540,0x4bc31048},{0x52454c,0xfa010000},{0x524554,0xfac10000},
                {0x524628,0xdaa10000},{0x52462c,0xda020000},{0x52479c,0x4bc00abc},{0x5247a0,0x4bc31048},{0x5247ac,0xfa010000},{0x5247b4,0xfaa10000}};
         for(const auto &w:words){write(y,w.pc,w.word);write(x,w.pc,w.word);}
         constexpr uint32_t REC=0x1a8000,OUTP=0x1a9000;unsigned moves=0;
         const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};
         // block: load pcs (p reg, v reg), adda, maddx, two stores (reg each)
         struct Block{uint32_t p1,p2,a,mx,s1,s2;unsigned r1,r2,rs1,rs2;};
         const Block blocks[]={{0x3d0c94,0x3d0c98,0x3d0cb8,0x3d0cbc,0x3d0cc8,0x3d0ccc,16,3,3,16},{0x3d0d7c,0x3d0d80,0x3d0da0,0x3d0da4,0x3d0db0,0x3d0db4,3,9,9,3},
                               {0x3d0eb8,0x3d0ec0,0x3d0fc4,0x3d0fc8,0x3d0fd4,0x3d0fdc,19,21,18,19},{0x3d10b4,0x3d10b8,0x3d11cc,0x3d11d0,0x3d11dc,0x3d11e4,19,16,16,19},
                               {0x36778c,0x367790,0x3677a8,0x3677ac,0x3677b8,0x3677bc,16,3,3,16},{0x367864,0x367868,0x367880,0x367884,0x367890,0x367894,3,9,9,3},
                               {0x367990,0x367998,0x367a94,0x367a98,0x367aa4,0x367aac,19,21,18,19},{0x367b7c,0x367b80,0x367c8c,0x367c90,0x367c9c,0x367ca4,19,16,16,19},
                               {0x52417c,0x524180,0x5241a8,0x5241ac,0x5241b8,0x5241bc,10,3,3,10},{0x52426c,0x524270,0x52429c,0x5242a0,0x5242ac,0x5242b0,3,9,9,3},
                               {0x5243d8,0x5243e0,0x52453c,0x524540,0x52454c,0x524554,22,16,16,22},{0x524628,0x52462c,0x52479c,0x5247a0,0x5247ac,0x5247b4,21,16,16,21}};
         for(unsigned seed=0;seed<96;++seed){
            uint32_t state=seed*2654435761u+3;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
            const auto value=[&](unsigned lo=100,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
            m=R5900Context{};const uint32_t dt=value(118,6)&0x7fffffffu;
            const bool second=seed&1;const unsigned copy=(seed>>1)%3;const unsigned dtReg=copy==2?(second?16:3):(second?17:3);
            m.r[dtReg].uw[0]=dt;for(unsigned i=1;i<4;++i)m.r[dtReg].uw[i]=rnd();
            run(copy==2?(second?0x524328:0x524100):copy?(second?0x3678fc:0x367720):(second?0x3d0e1c:0x3d0c20));
            for(unsigned k=0;k<3;++k){const auto &b=blocks[(seed+k)%4+4*copy];
                for(unsigned i=0;i<4;++i){both(REC+4*i,value());both(REC+0x10+4*i,value());}
                const uint32_t pAt=REC,vAt=REC+0x10,o1=OUTP+0x40*k,o2=OUTP+0x40*k+0x20;
                // the two loads may share a register (p reg then v reg)
                m.r[b.r1].uw[0]=pAt;run(b.p1);m.r[b.r2].uw[0]=vAt;run(b.p2);run(b.a);run(b.mx);
                m.r[b.rs1].uw[0]=o1;run(b.s1);m.r[b.rs2].uw[0]=o2;run(b.s2);
                check(!std::memcmp(x.memory.hostPointer(o1,16),y.memory.hostPointer(o1,16),16) && !std::memcmp(x.memory.hostPointer(o2,16),y.memory.hostPointer(o2,16),16));++moves;}
         }
         std::printf("%u sprite-particle moves (three copies, four blocks, both steps) match the VU0 reference\n",moves);}
        // mod003 35f4f8 + 410da0: eight points in place through the row matrix loaded at 35f4f8 (VU0 reference word by word).
        {const uint32_t rowW[]={0xd8c10000,0xd8c20010,0xd8c30020,0xd8c40030};
         const uint32_t ptW[]={0xd88f0000,0x4bc00183,0x4bef0aea,0x4bef132a,0x4bef1b6a,0x4bef23aa,0x4b0b583d,0x4b0b30be,0x4b0b314b,0x4a8c603c,0x4a8c30be,0x4a8c314b,
             0x4a4d683d,0x4a4d30bc,0x4a4d314b,0x4a2e703d,0x4a2e00be,0x4a2e0148,0x03e00008,0xf8a50000};
         for(unsigned i=0;i<4;++i){write(y,0x364cf8+4*i,rowW[i]);write(x,0x364cf8+4*i,rowW[i]);}
         for(unsigned i=0;i<20;++i){write(y,0x416570+4*i,ptW[i]);write(x,0x416570+4*i,ptW[i]);}
         constexpr uint32_t MAT=0x1aa000,PTS=0x1ab000;unsigned rowPoints=0;
         const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};
         for(unsigned seed=0;seed<32;++seed){
            uint32_t state=seed*2246822519u+11;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
            const auto value=[&](unsigned lo=110,unsigned span=30){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
            for(unsigned i=0;i<16;++i)both(MAT+4*i,value());for(unsigned i=0;i<32;++i)both(PTS+4*i,value());
            m=R5900Context{};m.r[6].uw[0]=MAT;for(unsigned i=0;i<4;++i)run(0x364cf8+4*i);
            for(unsigned k=0;k<8;++k){m.r[31].uw[0]=0x364d24;m.r[4].uw[0]=m.r[5].uw[0]=PTS+16*k;
                for(unsigned i=0;i<20;++i)if(i!=18)run(0x416570+4*i);
                check(!std::memcmp(x.memory.hostPointer(PTS+16*k,16),y.memory.hostPointer(PTS+16*k,16),16));++rowPoints;}
         }
         std::printf("%u row-matrix points (35f4f8 / 410da0) match the VU0 reference\n",rowPoints);}
        // mod001 223360 / 223580, the particle collision shapes (sphere, rectangle): each COP2 word through the VU0
        // reference and the native handler; the scalar code between them done here; every stored value compared (xyz;
        // the stored w lanes are register leftovers the native side leaves to memory, and no reader uses them).
        {const std::pair<uint32_t,uint32_t> sphereWords[]={{0x223268,0xf84f0000},{0x22326c,0xf8500010},{0x223270,0xf8510020},{0x223274,0xf8520030},{0x22327c,0xd8af0000},{0x223280,0xd8d00000},{0x223284,0xd8510000},{0x22328c,0x4bd17cac},{0x223290,0x4bd184ec},{0x223294,0x4bd395a8},{0x223298,0x4bd2952a},{0x22329c,0x4bd39d6a},{0x2232a0,0x4bc007c3},{0x2232a4,0x4bd1b59b},{0x2232a8,0x4b14a03d},{0x2232ac,0x4b14fd0a},{0x2232b0,0x4a95a83c},{0x2232b4,0x4bd6b5ea},{0x2232b8,0x4a95fd0a},{0x2232bc,0xf8540000},{0x2232d8,0xd84f0000},{0x2232dc,0xd8500010},{0x2232e0,0xd8510020},{0x2232e4,0xd8520030},{0x2232fc,0xd8550000},{0x223300,0x4b17b83d},{0x223304,0x4b17fdca},{0x223308,0x4a7703be},{0x223314,0xd8780000},{0x223318,0xd8f90000},{0x22331c,0xd8530000},{0x223324,0x4a0003bf},{0x223328,0x4bc0b59c},{0x22332c,0xf8560000},{0x223330,0x4bc08abc},{0x223334,0x4bd5b5c8},{0x223338,0xf9370000},{0x22333c,0x4bd69cea},{0x223340,0x4bd8cbd8},{0x223344,0x4bd67c2a},{0x223348,0x4b10803d},{0x22334c,0x4b10fc0a},{0x223350,0x4b13983d},{0x223354,0x4b0080bf},{0x223358,0x4b13fc0a},{0x22335c,0x4b188419},{0x223360,0x4bd0b458},{0x223364,0x4bd98ca8},{0x223368,0x4bc08abc},{0x22336c,0x4bd8948a},{0x223370,0xf9120000},{0x223378,0xd84f0000},{0x22337c,0xd8500010},{0x223380,0xd8510020},{0x223384,0xd8520030}};
         const std::pair<uint32_t,uint32_t> rectWords[]={{0x2234a0,0xf84f0000},{0x2234a4,0xf8500010},{0x2234a8,0xf8510020},{0x2234ac,0xf8520030},{0x2234b8,0xd8af0000},{0x2234bc,0xd8d50000},{0x2234c0,0xd8700000},{0x2234c4,0xd8510000},{0x2234c8,0x4bd07cac},{0x2234cc,0x4bd0adac},{0x2234d4,0x4bd194ea},{0x2234d8,0x4bd1b5ea},{0x2234dc,0x4bc007c3},{0x2234e0,0x4b13983d},{0x2234e4,0x4b13fcca},{0x2234e8,0x4a97b83c},{0x2234ec,0x4a97fcca},{0x2234f0,0x4bc0aabc},{0x2234f4,0x4bd38d0d},{0x2234f8,0xf8530000},{0x223540,0xd8d50000},{0x223544,0xd8700000},{0x223548,0xd8510000},{0x22354c,0x4bd07cac},{0x223554,0x4bd1956a},{0x223558,0x4b15a83d},{0x22355c,0x4b15fcca},{0x223560,0xf8530000},{0x22359c,0xd84f0000},{0x2235a0,0xd8500010},{0x2235a4,0xd8510020},{0x2235a8,0xd8520030},{0x2235c0,0xd8700000},{0x2235c8,0xd8510000},{0x2235d4,0xd84f0000},{0x2235d8,0xd8500010},{0x2235dc,0xd8510020},{0x2235e0,0xd8520030},{0x2235f4,0xd8550000},{0x2235f8,0xd8560010},{0x2235fc,0xd8570020},{0x223600,0xd8580030},{0x223608,0x4bf4a9bc},{0x22360c,0x4bf4b0bd},{0x223610,0x4bf4b8be},{0x223614,0x4be0c4cb},{0x223618,0xf8530000},{0x223644,0xd84f0000},{0x223648,0xd8500010},{0x22364c,0xd8510020},{0x223650,0xd8520030},{0x22368c,0xd84f0000},{0x223690,0xd8500010},{0x223694,0xd8510020},{0x223698,0xd8520030},{0x2236a8,0xf9340000},{0x2236b4,0xd8780000},{0x2236b8,0xda190000},{0x2236bc,0xd8570000},{0x2236c0,0x4bd8cbd8},{0x2236c4,0x4bd1bdea},{0x2236c8,0x4bd17c2a},{0x2236cc,0x4b10803d},{0x2236d0,0x4b10fc0a},{0x2236d4,0x4b17b83d},{0x2236d8,0x4b0080bf},{0x2236dc,0x4b17fc0a},{0x2236e0,0x4b188419},{0x2236e4,0x4bd08c58},{0x2236e8,0x4bd98ca8},{0x2236ec,0x4bc08abc},{0x2236f0,0x4bd8948a},{0x2236f4,0xf9120000},{0x223710,0xf8610000},{0x223714,0xf8620010},{0x223718,0xf8630020},{0x22371c,0xf8640030},{0x223720,0xf8650040},{0x223724,0xf8660050},{0x223728,0xf8670060},{0x22372c,0xf8680070},{0x223730,0xf8690080},{0x223734,0xf86a0090},{0x223738,0xf86b00a0},{0x22373c,0xf86c00b0},{0x223740,0xf86d00c0},{0x223744,0xf86e00d0},{0x223748,0xf86f00e0},{0x22374c,0xf87000f0},{0x223750,0xf8710100},{0x223754,0xf8720110},{0x223758,0xf8730120},{0x22375c,0xf8740130},{0x223760,0xf8750140},{0x223764,0xf8760150},{0x223768,0xf8770160},{0x22376c,0xf8780170},{0x223770,0xf8790180},{0x223774,0xf87a0190},{0x223778,0xf87b01a0},{0x22377c,0xf87c01b0},{0x223780,0xf87d01c0},{0x223784,0xf87e01d0},{0x223788,0xf87f01e0},{0x223794,0xd8550000},{0x223798,0xd8560010},{0x22379c,0xd8570020},{0x2237a0,0xd8580030},{0x2237a4,0x4bf4a9bc},{0x2237a8,0x4bf4b0bd},{0x2237ac,0x4bf4b8be},{0x2237b0,0x4be0c4cb},{0x2237b4,0xf8b30000},{0x223878,0xd8410000},{0x22387c,0xd8420010},{0x223880,0xd8430020},{0x223884,0xd8440030},{0x223888,0xd8450040},{0x22388c,0xd8460050},{0x223890,0xd8470060},{0x223894,0xd8480070},{0x223898,0xd8490080},{0x22389c,0xd84a0090},{0x2238a0,0xd84b00a0},{0x2238a4,0xd84c00b0},{0x2238a8,0xd84d00c0},{0x2238ac,0xd84e00d0},{0x2238b0,0xd84f00e0},{0x2238b4,0xd85000f0},{0x2238b8,0xd8510100},{0x2238bc,0xd8520110},{0x2238c0,0xd8530120},{0x2238c4,0xd8540130},{0x2238c8,0xd8550140},{0x2238cc,0xd8560150},{0x2238d0,0xd8570160},{0x2238d4,0xd8580170},{0x2238d8,0xd8590180},{0x2238dc,0xd85a0190},{0x2238e0,0xd85b01a0},{0x2238e4,0xd85c01b0},{0x2238e8,0xd85d01c0},{0x2238ec,0xd85e01d0},{0x2238f0,0xd85f01e0},{0x2238fc,0xd84f0000},{0x223900,0xd8500010},{0x223904,0xd8510020},{0x223908,0xd8520030}};
         for(const auto &[pc,w]:sphereWords){write(y,pc,w);write(x,pc,w);}for(const auto &[pc,w]:rectWords){write(y,pc,w);write(x,pc,w);}
         constexpr uint32_t SH=0x1a0000,AP=0x1a1000,BP=0x1a1010,VP=0x1a1020,OV=0x1a1030,OP=0x1a1040,SPc=0x1b0000;
         const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};
         const auto bothf=[&](uint32_t at,float v){both(at,std::bit_cast<uint32_t>(v));};
         const auto same=[&](uint32_t at,unsigned bytes){if(std::memcmp(x.memory.hostPointer(at,bytes),y.memory.hostPointer(at,bytes),bytes)){
             for(unsigned i=0;i<bytes/4;++i)std::fprintf(stderr,"collision %x+%u: ref %08x native %08x\n",at,4*i,read<uint32_t>(x,at+4*i),read<uint32_t>(y,at+4*i));check(false);}};
         const auto fx=[&](uint32_t at){return std::bit_cast<float>(read<uint32_t>(x,at));};
         unsigned sphereHits=0,sphereMisses=0,rectHits=0,rectMisses=0,secondPlanes=0,effects=0;
         for(unsigned seed=0;seed<200;++seed){
            uint32_t state=seed*2654435761u+99;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
            const auto uni=[&](float lo,float hi){return lo+(hi-lo)*float(rnd()%100000)/100000.f;};
            const auto vec=[&](uint32_t at,float lo,float hi){for(unsigned i=0;i<3;++i)bothf(at+4*i,uni(lo,hi));bothf(at+12,uni(-2,2));};
            vec(AP,-30,30);vec(BP,-30,30);vec(VP,-5,5);vec(OV,-1,1);vec(OP,-1,1);
            m=R5900Context{};m.r[29].uw[0]=SPc;m.r[5].uw[0]=AP;m.r[6].uw[0]=BP;m.r[7].uw[0]=VP;m.r[8].uw[0]=OV;m.r[9].uw[0]=OP;
            if(seed%2==0){   // sphere
                vec(SH+0x240,-10,10);bothf(SH+0x24c,0.5f);const float r=uni(5,45);bothf(SH+0x224,r);bothf(SH+0x228,r*r);
                vec(SH+0x230,-1.5f,1.5f);vec(SH+0x260,-1,1);m.r[4].uw[0]=SH;
                m.r[2].uw[0]=SPc+0x10;for(uint32_t pc:{0x223268u,0x22326cu,0x223270u,0x223274u})run(pc);
                m.r[2].uw[0]=SH+0x240;for(uint32_t pc:{0x22327cu,0x223280u,0x223284u})run(pc);
                m.r[2].uw[0]=SPc;for(uint32_t pc=0x22328c;pc<=0x2232bc;pc+=4)run(pc);same(SPc,12);
                if(!(fx(SPc+4)<=fx(SH+0x228))){m.r[2].uw[0]=SPc+0x10;for(uint32_t pc:{0x2232d8u,0x2232dcu,0x2232e0u,0x2232e4u})run(pc);++sphereMisses;continue;}
                both(SPc,read<uint32_t>(x,SH+0x224));m.r[2].uw[0]=SPc;for(uint32_t pc:{0x2232fcu,0x223300u,0x223304u,0x223308u})run(pc);
                m.r[3].uw[0]=SH+0x230;m.r[2].uw[0]=SH+0x260;for(uint32_t pc:{0x223314u,0x223318u,0x22331cu})run(pc);
                m.r[2].uw[0]=SPc;for(uint32_t pc:{0x223324u,0x223328u,0x22332cu})run(pc);same(SPc,12);
                for(uint32_t pc:{0x223330u,0x223334u,0x223338u})run(pc);same(OP,12);
                for(uint32_t pc=0x22333c;pc<=0x223370;pc+=4)run(pc);same(OV,12);
                m.r[2].uw[0]=SPc+0x10;for(uint32_t pc:{0x223378u,0x22337cu,0x223380u,0x223384u})run(pc);++sphereHits;continue;}
            // rectangle: a plane through P with unit normal N, rows +2c0.. a rotation into its frame
            const float a=uni(0,6.28f);const float N[3]={std::cos(a)*0.6f,0.8f,std::sin(a)*0.6f};
            for(unsigned i=0;i<3;++i){bothf(SH+0x270+4*i,N[i]);bothf(SH+0x290+4*i,-N[i]);}bothf(SH+0x27c,0);bothf(SH+0x29c,0);
            vec(SH+0x260,-5,5);vec(SH+0x280,-8,8);vec(SH+0x250,-1.5f,1.5f);vec(SH+0x2b0,-1,1);
            for(unsigned k=0;k<16;++k){bothf(SH+0x2c0+4*k,uni(-1,1));bothf(SH+0x340+4*k,uni(-2,2));}
            bothf(SH+0x230,uni(5,40));bothf(SH+0x238,uni(5,40));
            const bool second=seed%3==1,effect=seed%5==1;write(y,SH+0x220,uint32_t(second?0x100:0)|uint32_t(effect?0x10000:0));write(x,SH+0x220,uint32_t(second?0x100:0)|uint32_t(effect?0x10000:0));
            m.r[4].uw[0]=SH;m.r[17].uw[0]=SH;m.r[16].uw[0]=VP;
            m.r[2].uw[0]=SPc+0x290;for(uint32_t pc:{0x2234a0u,0x2234a4u,0x2234a8u,0x2234acu})run(pc);
            m.r[3].uw[0]=SH+0x260;m.r[2].uw[0]=SH+0x270;for(uint32_t pc:{0x2234b8u,0x2234bcu,0x2234c0u,0x2234c4u,0x2234c8u,0x2234ccu})run(pc);
            m.r[2].uw[0]=SPc+0x280;for(uint32_t pc=0x2234d4;pc<=0x2234f8;pc+=4)run(pc);same(SPc+0x280,12);
            const auto out=[&]{m.r[2].uw[0]=SPc+0x290;for(uint32_t pc:{0x2238fcu,0x223900u,0x223904u,0x223908u})run(pc);};
            bool go=false;
            if(!(fx(SPc+0x280)<-1.f) && fx(SPc+0x284)<=0.f)go=true;
            else if(second){
                m.r[3].uw[0]=SH+0x280;m.r[2].uw[0]=SH+0x290;for(uint32_t pc:{0x223540u,0x223544u,0x223548u,0x22354cu})run(pc);
                m.r[2].uw[0]=SPc+0x270;for(uint32_t pc:{0x223554u,0x223558u,0x22355cu,0x223560u})run(pc);same(SPc+0x270,12);++secondPlanes;
                if(!(fx(SPc+0x270)<-1.f) && fx(SPc+0x274)<=0.f){m.r[3].uw[0]=SH+0x260;m.r[2].uw[0]=SH+0x270;run(0x2235c0);run(0x2235c8);go=true;}}
            if(!go){out();++rectMisses;continue;}
            m.r[2].uw[0]=SH+0x2c0;for(uint32_t pc:{0x2235f4u,0x2235f8u,0x2235fcu,0x223600u})run(pc);
            m.r[2].uw[0]=SPc+0x260;for(uint32_t pc:{0x223608u,0x22360cu,0x223610u,0x223614u,0x223618u})run(pc);same(SPc+0x260,16);
            const float lx=fx(SPc+0x260),lz=fx(SPc+0x268),bx=fx(SH+0x230),bz=fx(SH+0x238);
            if(lx<-bx || !(lx<=bx) || lz<-bz || !(lz<=bz)){out();++rectMisses;continue;}
            run(0x2236a8);same(OP,12);
            m.r[3].uw[0]=SH+0x250;m.r[2].uw[0]=SH+0x2b0;for(uint32_t pc=0x2236b4;pc<=0x2236f4;pc+=4)run(pc);same(OV,12);
            if(effect){m.r[3].uw[0]=SPc+0x60;for(uint32_t pc=0x223710;pc<=0x223788;pc+=4)run(pc);
                m.r[2].uw[0]=SH+0x340;m.r[5].uw[0]=SPc+0x50;for(uint32_t pc=0x223794;pc<=0x2237b4;pc+=4)run(pc);same(SPc+0x50,16);
                m.r[2].uw[0]=SPc+0x60;for(uint32_t pc=0x223878;pc<=0x2238f0;pc+=4)run(pc);++effects;}
            out();++rectHits;
         }
         check(sphereHits>20 && sphereMisses>10 && rectHits>5 && rectMisses>5 && secondPlanes>3 && effects>0);
         std::printf("collision shapes match the VU0 reference: sphere %u hits / %u misses, rectangle %u hits / %u misses (%u second planes, %u effect transforms)\n",
            sphereHits,sphereMisses,rectHits,rectMisses,secondPlanes,effects);}
        // mod001 295f20 + 295580, the second emitter class (vtables 1563f0 / 156500): prepare's constant registers,
        // then per particle of 0xb0 bytes the loads, parent push, curves, the main step, output, early velocity,
        // collision, the stores of each +d0 kind (2: |A|^2, 5: rows * P, whose row loads become the next particles'
        // gravity and push) and the three trail kinds, against the same VU0 reference. Pass 1 runs class 156610 (prepare 295330,
        // step 2949a0): the same code compiled for records of 0x80 bytes, every site 0xbf0 lower.
        {const std::pair<uint32_t,uint32_t> words[]={
                {0x295e90,0xd8690000},{0x295e98,0x4bc9033c},{0x295ea4,0xd86d0000},{0x295ea8,0x4bca033c},{0x295ebc,0x48a32800},{0x295ef4,0x4be00798},{0x295efc,0xd87d0000},
                {0x295608,0xda610000},{0x295614,0xda420000},{0x295620,0xdae40000},{0x29562c,0xda230000},{0x295638,0xda060000},{0x29564c,0xd8470000},{0x295660,0xd8480000},
                {0x29568c,0xd84a0000},{0x295718,0xd84b0000},{0x295724,0x48a26000},{0x295728,0x4bc00abc},{0x29572c,0x4bcc5848},
                {0x295768,0x4bc00abc},{0x29576c,0x4bc068bf},{0x295770,0x4bc51048},{0x295774,0x4bfe32bc},{0x295778,0x4be53988},{0x29577c,0x4bc01abc},{0x295780,0x4bc548c8},
                {0x295784,0x4bc022bc},{0x295788,0x4bc51108},{0x29578c,0x4bc012bc},{0x295790,0x4bc550bc},{0x295794,0x4bc51888},{0x295798,0x4a251084},{0x29579c,0x4be03190},
                {0x2957a0,0x4a252100},{0x2957a4,0x4be039bf},{0x2957a8,0x4be541c8},{0x2957ac,0x4bc1d6af},{0x2957b0,0x4bfd3194},{0x2957b4,0x4bc1deeb},
                {0x2957b8,0xfbc10000},{0x2957c8,0xfa420000},{0x2957f4,0xd84b0000},{0x2957fc,0xd8410000},{0x295808,0x4bcb10a8},{0x295810,0xfbc60010},
                {0x295980,0x4bc007c3},{0x295988,0x4bc4212a},{0x2959a4,0x4b04203d},{0x2959a8,0x4b04f90a},{0x2959b4,0xf8440000},
                {0x295a24,0xd8480000},{0x295a28,0xd8490010},{0x295a2c,0xd84a0020},{0x295a30,0xd84b0030},{0x295a34,0x4be141bc},{0x295a38,0x4be148bd},{0x295a3c,0x4be150be},
                {0x295a40,0x4be05c8b},{0x295a64,0xf8520000},
                {0x295bd0,0xd8810000},{0x295be0,0x48a21800},{0x295be4,0x4be40b3c},{0x295c00,0xd8420000},{0x295c04,0x4be111ac},{0x295c08,0x4be1133c},{0x295c0c,0x4bc007c3},
                {0x295c10,0x4bc631ea},{0x295c14,0x4b07383d},{0x295c18,0x4b07f9ca},{0x295c1c,0x4a6703be},{0x295c20,0x4a0003bf},{0x295c24,0x4bc0321c},{0x295c28,0x4bc022bc},
                {0x295c2c,0x4bc030bf},{0x295c30,0x4bc34108},{0x295c34,0xf8440000},{0x295c38,0x4bc4d6af},{0x295c3c,0x4bc4deeb},
                {0x295c70,0xd8810000},{0x295c80,0x48a21800},{0x295c84,0x4be40b3c},{0x295ca0,0xd8420000},{0x295ca4,0x4be111ac},{0x295ca8,0x4be1133c},{0x295cac,0x4bc007c3},
                {0x295cb0,0x4bc631ea},{0x295cb4,0x4b07383d},{0x295cb8,0x4b07f9ca},{0x295cbc,0x4a6703be},{0x295cc0,0x4a0003bf},{0x295cc4,0x4bc0319c},{0x295cc8,0x4bc022bc},
                {0x295ccc,0x4bc33108},{0x295cd0,0xf8440000},{0x295cd4,0x4bc4d6af},{0x295cd8,0x4bc4deeb},
                {0x295d10,0xd8810000},{0x295d20,0x48a21800},{0x295d24,0x4be40b3c},{0x295d40,0xd8420000},{0x295d44,0x4be111ac},{0x295d48,0x4be1133c},{0x295d4c,0x4bc022bc},
                {0x295d50,0x4bc33108},{0x295d54,0xf8440000},{0x295d58,0x4bc4d6af},{0x295d5c,0x4bc4deeb}};
            // The six record stores (A, P, V, acc, C, R) at each kind's base: 1, 3, 2 (with the squares between), 5, 6, default.
            constexpr uint32_t storeWords[6]={0xfae40000,0xfa610000,0xfa420000,0xfa230000,0xfa060000,0xf8470000};
            constexpr uint32_t kindStores[6][6]={{0x295870,0x295874,0x295878,0x29587c,0x295880,0x295888},{0x2958f0,0x2958f4,0x2958f8,0x2958fc,0x295900,0x295908},
                {0x295984,0x29598c,0x295990,0x295994,0x295998,0x2959a0},{0x295a44,0x295a48,0x295a4c,0x295a50,0x295a54,0x295a5c},
                {0x295ad0,0x295ad4,0x295ad8,0x295adc,0x295ae0,0x295ae8},{0x295b80,0x295b84,0x295b88,0x295b8c,0x295b90,0x295b98}};
            unsigned simpleCases=0,simplePoints=0;
            for(unsigned pass=0;pass<3;++pass){
            // pass 1: class 156610 (0x80 records, sites 0xbf0 lower); pass 2: mod003's copy 40cf30 / 40c590 (177010 higher).
            const uint32_t D=pass==1?0xbf0u:pass==2?uint32_t(-0x17c8e0):0u,ST=pass==1?0x80:0xb0;const auto at=[&](uint32_t pc){return pc-D;};const auto go=[&](uint32_t pc){run(at(pc));};
            for(const auto &[pc,w]:words){write(y,at(pc),w);write(x,at(pc),w);}
            for(const auto &k:kindStores)for(unsigned i=0;i<6;++i){write(y,at(k[i]),storeWords[i]);write(x,at(k[i]),storeWords[i]);}
            const uint32_t P0=frame-0x40,S4=frame-0x1b0,PARENT=0x1e0000;
            const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};
            for(unsigned seed=0;seed<120;++seed){
                uint32_t state=seed*2654435761u+17;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
                const auto value=[&](unsigned lo=105,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
                const auto vec=[&](uint32_t at){for(unsigned i=0;i<4;++i)both(at+4*i,value());};
                const uint32_t dt=value(118,6)&0x7fffffffu;both(0x3636e8,dt);vec(E+0xc0);both(E+0x54,value(122,6));
                both(E+0x14,B);both(E+0x68,T);both(E+0xf0,seed&1?PARENT:0);vec(PARENT+0x10);
                for(unsigned i=0;i<4;++i)vec(E+0x80+16*i);for(unsigned i=0;i<16;++i)vec(T+16*i);
                for(uint32_t at=B;at<B+0xb0*10;at+=16)vec(at);for(uint32_t at=O;at<O+0x30*8;at+=16)vec(at);
                const auto random=[&](unsigned r,uint32_t low){m.r[r].uw[0]=low;for(unsigned i=1;i<4;++i)m.r[r].uw[i]=rnd();};
                m=R5900Context{};m.r[29].uw[0]=P0;m.r[16].uw[0]=E;
                if(seed&1){m.r[3].uw[0]=PARENT+0x10;go(0x295e90);}else go(0x295e98);
                m.r[3].uw[0]=E+0xc0;go(0x295ea4);go(0x295ea8);random(3,dt);go(0x295ebc);go(0x295ef4);
                for(unsigned i=0;i<4;++i)both(P0+0x30+4*i,0x437f0000u);m.r[3].uw[0]=P0+0x30;go(0x295efc);
                m=R5900Context{};m.r[29].uw[0]=S4;m.r[21].uw[0]=E;
                const unsigned kind=seed%6,trail=(seed/6)%4,rows=(seed/3)%3,n=2+seed%3;
                for(unsigned k=0;k<3;++k){
                    const unsigned index=seed%4+3*k;const uint32_t rec=B+index*ST,out=O+(k%2)*0x30*4;
                    m.r[20].uw[0]=index;m.r[19].uw[0]=rec+0x10;go(0x295608);m.r[18].uw[0]=rec+0x30;go(0x295614);m.r[23].uw[0]=rec+0x50;go(0x295620);
                    m.r[17].uw[0]=rec+0x40;go(0x29562c);m.r[16].uw[0]=rec+0x20;go(0x295638);m.r[2].uw[0]=rec+0x60;go(0x29564c);m.r[2].uw[0]=rec+0x70;go(0x295660);
                    if(seed&2){vec(S4+0x1a0);m.r[2].uw[0]=S4+0x1a0;go(0x29568c);}
                    for(unsigned j=0;j<rows;++j){const unsigned a1=j+seed%5;m.r[5].uw[0]=a1;m.r[2].uw[0]=T+16*a1;go(0x295718);
                        const auto fraction=value(115,8)&0x7fffffffu;m.f[1]=std::bit_cast<float>(fraction);random(2,fraction);go(0x295724);go(0x295728);go(0x29572c);}
                    for(uint32_t pc=0x295768;pc<=0x2957b4;pc+=4)go(pc);
                    m.r[30].uw[0]=out;go(0x2957b8);go(0x2957c8);
                    if(seed%4==3 || (seed%7==2 && k)){vec(S4+0x1a0);vec(S4+0x190);m.r[2].uw[0]=S4+0x1a0;go(0x2957f4);m.r[2].uw[0]=S4+0x190;go(0x2957fc);go(0x295808);}
                    go(0x295810);
                    const unsigned which=kind==0?0:kind==1?1:kind==2?2:kind==3?3:kind==4?4:5;const auto &st=kindStores[which];
                    if(which==2)go(0x295980);
                    if(which==3){m.r[2].uw[0]=E+0x80;for(uint32_t pc=0x295a24;pc<=0x295a40;pc+=4)go(pc);}
                    for(unsigned i=0;i<6;++i){if(i==5)m.r[2].uw[0]=rec+0x60;go(st[i]);if(which==2 && i==0)go(0x295988);}
                    if(which==2){go(0x2959a4);go(0x2959a8);m.r[2].uw[0]=S4+0x180;go(0x2959b4);}
                    if(which==3){m.r[2].uw[0]=S4+0x170;go(0x295a64);}
                    if(trail){
                        const uint32_t head=trail==2?0x295bd0:trail==1?0x295c70:0x295d10,first=trail==2?0x295c00:trail==1?0x295ca0:0x295d40,last=trail==2?0x295c3c:trail==1?0x295cd8:0x295d5c;
                        m.r[4].uw[0]=out;go(head);random(2,read<uint32_t>(y,E+0x54));go(head+0x10);go(head+0x14);
                        for(unsigned i=1;i<n;++i){m.r[3].uw[0]=i;m.r[2].uw[0]=out+i*0x30;for(uint32_t pc=first;pc<=last;pc+=4)go(pc);++simplePoints;}
                    }
                }
                check(!std::memcmp(x.memory.hostPointer(B,0xb0*10),y.memory.hostPointer(B,0xb0*10),0xb0*10));
                check(!std::memcmp(x.memory.hostPointer(O,0x30*8),y.memory.hostPointer(O,0x30*8),0x30*8));
                check(!std::memcmp(x.memory.hostPointer(S4+0x170,0x20),y.memory.hostPointer(S4+0x170,0x20),0x20));
                const auto box=now.particles.bounds(frame,E);
                for(unsigned i=0;i<3;++i)check(std::bit_cast<uint32_t>(box.minimum[i])==o.vu0_vf[26].u[i] && std::bit_cast<uint32_t>(box.maximum[i])==o.vu0_vf[27].u[i]);
                simpleCases+=3;
            }
            // A main site before the loads, a store without its prepare, a wrong record and another word reject.
            m=R5900Context{};m.r[29].uw[0]=S4;m.r[21].uw[0]=E;
            bool refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295768));}catch(const std::runtime_error &){refused=true;}check(refused);
            refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295608));}catch(const std::runtime_error &){refused=true;}check(refused);   // state reset: no prepare
            m.r[29].uw[0]=P0;m.r[16].uw[0]=E;both(E+0xf0,0);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295e98)));
            m.r[3].uw[0]=E+0xc0;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295ea4)) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295ea8)));
            m.r[3].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295ebc)) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295ef4)));
            m.r[3].uw[0]=P0+0x30;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295efc)));
            m.r[29].uw[0]=S4;m.r[21].uw[0]=E;m.r[20].uw[0]=2;m.r[19].uw[0]=B+ST+0x10;
            refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295608));}catch(const std::runtime_error &){refused=true;}check(refused);   // record of index 1, not 2
            write(y,at(0x295768),uint32_t(0));check(!vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,at(0x295768)));
            }
            std::printf("%u second-class emitter particles (three copies, %u trail points, six store kinds, push, curves, collision, three trail kinds) match the VU0 reference\n",simpleCases,simplePoints);}
        // mod001 2932f0, the row emitter (battle 0x1c's mode-0 emitter): its own constants, per particle of 0xf0 bytes the two row
        // steps and stores, the loads, curves, main step, output, the stores of each +d0 kind (2: |A|^2, 5: e, f, then rows * P)
        // and the three trail kinds, against the same VU0 reference.
        {const std::pair<uint32_t,uint32_t> words[]={
                {0x2932a8,0x48a22800},{0x2932b0,0xd8540000},{0x2932ec,0x4be00798},{0x2932f4,0xd85d0000},
                {0x2933c8,0xda410000},{0x2933e0,0xd8490000},{0x2933e8,0xd84a0000},{0x2933f0,0xdaeb0000},{0x2933f8,0xdbcd0000},
                {0x293404,0x4bc04abc},{0x293408,0x4bc55a48},{0x29340c,0x4bc052bc},{0x293410,0x4bc56a88},{0x293418,0xf8490000},{0x293420,0xf84a0000},
                {0x2934b4,0xda220000},{0x2934bc,0xd9040000},{0x2934cc,0xd8430000},{0x2934d4,0xda060000},{0x2934dc,0xd8670000},{0x2934e4,0xd8480000},
                {0x2934ec,0xd84f0000},{0x2934f4,0xd84c0000},{0x2934fc,0xd84e0000},{0x293500,0xdaeb0000},{0x293504,0xdbcd0000},
                {0x293590,0xd8900000},{0x29359c,0x48a48800},{0x2935a0,0x4bc00abc},{0x2935a4,0x4bd18048},
                {0x2935dc,0x4bc00abc},{0x2935e0,0x4bc078bf},{0x2935e4,0x4bc0a0bf},{0x2935e8,0x4bc51048},{0x2935ec,0x4bfe32bc},{0x2935f0,0x4be53988},
                {0x2935f4,0x4bc022bc},{0x2935f8,0x4bc078bf},{0x2935fc,0x4bc51108},{0x293600,0x4bc012bc},{0x293604,0x4bc51888},{0x293608,0x4a251084},
                {0x29360c,0x4be03190},{0x293610,0x4a252100},{0x293614,0x4be039bf},{0x293618,0x4be541c8},{0x29361c,0x4bc1d6af},{0x293620,0x4bfd3194},
                {0x293624,0x4bc1deeb},{0x293628,0x4bc05abc},{0x29362c,0x4bc562c8},{0x293630,0x4bc06abc},{0x293634,0x4bc57348},
                {0x29363c,0xf8810000},{0x293644,0xf8860010},
                {0x2937c8,0x4bc007c3},{0x2937d0,0x4bc4212a},{0x2937ec,0x4b04203d},{0x2937f0,0x4b04f90a},{0x2937fc,0xf8440000},
                {0x29387c,0xd8480000},{0x293880,0xd8490010},{0x293884,0xd84a0020},{0x293888,0xd84b0030},{0x29388c,0x4be141bc},{0x293890,0x4be148bd},
                {0x293894,0x4be150be},{0x293898,0x4be05c8b},{0x2938b4,0xf8520000},
                {0x293a2c,0xd8810000},{0x293a3c,0x48a21800},{0x293a40,0x4be40b3c},{0x293a60,0xd8420000},{0x293a64,0x4be111ac},{0x293a68,0x4be1133c},
                {0x293a6c,0x4bc007c3},{0x293a70,0x4bc631ea},{0x293a74,0x4b07383d},{0x293a78,0x4b07f9ca},{0x293a7c,0x4a6703be},{0x293a80,0x4a0003bf},
                {0x293a84,0x4bc0321c},{0x293a88,0x4bc022bc},{0x293a8c,0x4bc030bf},{0x293a90,0x4bc34108},{0x293a94,0xf8440000},{0x293a98,0x4bc4d6af},{0x293a9c,0x4bc4deeb},
                {0x293ad4,0xd8810000},{0x293ae4,0x48a21800},{0x293ae8,0x4be40b3c},{0x293b08,0xd8420000},{0x293b0c,0x4be111ac},{0x293b10,0x4be1133c},
                {0x293b14,0x4bc007c3},{0x293b18,0x4bc631ea},{0x293b1c,0x4b07383d},{0x293b20,0x4b07f9ca},{0x293b24,0x4a6703be},{0x293b28,0x4a0003bf},
                {0x293b2c,0x4bc0319c},{0x293b30,0x4bc022bc},{0x293b34,0x4bc33108},{0x293b38,0xf8440000},{0x293b3c,0x4bc4d6af},{0x293b40,0x4bc4deeb},
                {0x293b7c,0xd8810000},{0x293b8c,0x48a21800},{0x293b90,0x4be40b3c},{0x293bb0,0xd8420000},{0x293bb4,0x4be111ac},{0x293bb8,0x4be1133c},
                {0x293bbc,0x4bc022bc},{0x293bc0,0x4bc33108},{0x293bc4,0xf8440000},{0x293bc8,0x4bc4d6af},{0x293bcc,0x4bc4deeb}};
            // The seven record stores (A, P, V, C, R, e, f) at each kind's base: 1, 3, 2 (squares around), 6, default; 5 stores e, f first.
            constexpr uint32_t storeWords[7]={0xf9040000,0xfa410000,0xfa220000,0xfa060000,0xf8670000,0xfaeb0000,0xfbcd0000};
            constexpr uint32_t kindStores[5][7]={{0x2936b0,0x2936b4,0x2936b8,0x2936bc,0x2936c0,0x2936c4,0x2936c8},{0x293738,0x29373c,0x293740,0x293744,0x293748,0x29374c,0x293750},
                {0x2937cc,0x2937d4,0x2937d8,0x2937dc,0x2937e0,0x2937e4,0x2937e8},{0x293928,0x29392c,0x293930,0x293934,0x293938,0x29393c,0x293940},
                {0x2939d8,0x2939dc,0x2939e0,0x2939e4,0x2939e8,0x2939ec,0x2939f0}};
            constexpr uint32_t kind5Stores[7]={0x29389c,0x2938a0,0x2938a4,0x2938a8,0x2938ac,0x293870,0x293874};   // A, P, V, C, R, e, f
            for(const auto &[pc,w]:words){write(y,pc,w);write(x,pc,w);}
            for(const auto &k:kindStores)for(unsigned i=0;i<7;++i){write(y,k[i],storeWords[i]);write(x,k[i],storeWords[i]);}
            for(unsigned i=0;i<7;++i){write(y,kind5Stores[i],storeWords[i]);write(x,kind5Stores[i],storeWords[i]);}
            const uint32_t S5=frame-0x1e0;unsigned rowCases=0,rowPoints=0;
            const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};
            for(unsigned seed=0;seed<120;++seed){
                uint32_t state=seed*2654435761u+29;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
                const auto value=[&](unsigned lo=105,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
                const auto vec=[&](uint32_t at){for(unsigned i=0;i<4;++i)both(at+4*i,value());};
                const uint32_t dt=value(118,6)&0x7fffffffu;both(0x3636e8,dt);vec(E+0xc0);both(E+0x54,value(122,6));
                both(E+0x14,B);both(E+0x68,T);
                for(unsigned i=0;i<4;++i)vec(E+0x80+16*i);for(unsigned i=0;i<16;++i)vec(T+16*i);
                for(uint32_t at=B;at<B+0xf0*10;at+=16)vec(at);for(uint32_t at=O;at<O+0x30*8;at+=16)vec(at);
                vec(S5+0x180);vec(S5+0x190);   // the kind 5 / kind 2 results, alike in both before the case
                const auto random=[&](unsigned r,uint32_t low){m.r[r].uw[0]=low;for(unsigned i=1;i<4;++i)m.r[r].uw[i]=rnd();};
                m=R5900Context{};m.r[29].uw[0]=S5;m.r[21].uw[0]=E;
                random(2,dt);run(0x2932a8);m.r[2].uw[0]=E+0xc0;run(0x2932b0);run(0x2932ec);
                for(unsigned i=0;i<4;++i)both(S5+0x1d0+4*i,0x437f0000u);m.r[2].uw[0]=S5+0x1d0;run(0x2932f4);
                const unsigned kind=seed%6,trail=(seed/6)%4,rows=(seed/3)%3,n=2+seed%3;
                for(unsigned k=0;k<3;++k){
                    const unsigned index=seed%4+3*k;const uint32_t rec=B+index*0xf0,out=O+(k%2)*0x30*4;
                    m.r[20].uw[0]=index;m.r[18].uw[0]=rec+0x10;run(0x2933c8);m.r[2].uw[0]=rec+0xb0;run(0x2933e0);m.r[2].uw[0]=rec+0x80;run(0x2933e8);
                    m.r[23].uw[0]=rec+0xc0;run(0x2933f0);m.r[30].uw[0]=rec+0x90;run(0x2933f8);
                    for(uint32_t pc=0x293404;pc<=0x293410;pc+=4)run(pc);
                    m.r[2].uw[0]=rec+0xb0;run(0x293418);m.r[2].uw[0]=rec+0x80;run(0x293420);
                    vec(S5+0x1a0);   // the scalar offset
                    m.r[17].uw[0]=rec+0x30;run(0x2934b4);m.r[8].uw[0]=rec+0x50;run(0x2934bc);m.r[2].uw[0]=rec+0x40;run(0x2934cc);m.r[16].uw[0]=rec+0x20;run(0x2934d4);
                    m.r[3].uw[0]=rec+0x60;run(0x2934dc);m.r[2].uw[0]=rec+0x70;run(0x2934e4);m.r[2].uw[0]=S5+0x1a0;run(0x2934ec);m.r[2].uw[0]=rec+0xd0;run(0x2934f4);
                    m.r[2].uw[0]=rec+0xa0;run(0x2934fc);run(0x293500);run(0x293504);
                    for(unsigned j=0;j<rows;++j){const unsigned a3=j+seed%5;m.r[7].uw[0]=a3;m.r[4].uw[0]=T+16*a3;run(0x293590);
                        const auto fraction=value(115,8)&0x7fffffffu;m.f[1]=std::bit_cast<float>(fraction);random(4,fraction);run(0x29359c);run(0x2935a0);run(0x2935a4);}
                    for(uint32_t pc=0x2935dc;pc<=0x293634;pc+=4)run(pc);
                    both(S5+0x160,out);m.r[4].uw[0]=out;run(0x29363c);run(0x293644);
                    const unsigned which=kind%6;   // 0..4: kinds 1, 3, 2, 6, default; 5: kind 5
                    if(which==5){m.r[23].uw[0]=rec+0xc0;m.r[30].uw[0]=rec+0x90;run(0x293870);run(0x293874);
                        m.r[2].uw[0]=E+0x80;for(uint32_t pc=0x29387c;pc<=0x293898;pc+=4)run(pc);
                        for(unsigned i=0;i<5;++i)run(kind5Stores[i]);m.r[2].uw[0]=S5+0x180;run(0x2938b4);}
                    else{const auto &st=kindStores[which];
                        if(which==2)run(0x2937c8);
                        for(unsigned i=0;i<7;++i){run(st[i]);if(which==2 && i==0)run(0x2937d0);}
                        if(which==2){run(0x2937ec);run(0x2937f0);m.r[2].uw[0]=S5+0x190;run(0x2937fc);}}
                    if(trail){
                        const uint32_t head=trail==2?0x293a2c:trail==1?0x293ad4:0x293b7c,first=trail==2?0x293a60:trail==1?0x293b08:0x293bb0,last=trail==2?0x293a9c:trail==1?0x293b40:0x293bcc;
                        m.r[4].uw[0]=out;run(head);random(2,read<uint32_t>(y,E+0x54));run(head+0x10);run(head+0x14);
                        for(unsigned i=1;i<n;++i){m.r[3].uw[0]=i;m.r[2].uw[0]=out+i*0x30;for(uint32_t pc=first;pc<=last;pc+=4)run(pc);++rowPoints;}
                    }
                }
                check(!std::memcmp(x.memory.hostPointer(B,0xf0*10),y.memory.hostPointer(B,0xf0*10),0xf0*10));
                check(!std::memcmp(x.memory.hostPointer(O,0x30*8),y.memory.hostPointer(O,0x30*8),0x30*8));
                if(std::memcmp(x.memory.hostPointer(S5+0x180,0x20),y.memory.hostPointer(S5+0x180,0x20),0x20)){
                    for(unsigned i=0;i<8;++i)std::fprintf(stderr,"seed %u kind %u sp+%x: ref %08x native %08x\n",seed,kind,0x180+4*i,read<uint32_t>(x,S5+0x180+4*i),read<uint32_t>(y,S5+0x180+4*i));check(false);}
                const auto box=now.particles.bounds(frame,E);
                for(unsigned i=0;i<3;++i)check(std::bit_cast<uint32_t>(box.minimum[i])==o.vu0_vf[26].u[i] && std::bit_cast<uint32_t>(box.maximum[i])==o.vu0_vf[27].u[i]);
                rowCases+=3;
            }
            // A main site without the step's constants, a wrong record and another word reject.
            bool refused=false;m=R5900Context{};m.r[29].uw[0]=S5+0x10;m.r[21].uw[0]=E;
            try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2935dc);}catch(const std::runtime_error &){refused=true;}check(refused);
            m.r[29].uw[0]=S5;m.r[2].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2932a8));
            m.r[2].uw[0]=E+0xc0;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2932b0) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2932ec));
            m.r[2].uw[0]=S5+0x1d0;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2932f4));
            m.r[20].uw[0]=2;m.r[18].uw[0]=B+0xf0+0x10;refused=false;
            try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2933c8);}catch(const std::runtime_error &){refused=true;}check(refused);   // record of index 1, not 2
            write(y,0x2935dc,uint32_t(0));check(!vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2935dc));
            std::printf("%u row emitter particles (%u trail points, six store kinds, row steps, offset, curves, three trail kinds) match the VU0 reference\n",rowCases,rowPoints);}
        // mod001 2920e0, the plain emitter (battle 0x3e; the row emitter without rows, records of 0x80 bytes, frame 0x170, output s7):
        // its constants, the six loads, curves, the main step, output, the five stores of each +d0 kind and the three trails, against
        // the same VU0 reference.
        {const std::pair<uint32_t,uint32_t> words[]={
                {0x292084,0x48a22800},{0x29208c,0xd8540000},{0x2920c8,0x4be00798},{0x2920d0,0xd85d0000},{0x2921a8,0xda410000},{0x2921b0,0xda220000},
                {0x2921b8,0xd9040000},{0x2921c0,0xdac30000},{0x2921c8,0xda060000},{0x2921d0,0xd8670000},{0x2921d8,0xd8480000},{0x292268,0xd88b0000},
                {0x292274,0x48a46000},{0x292278,0x4bc00abc},{0x29227c,0x4bcc5848},{0x2922b4,0x4bc00abc},{0x2922b8,0x4bc0a0bf},{0x2922bc,0x4bc51048},
                {0x2922c0,0x4bfe32bc},{0x2922c4,0x4be53988},{0x2922c8,0x4bc022bc},{0x2922cc,0x4bc51108},{0x2922d0,0x4bc012bc},{0x2922d4,0x4bc51888},
                {0x2922d8,0x4a251084},{0x2922dc,0x4be03190},{0x2922e0,0x4a252100},{0x2922e4,0x4be039bf},{0x2922e8,0x4be541c8},{0x2922ec,0x4bc1d6af},
                {0x2922f0,0x4bfd3194},{0x2922f4,0x4bc1deeb},{0x2922f8,0xfae10000},{0x2922fc,0xfae60010},{0x292360,0xf9040000},{0x292364,0xfa410000},
                {0x292368,0xfa220000},{0x29236c,0xfa060000},{0x292370,0xf8670000},{0x2923d8,0xf9040000},{0x2923dc,0xfa410000},{0x2923e0,0xfa220000},
                {0x2923e4,0xfa060000},{0x2923e8,0xf8670000},{0x292460,0x4bc007c3},{0x292464,0xf9040000},{0x292468,0x4bc4212a},{0x29246c,0xfa410000},
                {0x292470,0xfa220000},{0x292474,0xfa060000},{0x292478,0xf8670000},{0x29247c,0x4b04203d},{0x292480,0x4b04f90a},{0x29248c,0xf8440000},
                {0x2924fc,0xd8480000},{0x292500,0xd8490010},{0x292504,0xd84a0020},{0x292508,0xd84b0030},{0x29250c,0x4be141bc},{0x292510,0x4be148bd},
                {0x292514,0x4be150be},{0x292518,0x4be05c8b},{0x29251c,0xf9040000},{0x292520,0xfa410000},{0x292524,0xfa220000},{0x292528,0xfa060000},
                {0x29252c,0xf8670000},{0x292534,0xf8520000},{0x2925a0,0xf9040000},{0x2925a4,0xfa410000},{0x2925a8,0xfa220000},{0x2925ac,0xfa060000},
                {0x2925b0,0xf8670000},{0x292640,0xf9040000},{0x292644,0xfa410000},{0x292648,0xfa220000},{0x29264c,0xfa060000},{0x292650,0xf8670000},
                {0x292688,0xd8810000},{0x292698,0x48a21800},{0x29269c,0x4be40b3c},{0x2926b8,0xd8420000},{0x2926bc,0x4be111ac},{0x2926c0,0x4be1133c},
                {0x2926c4,0x4bc007c3},{0x2926c8,0x4bc631ea},{0x2926cc,0x4b07383d},{0x2926d0,0x4b07f9ca},{0x2926d4,0x4a6703be},{0x2926d8,0x4a0003bf},
                {0x2926dc,0x4bc0321c},{0x2926e0,0x4bc022bc},{0x2926e4,0x4bc030bf},{0x2926e8,0x4bc34108},{0x2926ec,0xf8440000},{0x2926f0,0x4bc4d6af},
                {0x2926f4,0x4bc4deeb},{0x292728,0xd8810000},{0x292738,0x48a21800},{0x29273c,0x4be40b3c},{0x292758,0xd8420000},{0x29275c,0x4be111ac},
                {0x292760,0x4be1133c},{0x292764,0x4bc007c3},{0x292768,0x4bc631ea},{0x29276c,0x4b07383d},{0x292770,0x4b07f9ca},{0x292774,0x4a6703be},
                {0x292778,0x4a0003bf},{0x29277c,0x4bc0319c},{0x292780,0x4bc022bc},{0x292784,0x4bc33108},{0x292788,0xf8440000},{0x29278c,0x4bc4d6af},
                {0x292790,0x4bc4deeb},{0x2927c8,0xd8810000},{0x2927d8,0x48a21800},{0x2927dc,0x4be40b3c},{0x2927f8,0xd8420000},{0x2927fc,0x4be111ac},
                {0x292800,0x4be1133c},{0x292804,0x4bc022bc},{0x292808,0x4bc33108},{0x29280c,0xf8440000},{0x292810,0x4bc4d6af},{0x292814,0x4bc4deeb},
            };
            for(const auto &[pc,w]:words){write(y,pc,w);write(x,pc,w);const uint32_t copy=pc<0x2921a8?pc+0x28ff10u:pc+0x28ff20u;write(y,copy,w);write(x,copy,w);}
            constexpr uint32_t kindStores[5][5]={{0x292360,0x292364,0x292368,0x29236c,0x292370},{0x2923d8,0x2923dc,0x2923e0,0x2923e4,0x2923e8},
                {0x292464,0x29246c,0x292470,0x292474,0x292478},{0x2925a0,0x2925a4,0x2925a8,0x2925ac,0x2925b0},{0x292640,0x292644,0x292648,0x29264c,0x292650}};
            constexpr uint32_t kind5Stores[5]={0x29251c,0x292520,0x292524,0x292528,0x29252c};
            const uint32_t S7=frame-0x170;unsigned plainCases=0,plainPoints=0;
            const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};
            for(unsigned seed=0;seed<120;++seed){
                // Odd seeds run mod037's copy 5220f0 (the same words 290010 / 290020 higher, from the particle loads on; its records
                // are 0xb0 apart, the plain ones 0x80).
                const auto go=[&](uint32_t pc){run(seed&1?(pc<0x2921a8?pc+0x28ff10u:pc+0x28ff20u):pc);};
                uint32_t state=seed*2246822519u+31;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
                const auto value=[&](unsigned lo=105,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
                const auto vec=[&](uint32_t at){for(unsigned i=0;i<4;++i)both(at+4*i,value());};
                const uint32_t dt=value(118,6)&0x7fffffffu;both(0x3636e8,dt);vec(E+0xc0);both(E+0x54,value(122,6));
                both(E+0x14,B);both(E+0x68,T);
                for(unsigned i=0;i<4;++i)vec(E+0x80+16*i);for(unsigned i=0;i<16;++i)vec(T+16*i);
                for(uint32_t at=B;at<B+0xb0*12;at+=16)vec(at);for(uint32_t at=O;at<O+0x30*8;at+=16)vec(at);
                vec(S7+0x140);vec(S7+0x150);
                const auto random=[&](unsigned r,uint32_t low){m.r[r].uw[0]=low;for(unsigned i=1;i<4;++i)m.r[r].uw[i]=rnd();};
                m=R5900Context{};m.r[29].uw[0]=S7;m.r[21].uw[0]=E;
                random(2,dt);go(0x292084);m.r[2].uw[0]=E+0xc0;go(0x29208c);go(0x2920c8);
                for(unsigned i=0;i<4;++i)both(S7+0x160+4*i,0x437f0000u);m.r[2].uw[0]=S7+0x160;go(0x2920d0);
                const unsigned kind=seed%6,trail=(seed/6)%4,rows=(seed/3)%3,n=2+seed%3;
                for(unsigned k=0;k<3;++k){
                    const unsigned index=seed%4+3*k;const uint32_t rec=B+index*(seed&1?0xb0u:0x80u),out=O+(k%2)*0x30*4;
                    m.r[20].uw[0]=index;m.r[18].uw[0]=rec+0x10;go(0x2921a8);m.r[17].uw[0]=rec+0x30;go(0x2921b0);m.r[8].uw[0]=rec+0x50;go(0x2921b8);
                    m.r[22].uw[0]=rec+0x40;go(0x2921c0);m.r[16].uw[0]=rec+0x20;go(0x2921c8);m.r[3].uw[0]=rec+0x60;go(0x2921d0);m.r[2].uw[0]=rec+0x70;go(0x2921d8);
                    for(unsigned j=0;j<rows;++j){const unsigned t1=j+seed%5;m.r[9].uw[0]=t1;m.r[4].uw[0]=T+16*t1;go(0x292268);
                        const auto fraction=value(115,8)&0x7fffffffu;m.f[1]=std::bit_cast<float>(fraction);random(4,fraction);go(0x292274);go(0x292278);go(0x29227c);}
                    for(uint32_t pc=0x2922b4;pc<=0x2922f4;pc+=4)go(pc);
                    m.r[23].uw[0]=out;go(0x2922f8);go(0x2922fc);
                    const unsigned which=kind%6;   // 0..4: kinds 1, 3, 2, 6, default; 5: kind 5
                    if(which==5){m.r[2].uw[0]=E+0x80;for(uint32_t pc=0x2924fc;pc<=0x292518;pc+=4)go(pc);
                        for(unsigned i=0;i<5;++i)go(kind5Stores[i]);m.r[2].uw[0]=S7+0x140;go(0x292534);}
                    else{const auto &st=kindStores[which];
                        if(which==2)go(0x292460);
                        for(unsigned i=0;i<5;++i){go(st[i]);if(which==2 && i==0)go(0x292468);}
                        if(which==2){go(0x29247c);go(0x292480);m.r[2].uw[0]=S7+0x150;go(0x29248c);}}
                    if(trail){
                        const uint32_t head=trail==2?0x292688:trail==1?0x292728:0x2927c8,first=trail==2?0x2926b8:trail==1?0x292758:0x2927f8,last=trail==2?0x2926f4:trail==1?0x292790:0x292814;
                        m.r[4].uw[0]=out;go(head);random(2,read<uint32_t>(y,E+0x54));go(head+0x10);go(head+0x14);
                        for(unsigned i=1;i<n;++i){m.r[3].uw[0]=i;m.r[2].uw[0]=out+i*0x30;for(uint32_t pc=first;pc<=last;pc+=4)go(pc);++plainPoints;}
                    }
                }
                check(!std::memcmp(x.memory.hostPointer(B,0xb0*12),y.memory.hostPointer(B,0xb0*12),0xb0*12));
                check(!std::memcmp(x.memory.hostPointer(O,0x30*8),y.memory.hostPointer(O,0x30*8),0x30*8));
                check(!std::memcmp(x.memory.hostPointer(S7+0x140,0x20),y.memory.hostPointer(S7+0x140,0x20),0x20));
                const auto box=now.particles.bounds(frame,E);
                for(unsigned i=0;i<3;++i)check(std::bit_cast<uint32_t>(box.minimum[i])==o.vu0_vf[26].u[i] && std::bit_cast<uint32_t>(box.maximum[i])==o.vu0_vf[27].u[i]);
                plainCases+=3;
            }
            // A wrong record (index 2 at record 1) rejects; the copy 2929e0 shares the sites' roles 0x900 / its own addresses.
            bool refused=false;m=R5900Context{};m.r[29].uw[0]=S7;m.r[21].uw[0]=E;m.r[2].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x292084));
            m.r[2].uw[0]=E+0xc0;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x29208c) && vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2920c8));
            m.r[2].uw[0]=S7+0x160;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2920d0));
            m.r[20].uw[0]=2;m.r[18].uw[0]=B+0x80+0x10;
            try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2921a8);}catch(const std::runtime_error &){refused=true;}check(refused);
            write(y,0x2922b4,uint32_t(0));check(!vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2922b4));
            std::printf("%u plain emitter particles (%u trail points, six store kinds, curves, three trail kinds) match the VU0 reference\n",plainCases,plainPoints);}
        // mod001 291140, the slim emitter (the plain emitter for records of 0x60 bytes: no colour, rate or change; frame 0x150,
        // index s3, output s4): its constants, the four loads, curves, the main step, output, the three stores of each +d0 kind
        // and the three trails, against the same VU0 reference.
        {const std::pair<uint32_t,uint32_t> words[]={
                {0x2910e0,0x48a22800},{0x2910e8,0xd8540000},{0x2911c0,0xda210000},{0x2911c8,0xda020000},{0x2911d0,0xd9040000},{0x2911d8,0xdac30000},
                {0x291268,0xd84b0000},{0x291274,0x48a26000},{0x291278,0x4bc00abc},{0x29127c,0x4bcc5848},{0x2912b4,0x4bc00abc},{0x2912b8,0x4bc0a0bf},
                {0x2912bc,0x4bc51048},{0x2912c0,0x4bc022bc},{0x2912c4,0x4bc51108},{0x2912c8,0x4bc012bc},{0x2912cc,0x4bc51888},{0x2912d0,0x4a251084},
                {0x2912d4,0x4a252100},{0x2912e4,0x4bc1d6af},{0x2912e8,0x4bc1deeb},{0x2912ec,0xfa810000},{0x291348,0xf9040000},{0x29134c,0xfa210000},
                {0x291350,0xfa020000},{0x2913b8,0x4bc007c3},{0x2913bc,0xf9040000},{0x2913c0,0x4bc4212a},{0x2913c4,0xfa210000},{0x2913c8,0xfa020000},
                {0x2913cc,0x4b04203d},{0x2913d0,0x4b04f90a},{0x2913dc,0xf8440000},{0x29144c,0xd8480000},{0x291450,0xd8490010},{0x291454,0xd84a0020},
                {0x291458,0xd84b0030},{0x29145c,0x4be141bc},{0x291460,0x4be148bd},{0x291464,0x4be150be},{0x291468,0x4be05c8b},{0x291470,0xf9040000},
                {0x291474,0xfa210000},{0x291478,0xfa020000},{0x29147c,0xf8520000},{0x2914e8,0xf9040000},{0x2914ec,0xfa210000},{0x2914f0,0xfa020000},
                {0x291580,0xf9040000},{0x291584,0xfa210000},{0x291588,0xfa020000},{0x2915c0,0xd8810000},{0x2915d0,0x48a21800},{0x2915d4,0x4be40b3c},
                {0x2915f0,0xd8420000},{0x2915f4,0x4be111ac},{0x2915f8,0x4be1133c},{0x2915fc,0x4bc007c3},{0x291600,0x4bc631ea},{0x291604,0x4b07383d},
                {0x291608,0x4b07f9ca},{0x29160c,0x4a6703be},{0x291610,0x4a0003bf},{0x291614,0x4bc0321c},{0x291618,0x4bc022bc},{0x29161c,0x4bc030bf},
                {0x291620,0x4bc34108},{0x291624,0xf8440000},{0x291628,0x4bc4d6af},{0x29162c,0x4bc4deeb},{0x291660,0xd8810000},{0x291670,0x48a21800},
                {0x291674,0x4be40b3c},{0x291690,0xd8420000},{0x291694,0x4be111ac},{0x291698,0x4be1133c},{0x29169c,0x4bc007c3},{0x2916a0,0x4bc631ea},
                {0x2916a4,0x4b07383d},{0x2916a8,0x4b07f9ca},{0x2916ac,0x4a6703be},{0x2916b0,0x4a0003bf},{0x2916b4,0x4bc0319c},{0x2916b8,0x4bc022bc},
                {0x2916bc,0x4bc33108},{0x2916c0,0xf8440000},{0x2916c4,0x4bc4d6af},{0x2916c8,0x4bc4deeb},{0x291700,0xd8810000},{0x291710,0x48a21800},
                {0x291714,0x4be40b3c},{0x291730,0xd8420000},{0x291734,0x4be111ac},{0x291738,0x4be1133c},{0x29173c,0x4bc022bc},{0x291740,0x4bc33108},
                {0x291744,0xf8440000},{0x291748,0x4bc4d6af},{0x29174c,0x4bc4deeb},
            };
            for(const auto &[pc,w]:words){write(y,pc,w);write(x,pc,w);}
            constexpr uint32_t kindStores[4][3]={{0x291348,0x29134c,0x291350},{0x2913bc,0x2913c4,0x2913c8},{0x2914e8,0x2914ec,0x2914f0},{0x291580,0x291584,0x291588}};
            constexpr uint32_t mainBlock[11]={0x2912b4,0x2912b8,0x2912bc,0x2912c0,0x2912c4,0x2912c8,0x2912cc,0x2912d0,0x2912d4,0x2912e4,0x2912e8};
            const uint32_t S5=frame-0x150;unsigned slimCases=0,slimPoints=0;
            const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};
            for(unsigned seed=0;seed<100;++seed){
                uint32_t state=seed*2654435761u+17;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
                const auto value=[&](unsigned lo=105,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
                const auto vec=[&](uint32_t at){for(unsigned i=0;i<4;++i)both(at+4*i,value());};
                const uint32_t dt=value(118,6)&0x7fffffffu;both(0x3636e8,dt);vec(E+0xc0);both(E+0x54,value(122,6));
                both(E+0x14,B);both(E+0x68,T);
                for(unsigned i=0;i<4;++i)vec(E+0x80+16*i);for(unsigned i=0;i<16;++i)vec(T+16*i);
                for(uint32_t at=B;at<B+0x60*12;at+=16)vec(at);for(uint32_t at=O;at<O+0x30*8;at+=16)vec(at);
                vec(S5+0x130);vec(S5+0x140);
                const auto random=[&](unsigned r,uint32_t low){m.r[r].uw[0]=low;for(unsigned i=1;i<4;++i)m.r[r].uw[i]=rnd();};
                m=R5900Context{};m.r[29].uw[0]=S5;m.r[21].uw[0]=E;
                random(2,dt);run(0x2910e0);m.r[2].uw[0]=E+0xc0;run(0x2910e8);
                const unsigned kind=seed%5,trail=(seed/5)%4,rows=(seed/3)%3,n=2+seed%3;
                for(unsigned k=0;k<3;++k){
                    const unsigned index=seed%4+3*k;const uint32_t rec=B+index*0x60,out=O+(k%2)*0x30*4;
                    m.r[19].uw[0]=index;m.r[17].uw[0]=rec+0x10;run(0x2911c0);m.r[16].uw[0]=rec+0x30;run(0x2911c8);m.r[8].uw[0]=rec+0x50;run(0x2911d0);
                    m.r[22].uw[0]=rec+0x40;run(0x2911d8);
                    for(unsigned j=0;j<rows;++j){const unsigned a1=j+seed%5;m.r[5].uw[0]=a1;m.r[2].uw[0]=T+16*a1;run(0x291268);
                        const auto fraction=value(115,8)&0x7fffffffu;m.f[1]=std::bit_cast<float>(fraction);random(2,fraction);run(0x291274);run(0x291278);run(0x29127c);}
                    for(const auto pc:mainBlock)run(pc);
                    m.r[20].uw[0]=out;run(0x2912ec);
                    if(kind==4){m.r[2].uw[0]=E+0x80;for(uint32_t pc=0x29144c;pc<=0x291468;pc+=4)run(pc);
                        for(uint32_t pc=0x291470;pc<=0x291478;pc+=4)run(pc);m.r[2].uw[0]=S5+0x130;run(0x29147c);}
                    else{const auto &st=kindStores[kind];
                        if(kind==1)run(0x2913b8);
                        for(unsigned i=0;i<3;++i){run(st[i]);if(kind==1 && i==0)run(0x2913c0);}
                        if(kind==1){run(0x2913cc);run(0x2913d0);m.r[2].uw[0]=S5+0x140;run(0x2913dc);}}
                    if(trail){
                        const uint32_t head=trail==2?0x2915c0:trail==1?0x291660:0x291700,first=trail==2?0x2915f0:trail==1?0x291690:0x291730,last=trail==2?0x29162c:trail==1?0x2916c8:0x29174c;
                        m.r[4].uw[0]=out;run(head);random(2,read<uint32_t>(y,E+0x54));run(head+0x10);run(head+0x14);
                        for(unsigned i=1;i<n;++i){m.r[3].uw[0]=i;m.r[2].uw[0]=out+i*0x30;for(uint32_t pc=first;pc<=last;pc+=4)run(pc);++slimPoints;}
                    }
                }
                check(!std::memcmp(x.memory.hostPointer(B,0x60*12),y.memory.hostPointer(B,0x60*12),0x60*12));
                check(!std::memcmp(x.memory.hostPointer(O,0x30*8),y.memory.hostPointer(O,0x30*8),0x30*8));
                check(!std::memcmp(x.memory.hostPointer(S5+0x130,0x20),y.memory.hostPointer(S5+0x130,0x20),0x20));
                const auto box=now.particles.bounds(frame,E);
                for(unsigned i=0;i<3;++i)check(std::bit_cast<uint32_t>(box.minimum[i])==o.vu0_vf[26].u[i] && std::bit_cast<uint32_t>(box.maximum[i])==o.vu0_vf[27].u[i]);
                slimCases+=3;
            }
            // A wrong record (index 2 at record 1) rejects; another word at a site is not this emitter.
            bool refused=false;m=R5900Context{};m.r[29].uw[0]=S5;m.r[21].uw[0]=E;m.r[2].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2910e0));
            m.r[2].uw[0]=E+0xc0;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2910e8));
            m.r[19].uw[0]=2;m.r[17].uw[0]=B+0x60+0x10;
            try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2911c0);}catch(const std::runtime_error &){refused=true;}check(refused);
            write(y,0x2912b4,uint32_t(0));check(!vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x2912b4));
            std::printf("%u slim emitter particles (%u trail points, five store kinds, curves, three trail kinds) match the VU0 reference\n",slimCases,slimPoints);}
        // mod037 516830, the linear emitter step (a leaf under the driver: frame = sp): dt, then per particle of 0x60 bytes
        // P.xyz = p + v dt to the output and back to the record, against the VU0 reference.
        {const std::pair<uint32_t,uint32_t> words[]={{0x51bb70,0x48ac2800},{0x51bbe0,0xd9810000},{0x51bbe8,0xd9620000},{0x51bbec,0x4bc00abc},
                {0x51bbf0,0x4bc51048},{0x51bc00,0xf8c10000},{0x51bc0c,0xf9810000}};
            for(const auto &[pc,w]:words){write(y,pc,w);write(x,pc,w);}
            const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};unsigned linearCases=0;
            for(unsigned seed=0;seed<64;++seed){
                uint32_t state=seed*362437u+101;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
                const auto value=[&](unsigned lo=105,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
                const uint32_t dt=value(118,6)&0x7fffffffu;both(0x3636e8,dt);both(E+0x14,B);
                for(uint32_t at=B;at<B+0x60*12;at+=4)both(at,value());for(uint32_t at=O;at<O+0x30*8;at+=4)both(at,value());
                m=R5900Context{};m.r[29].uw[0]=frame;m.r[4].uw[0]=E;m.r[12].uw[0]=dt;for(unsigned i=1;i<4;++i)m.r[12].uw[i]=rnd();run(0x51bb70);
                for(unsigned k=0;k<4;++k){const unsigned index=seed%5+2*k;const uint32_t rec=B+index*0x60,out=O+0x30*k;
                    m.r[10].uw[0]=index;m.r[12].uw[0]=rec+0x10;m.r[11].uw[0]=rec+0x30;m.r[6].uw[0]=out;
                    for(uint32_t pc:{0x51bbe0u,0x51bbe8u,0x51bbecu,0x51bbf0u,0x51bc00u,0x51bc0cu})run(pc);++linearCases;}
                check(!std::memcmp(x.memory.hostPointer(B,0x60*12),y.memory.hostPointer(B,0x60*12),0x60*12));
                check(!std::memcmp(x.memory.hostPointer(O,0x30*8),y.memory.hostPointer(O,0x30*8),0x30*8));}
            // Another record index for the loaded address, or a store before the arithmetic, is refused.
            m=R5900Context{};m.r[29].uw[0]=frame;m.r[4].uw[0]=E;m.r[12].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x51bb70));
            m.r[10].uw[0]=3;m.r[12].uw[0]=B+2*0x60+0x10;bool refused=false;
            try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x51bbe0);}catch(const std::runtime_error &){refused=true;}check(refused);
            m=R5900Context{};m.r[29].uw[0]=frame;m.r[4].uw[0]=E;m.r[12].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x51bb70));
            m.r[10].uw[0]=1;m.r[12].uw[0]=B+0x60+0x10;m.r[11].uw[0]=B+0x60+0x30;check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x51bbe0));refused=false;
            try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x51bc00);}catch(const std::runtime_error &){refused=true;}check(refused);
            std::printf("%u linear emitter particles match the VU0 reference; 2 refusals\n",linearCases);}
        // mod001 23f3f0, the general emitter's frame clock: vf3.x = dt, then per particle clock +140
        // += rate +150 * dt (.xyz) to the output's +20 and back, in both branches, against the reference.
        {const std::pair<uint32_t,uint32_t> clock[]={{0x23f37c,0x48b01800},
            {0x23f428,0xda810000},{0x23f430,0xda020000},{0x23f544,0x4bc00abc},{0x23f548,0x4bc31048},{0x23f554,0xfa010000},{0x23f55c,0xfa810000},
            {0x23f630,0xda810000},{0x23f634,0xda020000},{0x23f754,0x4bc00abc},{0x23f758,0x4bc31048},{0x23f764,0xfa010000},{0x23f76c,0xfa810000}};
        for(const auto &[pc,w]:clock){write(y,pc,w);write(x,pc,w);}
        const auto both=[&](uint32_t at,uint32_t v){write(y,at,v);write(x,at,v);};unsigned clockCases=0;
        for(unsigned seed=0;seed<64;++seed){
            uint32_t state=seed*2654435761u+3;const auto rnd=[&](){state=state*1664525u+1013904223u;return state>>8;};
            const auto value=[&](unsigned lo=105,unsigned span=40){return (rnd()&0x807fffffu)|((lo+rnd()%span)<<23);};
            const uint32_t dt=value(118,6)&0x7fffffffu;both(0x3636e8,dt);both(E+0x14,B);
            for(uint32_t at=B;at<B+0x170*10;at+=4)both(at,value());for(uint32_t at=O;at<O+0x30*8;at+=4)both(at,value());
            m=R5900Context{};m.r[4].uw[0]=E;m.r[16].uw[0]=dt;for(unsigned i=1;i<4;++i)m.r[16].uw[i]=rnd();run(0x23f37c);
            const uint32_t base=seed&1?0x23f630:0x23f428,math=seed&1?0x23f754:0x23f544;
            for(unsigned k=0;k<3;++k){const unsigned index=seed%4+2*k;const uint32_t rec=B+index*0x170;
                m.r[15].uw[0]=index;m.r[20].uw[0]=rec+0x140;m.r[16].uw[0]=rec+0x150;run(base);run(base+(seed&1?4:8));
                m.r[15].uw[0]=index+1;m.r[6].uw[0]=O+k*0x30;m.r[16].uw[0]=O+k*0x30+0x20;run(math);run(math+4);run(math+0x10);run(math+0x18);++clockCases;}
            check(!std::memcmp(x.memory.hostPointer(B,0x170*10),y.memory.hostPointer(B,0x170*10),0x170*10));
            check(!std::memcmp(x.memory.hostPointer(O,0x30*8),y.memory.hostPointer(O,0x30*8),0x30*8));
        }
        m=R5900Context{};m.r[4].uw[0]=E;m.r[16].uw[0]=read<uint32_t>(y,0x3636e8)^1;bool refused=false;
        try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x23f37c);}catch(const std::runtime_error &){refused=true;}check(refused);
        refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x23f544);}catch(const std::runtime_error &){refused=true;}check(refused);
        m.r[16].uw[0]=read<uint32_t>(y,0x3636e8);check(vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x23f37c));
        m.r[15].uw[0]=1;m.r[20].uw[0]=B+0x140;refused=false;try{vp2s::nativeMathInstruction(y.memory.flat(),&m,&y,0x23f428);}catch(const std::runtime_error &){refused=true;}check(refused);
        std::printf("%u general emitter clock particles (both branches) match the VU0 reference\n",clockCases);}
        now.particles=vp2s::NativeParticles{};
    }
    {auto &rt=b.runtime();initialize(rt,0);now.particles=vp2s::NativeParticles{};now.assets=vp2s::NativeAssets{};
        R5900Context c{};c.pc=0x22e9dc;c.r[21].uw[0]=0x180000;c.r[29].uw[0]=0x1fff000;write(rt,0x1fff0e0,uint32_t(0x1fff20));
        auto invoke=[&](uint32_t pc){const auto result=vp2s::nativeParticleInstruction(&c,&rt,pc);check(result.has_value());return *result;};
        auto reject=[&](uint32_t pc){const auto before=c;const auto fp=_mm_getcsr();const auto count=now.particles.outstanding();std::vector<uint8_t> ram(rt.memory.flat(),rt.memory.flat()+bozo::kFlatBytes);bool bad=false;
            try{invoke(pc);}catch(const std::runtime_error &){bad=true;}check(bad && _mm_getcsr()==fp && count==now.particles.outstanding() && !std::memcmp(&before,&c,sizeof(c)) && !std::memcmp(ram.data(),rt.memory.flat(),ram.size()));};
        reject(0x22ed88);c.pc=0x16ff00;reject(0x22e9e0);c.pc=0x22e9dc;
        write(rt,0x180aff,uint8_t(5));reject(0x22e9e0);write(rt,0x180aff,uint8_t(3));   // mode 5 (VU1 image 8) is unported; 2 is produced as 4
        write(rt,0x180aa4,uint32_t(0x1fff00));reject(0x22e9e0);write(rt,0x180aa4,uint32_t(0x21ff00));
        write(rt,0x1fff0e0,uint32_t(0x1fff30));reject(0x22e9e0);write(rt,0x1fff0e0,uint32_t(0x1fff20));
        check(invoke(0x22e9e0));reject(0x22e9e0);reject(0x22efa0);
        {const auto context=c;const auto frame=c.r[29].uw[0],fp=_mm_getcsr();const std::array<float,4> earlier{10,20,30,0};
            now.particles.includePoint(frame,0x190000,earlier);bool missing=false;
            try{now.particles.bounds(frame,0x190000);}catch(const std::runtime_error &){missing=true;}check(missing && _mm_getcsr()==fp);
            const std::array<uint32_t,4> minimum{0x7f800000,0x7f800000,0x7f800000,0x7fa01234},maximum{0xff800000,0xff800000,0xff800000,0x3f000000};
            write(rt,0x3633c0,minimum);write(rt,0x3633e0,maximum);c.r[3].uw[0]=0x3633c0;c.r[2].uw[0]=0x3633e0;
            reject(0x22eba0);check(invoke(0x22eb9c));reject(0x22eb9c);check(invoke(0x22eba0));
            now.particles.includePoint(frame,0x190000,{std::bit_cast<float>(0x80000000u),1,2,0});now.particles.includePoint(frame,0x190000,{0,0,3,0});
            const auto box=now.particles.bounds(frame,0x190000);check(std::bit_cast<uint32_t>(box.minimum[0])==0x80000000 && std::bit_cast<uint32_t>(box.maximum[0])==0x80000000);
            check(box.minimum[1]==0 && box.maximum[1]==1 && box.minimum[2]==2 && box.maximum[2]==3 && std::bit_cast<uint32_t>(box.minimum[3])==0x7fa01234 && box.maximum[3]==.5f);
            // PS2 float rules (user 2026-11-24 for battle 0x54): exponent 255 is a number, ordered by sign and magnitude and
            // kept bit for bit; a denormal reads as zero (its sign kept).
            const auto keep=now.particles;   // the later sphere checks use the narrow box
            now.particles.includePoint(frame,0x190000,{5,std::bit_cast<float>(0x7fc01234u),6,0});
            now.particles.includePoint(frame,0x190000,{std::bit_cast<float>(0x80000001u),std::bit_cast<float>(0xffc01234u),std::bit_cast<float>(0x00000005u),0});
            const auto wide=now.particles.bounds(frame,0x190000);
            check(std::bit_cast<uint32_t>(wide.minimum[0])==0x80000000 && wide.maximum[0]==5 && std::bit_cast<uint32_t>(wide.minimum[1])==0xffc01234 &&
                std::bit_cast<uint32_t>(wide.maximum[1])==0x7fc01234 && wide.minimum[2]==0 && wide.maximum[2]==6 && _mm_getcsr()==fp);now.particles=keep;c=context;
        }
        c.r[16].uw[0]=0x70000000;c.r[2].uw[0]=3;c.r[18].uw[0]=1;c.r[5].uw[0]=11;c.r[4].uw[0]=176;c.r[3].uw[0]=0x1fff20;c.r[19].uw[0]=1;
        for(unsigned i=0;i<44;++i)write(rt,0x70000000+i*4,uint32_t(0x12340000+i));
        write(rt,0x70000010,uint32_t(3));write(rt,0x70000014,uint32_t(11));write(rt,0x70000018,uint32_t(1));
        reject(0x22ed94);c.r[16].uw[0]+=0xa00;reject(0x22ed88);c.r[16].uw[0]-=0xa00;
        c.r[19].uw[0]=2;reject(0x22ed88);c.r[19].uw[0]=1;c.r[5].uw[0]=10;reject(0x22ed88);c.r[5].uw[0]=11;
        write(rt,0x180aa4,uint32_t(0x21ff10));reject(0x22ed88);write(rt,0x180aa4,uint32_t(0x21ff00));
        write(rt,0x70000010,uint32_t(4));reject(0x22ed88);write(rt,0x70000010,uint32_t(3));
        now.assets.discRead(0x1fff00,1,99);check(now.assets.origin(0x1fff20).has_value());check(invoke(0x22ed88));
        check(!now.assets.origin(0x1fff20).has_value() && now.assets.origin(0x1fff00).has_value());
        check(!std::memcmp(rt.memory.hostPointer(0x1fff20,176),rt.memory.hostPointer(0x70000000,176),176));
        reject(0x22ed88);reject(0x22ed9c);
        for(uint32_t pc:{0x22ed94u,0x22ed9cu,0x22eda4u})check(invoke(pc));reject(0x22edbc);
        write(rt,0x1fff0e0,uint32_t(0x1fffd0));check(invoke(0x22edbc));reject(0x22edbc);
        write(rt,0x180ac0,uint32_t(1));write(rt,0x180abc,uint32_t(3));write(rt,0x190004,uint8_t(1));
        c.pc=0x22eec8;c.r[2].uw[0]=0x180a60;write(rt,0x1fff0f0,.25f);
        c.r[2].uw[0]+=16;reject(0x22ef18);c.r[2].uw[0]-=16;
        // An exponent-255 padding is a PS2 number now (user 2026-11-24, "PS2 float rules"): no longer a refusal case.
        c.pc=0x16ff00;reject(0x22ef18);c.pc=0x22eec8;
        check(invoke(0x22ef18));reject(0x22ef18);
        check(read<uint32_t>(rt,0x180a4c)==0x7fa01234);
        check(read<float>(rt,0x180a64)==.5f && read<float>(rt,0x180a68)==2.5f);
        check(read<float>(rt,0x180a6c)==float(std::sqrt(1.1875)));
        write(rt,0x180af9,uint8_t(1));
        check(!invoke(0x22efa0) && now.particles.outstanding()==0);reject(0x22ed88);
        // Reusing the same frame with a fresh buffer selection is valid.
        c.pc=0x22e9dc;c.r[30].uw[0]=1;write(rt,0x1fff0e0,uint32_t(0x21ff20));check(invoke(0x22e9e0));
        now.particles=vp2s::NativeParticles{};
        c.r[30].uw[0]=0;write(rt,0x180af9,uint8_t(0));write(rt,0x180aa4,uint32_t(0x1fff40));write(rt,0x1fff0e0,uint32_t(0x1fff20));
        check(invoke(0x22e9e0));c.r[3].uw[0]=0x1fff20;reject(0x22ed88);now.particles=vp2s::NativeParticles{};
    }
    std::printf("%u complete particle producers,%u chunks,%u points; full CPU/RAM/FP, both buffers, scratch/RAM frames, four modes/FTZ/DAZ; no device or VU execution\n",callers,chunks,points);
    return 0;
}catch(const std::exception &e){std::fprintf(stderr,"%s\n",e.what());return 1;}}
