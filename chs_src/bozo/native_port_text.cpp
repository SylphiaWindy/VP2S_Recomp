#include "native_port_text.h"
#include "native_port_text_zh.h"
#include "native_panel_zh_texts.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iterator>
#include <unordered_map>
#include <vector>
#if __has_include("imstb_truetype.h")
#ifdef __GNUC__
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-function"
#endif
#define STBTT_STATIC
#define STB_TRUETYPE_IMPLEMENTATION
#include "imstb_truetype.h"
#ifdef __GNUC__
#pragma GCC diagnostic pop
#endif
#define VP2S_PORT_FONT 1
#endif
namespace vp2s {
namespace {
bool wanted=false;
uint32_t word(Runtime *rt,uint32_t at){uint32_t v=0;if(const auto *p=rt->memory.hostPointer(at,4))std::memcpy(&v,p,4);return v;}
void put(Runtime *rt,uint32_t at,uint32_t v){if(auto *p=rt->memory.hostPointer(at,4))std::memcpy(p,&v,4);}

// The PC's font: a Chinese one, else (Linux) one with letters only.
struct Font{
    bool ok=false,chinese=false;float scale=0;int baseline=0;std::vector<unsigned char> data;
#ifdef VP2S_PORT_FONT
    stbtt_fontinfo info{};
    Font(){
        std::vector<std::string> files;
#ifdef _WIN32
        const char *root=std::getenv("SystemRoot");
        for(const char *name:{"msyh.ttc","msyh.ttf","Deng.ttf","simhei.ttf","simsun.ttc","segoeui.ttf","arial.ttf"})
            files.push_back(std::string(root && *root?root:"C:\\Windows")+"\\Fonts\\"+name);
#else
        files={"/usr/share/fonts/truetype/wqy/wqy-microhei.ttc","/usr/share/fonts/wqy-microhei/wqy-microhei.ttc",
               "/usr/share/fonts/wenquanyi/wqy-microhei/wqy-microhei.ttc","/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
               "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc","/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
               "/usr/share/fonts/google-noto-sans-cjk-fonts/NotoSansCJK-Regular.ttc","/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/usr/share/fonts/dejavu/DejaVuSans.ttf","/usr/share/fonts/TTF/DejaVuSans.ttf"};
#endif
        for(const auto &file:files){
            std::ifstream in(file,std::ios::binary);
            data.assign(std::istreambuf_iterator<char>(in),std::istreambuf_iterator<char>());
            if(data.empty())continue;
            // (Noto Sans CJK's collection: Japanese, Korean, then simplified Chinese.)
            const int at=stbtt_GetFontOffsetForIndex(data.data(),file.find("NotoSansCJK")!=std::string::npos?2:0);
            if(at>=0 && stbtt_InitFont(&info,data.data(),at)){ok=true;break;}
        }
        if(!ok){std::fprintf(stderr,"[vp2s:port-text] no font found: the port's entries in the game's menus stay blank\n");return;}
        // The disc's characters are 24 wide, their strokes on rows 2..23 of the 28 (the first two are the border).
        scale=stbtt_ScaleForMappingEmToPixels(&info,23.0f);chinese=stbtt_FindGlyphIndex(&info,0x56FD)!=0;
        int x0,y0,x1,y1;stbtt_GetCodepointBitmapBox(&info,chinese?0x56FD:'H',scale,scale,&x0,&y0,&x1,&y1);
        baseline=chinese?int(std::lround(13.0f-(y0+y1)/2.0f)):21;
    }
#endif
};
const Font &font(){static const Font f;return f;}
bool wide(uint32_t c){return c>=0x2E80 || c==0x25CB;}   // (25CB: the circle button)
uint32_t width(uint32_t c){
    if(wide(c))return 24;
    if(c==' ')return 8;
#ifdef VP2S_PORT_FONT
    if(font().ok){int advance,left;stbtt_GetCodepointHMetrics(&font().info,int(c),&advance,&left);
        return uint32_t(std::clamp(int(std::lround(float(advance)*font().scale))+1,4,28));}
#endif
    return 13;
}
uint32_t next(std::string_view s,size_t &i){
    const uint8_t b=uint8_t(s[i++]);if(b<0x80)return b;
    const int more=b>=0xF0?3:b>=0xE0?2:1;uint32_t c=b&(0x3F>>more);
    for(int k=0;k<more && i<s.size();++k)c=c<<6|(uint8_t(s[i++])&0x3F);
    return c;
}
void append(std::string &s,uint32_t c){
    if(c<0x80)s+=char(c);
    else if(c<0x800){s+=char(0xC0|c>>6);s+=char(0x80|(c&0x3F));}
    else{s+=char(0xE0|c>>12);s+=char(0x80|((c>>6)&0x3F));s+=char(0x80|(c&0x3F));}
}
void setCharacter(Runtime *rt,uint32_t glyph,uint32_t c){
    if(auto *p=static_cast<uint8_t *>(rt->memory.hostPointer(kPortFontChars+2*glyph,2))){p[0]=uint8_t(c);p[1]=uint8_t(c>>8);}
    // A width, then the disc's second number for one: 15 for a full character, 9 for a digit.
    if(auto *p=static_cast<uint8_t *>(rt->memory.hostPointer(kPortFontWidths+2*glyph,2))){p[0]=uint8_t(width(c));p[1]=wide(c)?15:9;}
}
// The glyph number of a character, added when new. ASCII is always 0..94: one byte in a text.
uint32_t glyphOf(Runtime *rt,uint32_t c){
    uint32_t count=word(rt,kPortFontCount);
    if(count<95 || count>kPortFontMost){for(uint32_t k=0;k<95;++k)setCharacter(rt,k,0x20+k);put(rt,kPortFontCount,count=95);}
    if(c>=0x20 && c<0x7F)return c-0x20;
    if(c>0xFFFF)return '?'-0x20;
    for(uint32_t k=95;k<count;++k)if(portFontCharacter(rt,k)==c)return k;
    if(count==kPortFontMost)return '?'-0x20;
    setCharacter(rt,count,c);put(rt,kPortFontCount,count+1);return count;
}
const char *find(std::string_view text){
    static const std::unordered_map<std::string_view,const char *> words=[]{
        std::unordered_map<std::string_view,const char *> map;
        for(const auto &w:kPortZh)map.emplace(w.english,w.chinese);
        for(const auto &w:kPanelZh)map.emplace(w.english,w.chinese);   // (one already there stays)
        return map;}();
    const auto at=words.find(text);return at==words.end()?nullptr:at->second;
}
}
void setPortTextChinese(bool on){wanted=on && font().chinese;}
std::string portWords(std::string_view english){
    if(!wanted)return std::string(english);
    if(const char *zh=find(english))return zh;
    for(const auto &p:kPortZhPatterns){
        const std::string_view pattern=p.english,zh=p.chinese;const size_t hole=pattern.find("{}"),to=zh.find("{}");
        const auto before=pattern.substr(0,hole),after=pattern.substr(hole+2);
        if(english.size()<=before.size()+after.size() || !english.starts_with(before) || !english.ends_with(after))continue;
        const auto held=english.substr(before.size(),english.size()-before.size()-after.size());
        const char *known=find(held);
        return std::string(zh.substr(0,to))+(known?std::string(known):std::string(held))+std::string(zh.substr(to+2));
    }
    return std::string(english);
}
void putPortText(Runtime *rt,uint32_t at,std::string_view utf8,size_t most){
    std::string out;
    for(size_t i=0;i<utf8.size();){
        // The game's code: glyph + 1, one byte below 0x80, else the low seven bits with 0x80 and the rest.
        const uint32_t code=glyphOf(rt,next(utf8,i))+1;
        if(out.size()+(code<0x80?1:2)>most)break;
        if(code<0x80)out+=char(code);else{out+=char(0x80|(code&0x7F));out+=char(code>>7);}
    }
    if(auto *p=rt->memory.hostPointer(at,uint32_t(out.size())+1))std::memcpy(p,out.c_str(),out.size()+1);
}
std::string readPortText(Runtime *rt,uint32_t at){
    std::string s;
    for(const auto *p=reinterpret_cast<const uint8_t *>(rt->memory.hostPointer(at,1));p && *p;++p){
        uint32_t code=*p;if(code&0x80)code=(code&0x7F)|uint32_t(*++p)<<7;
        append(s,portFontCharacter(rt,code-1));
    }
    return s;
}
void usePortFont(Runtime *rt,uint32_t element){
    // The system font's object (display record 363970 + 14), for what the game's packet code reads of it, with this font's
    // widths, count, the codes of 0 - + for numbers, and +3c 0: every code is a glyph of its own.
    const uint32_t system=word(rt,0x363970)+0x14;
    for(uint32_t k=0;k<0x40;k+=4)put(rt,kPortFont+k,word(rt,system+k));
    put(rt,kPortFont+0x0c,kPortFontWidths);put(rt,kPortFont+0x14,kPortLineHeight);put(rt,kPortFont+0x18,kPortFontMost);
    put(rt,kPortFont+0x34,0x000e0011);put(rt,kPortFont+0x38,0x0000000c);put(rt,kPortFont+0x3c,0);
    put(rt,element+0x6c,kPortFont);
}
uint32_t portFontCharacter(Runtime *rt,uint32_t glyph){
    if(glyph>=std::min(word(rt,kPortFontCount),kPortFontMost))return 0;
    const auto *p=reinterpret_cast<const uint8_t *>(rt->memory.hostPointer(kPortFontChars+2*glyph,2));
    return p?uint32_t(p[0]|p[1]<<8):0;
}
PortGlyph drawPortGlyph(uint32_t c){
    PortGlyph out{};
#ifdef VP2S_PORT_FONT
    const auto &f=font();
    if(!f.ok || c<=' ')return out;
    constexpr int W=kPortGlyphWidth,H=kPortGlyphHeight;
    int x0,y0,x1,y1,advance,left;
    stbtt_GetCodepointBitmapBox(&f.info,int(c),f.scale,f.scale,&x0,&y0,&x1,&y1);
    stbtt_GetCodepointHMetrics(&f.info,int(c),&advance,&left);
    const int w=x1-x0,h=y1-y0;if(w<=0 || h<=0)return out;
    std::vector<unsigned char> ink(size_t(w)*h);
    stbtt_MakeCodepointBitmap(&f.info,ink.data(),w,h,w,f.scale,f.scale,int(c));
    const int X=int(kPortGlyphBorder)+x0+(wide(c)?int(std::lround((24.0f-float(advance)*f.scale)/2)):0),Y=f.baseline+y0;
    for(int y=0;y<h;++y)for(int x=0;x<w;++x){
        // The regular weight is thinner than the disc's strokes: the ink is raised a little.
        const int level=std::min(8,int(ink[size_t(y)*w+x])*13/255),px=X+x,py=Y+y;
        if(level && px>=0 && px<W && py>=0 && py<H)out[size_t(py)*W+px]=uint8_t(7+level);
    }
    const PortGlyph fill=out;
    for(int y=0;y<H;++y)for(int x=0;x<W;++x)if(!fill[size_t(y)*W+x])
        for(int k=0;k<9;++k){const int nx=x+k%3-1,ny=y+k/3-1;
            if(nx>=0 && nx<W && ny>=0 && ny<H && fill[size_t(ny)*W+nx]>8){out[size_t(y)*W+x]=7;break;}}
#endif
    return out;
}
}
