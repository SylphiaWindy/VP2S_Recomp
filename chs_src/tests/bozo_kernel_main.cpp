// Native SDK boundary tests: no game instructions, firmware image or device model.
#include "native_kernel.h"
#include "native_assets.h"
#include "bozo/ee/dispatcher.h"
#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <vector>
#include <source_location>
#include <string>

namespace {
void require(bool condition,std::source_location at=std::source_location::current()) { if(!condition) throw std::runtime_error("native kernel boundary mismatch at line "+std::to_string(at.line())); }
template<class Fn> void rejected(Fn fn) {
    bool failed=false;
    try { fn(); } catch(const std::runtime_error &) { failed=true; }
    require(failed);
}
class Host final : public bozo::ee::Host,public vp2s::AssetOwner {
public:
    unsigned callbacks=0;
    vp2s::NativeAssets assets;
    vp2s::NativeAssets &nativeAssets() override { return assets; }
    void kernelCallBegin(bozo::ee::Dispatcher &,R5900Context *ctx,uint32_t,uint32_t kind)override{
        try{vp2s::validateNativeKernelCall(ctx,kind);}catch(...){++callbacks;throw;}
    }
    void libraryCall(bozo::ee::Dispatcher &,R5900Context *,uint32_t) override { ++callbacks; throw std::runtime_error("unexpected library call"); }
    void vu0Microprogram(bozo::ee::Dispatcher &,R5900Context *,uint32_t) override { ++callbacks; throw std::runtime_error("unexpected VU call"); }
    void ioRead(bozo::ee::Dispatcher &,R5900Context *,uint32_t,uint32_t,uint64_t[2]) override { ++callbacks; throw std::runtime_error("unexpected device read"); }
    void ioWrite(bozo::ee::Dispatcher &,R5900Context *,uint32_t,uint32_t,const uint64_t[2]) override { ++callbacks; throw std::runtime_error("unexpected device write"); }
    void fault(bozo::ee::Dispatcher &,R5900Context *,const std::string &what) override { ++callbacks; throw std::runtime_error(what); }
};
void bind(bozo::ee::Dispatcher &d,unsigned mask) {
    if(mask&1) d.bindKernelCall(0x136fd0,bozo::ee::KernelCall::GetThreadId);
    if(mask&2) d.bindKernelCall(0x1370e0,bozo::ee::KernelCall::CreateSema);
    if(mask&4) d.bindKernelCall(0x137360,bozo::ee::KernelCall::FlushCache);
}
}
int main() {
    try {
        Host host;
        bozo::ee::Dispatcher d(host);
        auto &rt=d.runtime();
        R5900Context ctx;
        ctx.pc=0x141348; ctx.r[31].uw[0]=0x141470;
        rejected([&]{vp2s::initNativeSyscallServices(nullptr,&ctx,&rt);});
        bind(d,7);
        rejected([&]{vp2s::initNativeSyscallServices(nullptr,&ctx,&rt);}); // no boot
        ctx.pc=0x141938;
        rejected([&]{vp2s::retireAlarmFirmwareInstaller(nullptr,&ctx,&rt);});
        d.boot(0x100000,0x1fffff0);
        {
            Host h; bozo::ee::Dispatcher missing(h);
            bind(missing,3); missing.boot(0x100000,0x1fffff0);
            rejected([&]{vp2s::retireAlarmFirmwareInstaller(nullptr,&ctx,&missing.runtime());});
        }
        ctx.pc=0x141348;
        for(unsigned mask=0;mask<7;++mask) {
            Host h; bozo::ee::Dispatcher missing(h);
            bind(missing,mask); missing.boot(0x100000,0x1fffff0);
            rejected([&]{vp2s::initNativeSyscallServices(nullptr,&ctx,&missing.runtime());});
        }
        auto &k=d.kernel();
        {
            auto &frame=k.thread(1)->top();auto &c=frame.ctx;
            k.threadSetup(0x1fefff0,0x10000,0);k.useOwnedHandlerStacks();
            c.r[17].uw[0]=c.r[29].uw[0];c.r[8].uw[0]=0x70003ff0;
            const auto original=c;
            vp2s::nativeWorkStack(&c,&rt,0x2bef00);
            require(frame.parkedStack==c.r[29].uw[0] && !std::memcmp(&c,&original,sizeof(c)));
            rejected([&]{vp2s::nativeWorkStack(&c,&rt,0x2bef00);});
            c.r[29].sd[0]=0x70003ff0; // original move SP,t0
            bozo::ee::QueuedHandler h;h.pc=0x155000;k.queue(h);
            require(k.stackHandler(*k.thread(1)).sp==0x1ffff70);
            k.endHandler(*k.thread(1));
            rejected([&]{vp2s::nativeWorkStack(&ctx,&rt,0x2bef18);});
            const auto work=c;
            vp2s::nativeWorkStack(&c,&rt,0x2bef18);
            require(frame.parkedStack==0 && !std::memcmp(&c,&work,sizeof(c)));
            c.r[29].sd[0]=c.r[17].sd[0]; // original move SP,s1
            rejected([&]{vp2s::nativeWorkStack(&c,&rt,0x2bef18);});
            // mod028's copy around 47cdf0 (47ddb8 / 47ddc4), word-checked.
            rejected([&]{vp2s::nativeWorkStack(&c,&rt,0x483248);});   // not the battle's words
            const uint32_t entry=0x0100e821,back=0x0220e821;std::memcpy(rt.memory.hostPointer(0x483248,4),&entry,4);std::memcpy(rt.memory.hostPointer(0x483254,4),&back,4);
            vp2s::nativeWorkStack(&c,&rt,0x483248);require(frame.parkedStack==c.r[29].uw[0]);
            c.r[29].sd[0]=0x70003ff0;
            {bozo::ee::QueuedHandler h2;h2.pc=0x155000;k.queue(h2);}
            require(k.stackHandler(*k.thread(1)).sp==0x1ffff70);k.endHandler(*k.thread(1));
            vp2s::nativeWorkStack(&c,&rt,0x483254);require(frame.parkedStack==0);c.r[29].sd[0]=c.r[17].sd[0];
            // The six with s0 (entry in the call's delay slot, back at the next word), e.g. 3d740c / 3d7410.
            const uint32_t back0=0x0200e821;std::memcpy(rt.memory.hostPointer(0x3dcadc,4),&entry,4);std::memcpy(rt.memory.hostPointer(0x3dcae0,4),&back0,4);
            c.r[16].uw[0]=c.r[29].uw[0]+16;rejected([&]{vp2s::nativeWorkStack(&c,&rt,0x3dcadc);});   // s0 is not the saved SP
            c.r[16].uw[0]=c.r[29].uw[0];vp2s::nativeWorkStack(&c,&rt,0x3dcadc);require(frame.parkedStack==c.r[29].uw[0]);
            c.r[29].sd[0]=0x70003430;vp2s::nativeWorkStack(&c,&rt,0x3dcae0);require(frame.parkedStack==0);c.r[29].sd[0]=c.r[16].sd[0];
            require(vp2s::nativeWorkStackSite(0x42a3a0) && vp2s::nativeWorkStackSite(0x42a3a0)->saved==16 && !vp2s::nativeWorkStackSite(0x42a3a4));
        }
        const auto first=k.createSema(1,2,0,0);
        require(first>0);
        bozo::ee::QueuedHandler pending;
        pending.kind=bozo::ee::kInvokeLibraryCall; pending.pc=0x155000;
        k.queue(pending);
        const auto sequence=k.sequence();
        const auto event=k.nextEvent();
        std::memset(rt.memory.flat(),0xa7,bozo::kFlatBytes);
        std::vector<uint8_t> before(rt.memory.flat(),rt.memory.flat()+bozo::kFlatBytes);
        for(unsigned n=0;n<16;++n) {
            std::memset(&ctx,0x20+n,sizeof(ctx));
            ctx.pc=0x141348; ctx.r[31].uw[0]=0x141470+n*4;
            R5900Context expected;
            std::memcpy(&expected,&ctx,sizeof(ctx)); expected.pc=ctx.r[31].uw[0];
            vp2s::initNativeSyscallServices(nullptr,&ctx,&rt);
            require(!std::memcmp(&ctx,&expected,sizeof(ctx)));
            ctx.pc=0x141938;
            std::memcpy(&expected,&ctx,sizeof(ctx)); expected.pc=ctx.r[31].uw[0];
            vp2s::retireAlarmFirmwareInstaller(nullptr,&ctx,&rt);
            require(!std::memcmp(&ctx,&expected,sizeof(ctx)));
            ctx.pc=0x140a70;
            std::memcpy(&expected,&ctx,sizeof(ctx));expected.pc=ctx.r[31].uw[0];
            vp2s::retireEventFirmwareInstaller(nullptr,&ctx,&rt);
            require(!std::memcmp(&ctx,&expected,sizeof(ctx)));
            ctx.pc=0x137930;
            std::memcpy(&expected,&ctx,sizeof(ctx));expected.pc=ctx.r[31].uw[0];
            vp2s::nativeCacheSync(nullptr,&ctx,&rt);
            require(!std::memcmp(&ctx,&expected,sizeof(ctx)));
        }
        require(!std::memcmp(before.data(),rt.memory.flat(),bozo::kFlatBytes));
        require(k.running()==1 && k.createSema(0,1,0,0)==first+1);
        require(k.handlerQueued() && k.sequence()==sequence && k.nextEvent()==event);
        require(k.pollSema(first)>=0 && k.pollSema(first)<0);
        require(host.callbacks==0);
        bozo::port::Registry registry;
        vp2s::installNativeKernelBindings(registry);
        require(registry.find(0x141348)==&vp2s::initNativeSyscallServices);
        require(registry.find(0x141938)==&vp2s::retireAlarmFirmwareInstaller);
        require(registry.find(0x137930)==&vp2s::nativeCacheSync);
        unsigned guarded=0;
        for(const auto &entry:registry.functions()) {
            if(entry.address==0x1400b8 || entry.address==0x13faa8 || entry.address==0x13f508 || entry.address==0x13f580 ||
               entry.address==0x137480 || entry.address==0x137490 || entry.address==0x1374a0 || entry.address==0x1374b0 || entry.address==0x137930 || entry.address==0x13a2f0 ||
               entry.address==0x132c28)continue;
            if(entry.address==0x141348 || entry.address==0x141938 || entry.address==0x141ab0 || entry.address==0x141cf0 || entry.address==0x1422f8 || entry.address==0x141e00 || entry.address==0x142050 || entry.address==0x137180 || entry.address==0x137190 || entry.address==0x140a70) continue;
            ctx.pc=entry.address;
            rejected([&]{entry.function(nullptr,&ctx,&rt);});
            ++guarded;
        }
        require(guarded==1847 && !registry.find(0x141448)); // SetSyscall is not bypassed
        for(uint32_t number:{116u,0xfcu,0xfeu,0xfdu,0xffu,0x12cu,8u,0x54u,0x55u,0x56u,0x57u,0x58u,0x59u}) {
            ctx.pc=0x14144c; ctx.r[3].uw[0]=number;
            ctx.r[4].uw[0]=0x83; ctx.r[5].uw[0]=0x1412c0;
            rejected([&]{d.syscall(nullptr,&ctx,&rt,0);});
        }
        // Actual image alarm/firmware entries were rejected through the port
        // registry above; generic engine enum support is not port admission.
        for(uint32_t number:{60u,61u}){ctx.r[3].uw[0]=number;vp2s::validateNativeKernelCall(&ctx,3);}
        require(host.callbacks==13 && !std::memcmp(before.data(),rt.memory.flat(),bozo::kFlatBytes));
        require(k.handlerQueued() && k.sequence()==sequence && k.nextEvent()==event);
        {   // memmove (132d38): overlapping move, the bytes' asset provenance moves with them.
            require(registry.find(0x132c28)==&vp2s::nativeMemmove);
            std::memcpy(rt.memory.hostPointer(0x180000,8),"abcdefgh",8);host.assets.discRead(0x180000,1,7);
            R5900Context m{};m.pc=0x132c28;m.r[4].uw[0]=0x180002;m.r[5].uw[0]=0x180000;m.r[6].uw[0]=6;m.r[31].uw[0]=0x16ff00;
            vp2s::nativeMemmove(nullptr,&m,&rt);
            require(!std::memcmp(rt.memory.hostPointer(0x180000,8),"ababcdef",8) && m.r[2].uw[0]==0x180002 && m.pc==0x16ff00);
            const auto origin=host.assets.origin(0x180002);
            require(origin && origin->kind==vp2s::AssetOrigin::Kind::Disc && origin->disc==7*2048);
        }
        std::puts("native installer/cache visibility, 48 context cases, RAM/kernel preservation, 1847 guards, memmove provenance and unsupported runtime syscall rejection pass");
        return 0;
    } catch(const std::exception &e) { std::fprintf(stderr,"%s\n",e.what()); return 1; }
}
