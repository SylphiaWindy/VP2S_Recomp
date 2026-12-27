#include "native_cast.h"
#include "native_settings.h"
#include "bozo/ops_mem.h"
#include "native_kernel.h"
#include "bozo/ee/dispatcher.h"
#include <cstring>
#include <stdexcept>
namespace vp2s {
void nativeOsdSettings(uint8_t *,R5900Context *ctx,Runtime *rt) {
    auto *d=rt ? vp2s::nativeCast<bozo::ee::Dispatcher>(rt->services) : nullptr;
    auto *owner=d ? vp2s::nativeCast<SettingsOwner>(&d->host()) : nullptr;
    if(!owner || !ctx) throw std::runtime_error("native settings owner is missing");
    if(ctx->pc!=0x137280 && ctx->pc!=0x137290) throw std::runtime_error("unsupported native settings entry");
    const uint32_t osdAddress=ctx->r[4].uw[0];
    auto *buffer=(uint64_t(bozo::physicalAddress(osdAddress))+4<=bozo::kConsoleRamSize && (osdAddress<0x02000000u || (osdAddress>=0x20000000u && osdAddress<0x40000000u) || (osdAddress>=0x80000000u && osdAddress<0xC0000000u)))?rt->memory.ram()+bozo::physicalAddress(osdAddress):nullptr;
    if(!buffer) ctx->r[2].sd[0]=-1;
    else {
        if(ctx->pc==0x137290) {
            const uint32_t packed=owner->settings().packed();
            std::memcpy(buffer,&packed,4);
        } else {
            uint32_t packed; std::memcpy(&packed,buffer,4);
            owner->settings().assign(packed);
        }
        ctx->r[2].sd[0]=0;
    }
    ctx->pc=ctx->r[31].uw[0];
}
}
