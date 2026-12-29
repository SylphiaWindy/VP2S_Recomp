#include "native_glyphs.h"
#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <source_location>
namespace {
void check(bool ok,std::source_location loc=std::source_location::current()){
    if(!ok)throw std::runtime_error("native glyph asset assertion at "+std::to_string(loc.line()));
}
template<class F>void rejects(F fn){bool failed=false;try{fn();}catch(const std::runtime_error &){failed=true;}check(failed);}
void word(Runtime &rt,uint32_t address,uint32_t value){std::memcpy(rt.memory.hostPointer(address,4),&value,4);}
}
int main(int argc,char **argv){try{
    check(argc==2);const std::filesystem::path root=argv[1];vp2s::NativeGlyphs glyphs(root),other(root);
    const vp2s::GlyphFontKey key{0x21551000,0,0x80};auto font=glyphs.load(key);
    check(font==glyphs.load(key) && font!=other.load(key));
    check(font->width==3 && font->height==2 && font->cellWidth==4 && font->cellHeight==2 && font->count==2 && font->stride==3 && font->border==1 && font->lineHeight==2);
    auto picture=font->picture(0,1);check(picture==font->picture(0,1));
    check(picture->width==4 && picture->height==2 && picture->rgba[0]==0x20000011 && picture->rgba[3]==0 && picture->rgba[4]==0x20000014 && picture->rgba[7]==0);
    auto shadow=font->picture(1,2);check(shadow->rgba[0]==0x20000027 && shadow->rgba[4]==0x2000002a && shadow->key!=picture->key);
    rejects([&]{font->picture(256,1);});rejects([&]{font->picture(0,0);});rejects([&]{font->picture(0,3);});
    auto blank=font->picture(2,1);check(blank->width==4 && blank->height==2);for(auto texel:blank->rgba)check(!texel);   // past the font: a blank cell
    // A minimum width (part | width << 8, a UV span past the image): the next power of two, image rows first, then
    // transparent texels; its own key, and the same picture again for the same request.
    auto padded=font->picture(0,1|(6u<<8));check(padded==font->picture(0,1|(5u<<8)) && padded!=picture && padded->key!=picture->key);
    check(padded->width==8 && padded->height==2 && padded->rgba.size()==16 && padded->rgba[0]==0x20000011 && padded->rgba[8]==0x20000014);
    for(unsigned x=4;x<8;++x)check(!padded->rgba[x] && !padded->rgba[8+x]);
    check(font->picture(0,1|(3u<<8))==picture);   // within its own width: the plain picture
    rejects([&]{font->picture(0,1|(2000u<<8));});
    rejects([&]{glyphs.load({0x21551000,0,0x81});});
    for(const char *directory:{"bad_header","bad_size","extra"}){
        vp2s::NativeGlyphs invalid(root/directory);rejects([&]{invalid.load(key);});
    }
    rejects([&]{vp2s::NativeGlyphs invalid(root/"bad_manifest");});
    Runtime rt;vp2s::NativeAssets assets;
    assets.discRead(0x16ff00,1,0x21551000/2048);assets.begin(1,0x16ff00,0x180000,0);assets.finish(1,true,0x90);
    // Poison the runtime source, including its glyph bits: only provenance and
    // the game's numeric font record are consumed by this native loader.
    std::memset(rt.memory.hostPointer(0x180000,0x90),0x5a,0x90);
    word(rt,0x190000,0x180000);word(rt,0x190010,0x180080);word(rt,0x190014,2);word(rt,0x190018,2);
    word(rt,0x190020,3);word(rt,0x190024,3);word(rt,0x190028,2);word(rt,0x19002c,1);
    check(glyphs.font(&rt,assets,0x190000)==font);
    for(const auto [offset,value]:{std::pair{0x14u,2u},{0x18u,2u},{0x20u,3u},{0x24u,3u},{0x28u,2u},{0x2cu,1u}}){
        word(rt,0x190000+offset,value+1);rejects([&]{glyphs.font(&rt,assets,0x190000);});word(rt,0x190000+offset,value);
    }
    // A font file read uncompressed (the Asian discs' sealstone effect lines): its origin is the disc read. Converted from RAM with the
    // palette, found again by a save state, and refused once any of its bytes is something else's.
    {
        vp2s::NativeAssets raw;raw.discRead(0x1a0000,2,0x12e036);const uint32_t base=0x1a0000,size=0xb0+2*3,object=0x190040;
        std::memset(rt.memory.hostPointer(base,0x1000),0,0x1000);std::memcpy(rt.memory.hostPointer(base,8),"mcps2lib",8);
        word(rt,base+0x20,size);
        for(const auto [offset,value]:{std::pair{0x30u,0xb0u},{0x34u,2u},{0x3cu,3u},{0x40u,2u},{0x44u,3u},{0x48u,2u},{0x4cu,1u}})word(rt,base+offset,value);
        *rt.memory.hostPointer(base+0xb0,1)=0x21;
        word(rt,object,base);word(rt,object+0x10,base+0xb0);word(rt,object+0x14,2);word(rt,object+0x18,2);
        word(rt,object+0x20,3);word(rt,object+0x24,3);word(rt,object+0x28,2);word(rt,object+0x2c,1);
        const auto colours=[]()->std::optional<std::array<uint32_t,256>>{std::array<uint32_t,256> c;for(uint32_t i=0;i<256;++i)c[i]=0x20000000|i;return c;};
        vp2s::NativeGlyphs names(root),restored(root),stale(root);
        names.setPaletteSource(colours);restored.setPaletteSource(colours);stale.setPaletteSource(colours);
        const auto name=names.font(&rt,raw,object);
        check(name->key==vp2s::GlyphFontKey{0x12e036ull*2048,0,0xb0} && name->count==2 && name==names.font(&rt,raw,object));
        check(name->picture(0,1)->rgba[0]==0x20000011 && name->picture(0,1)->rgba[1]==0x20000012);
        check(restored.restore(&rt,&raw,name->key)->rgba==name->rgba);
        word(rt,object+0x10,base+0xb1);rejects([&]{names.font(&rt,raw,object);});word(rt,object+0x10,base+0xb0);
        raw.overwrite(base+0xb4,1);rejects([&]{names.font(&rt,raw,object);});rejects([&]{stale.restore(&rt,&raw,name->key);});
    }
    assets.overwrite(0x180080,6);rejects([&]{glyphs.font(&rt,assets,0x190000);});
    check(picture->rgba[0]==0x20000011 && shadow->rgba[0]==0x20000027);
    std::puts("native glyph pack bounds/palette/padding, actual file provenance, numeric metrics, source invalidation, immutable pixels and per-host lifetime passed");return 0;
}catch(const std::exception &e){std::fprintf(stderr,"%s\n",e.what());return 1;}}
