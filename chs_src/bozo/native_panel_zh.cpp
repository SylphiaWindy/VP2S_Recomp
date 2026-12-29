#include "native_panel_zh.h"
#include "native_panel_zh_texts.h"
#include "imgui.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iterator>
#include <set>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>
namespace vp2s {
namespace {
bool wanted=false,ready=false;   // asked for; a font with the glyphs is loaded
const char *find(std::string_view text){
    static const std::unordered_map<std::string_view,const char *> texts=[]{
        std::unordered_map<std::string_view,const char *> map;for(const auto &t:kPanelZh)map.emplace(t.english,t.chinese);for(const auto &t:kPanelZhSizes)map.emplace(t.english,t.chinese);return map;}();
    const auto at=texts.find(text);return at==texts.end()?nullptr:at->second;
}
// "{}" in a pattern stands for any text (the shortest that lets the rest match).
bool match(std::string_view pattern,std::string_view text,std::vector<std::string_view> &parts){
    const size_t hole=pattern.find("{}");
    if(hole==std::string_view::npos)return pattern==text;
    if(text.substr(0,hole)!=pattern.substr(0,hole))return false;
    text.remove_prefix(hole);pattern.remove_prefix(hole+2);
    const std::string_view next=pattern.substr(0,pattern.find("{}"));
    if(pattern.empty()){parts.push_back(text);return true;}
    for(size_t at=text.find(next);at!=std::string_view::npos;at=text.find(next,at+1)){
        const size_t kept=parts.size();parts.push_back(text.substr(0,at));
        if(match(pattern,text.substr(at),parts))return true;
        parts.resize(kept);
        if(next.empty())break;
    }
    return false;
}
// What a pattern's hole held is translated too ("windowed", a row's help before its "at launch" note).
bool translate(std::string_view text,std::string &out,int depth=0){
    if(const char *zh=find(text)){out=zh;return true;}
    if(depth>2)return false;
    for(const auto &p:kPanelZhPatterns){
        std::vector<std::string_view> parts;
        if(!match(p.english,text,parts))continue;
        // "{}" takes the holes in order, "{1}" .. "{9}" the one named.
        size_t next=0;std::string_view zh=p.chinese;out.clear();
        while(!zh.empty()){
            size_t which=parts.size();
            if(zh[0]=='{' && zh.size()>1 && zh[1]=='}'){which=next++;zh.remove_prefix(2);}
            else if(zh[0]=='{' && zh.size()>2 && zh[2]=='}'){which=size_t(zh[1]-'1');zh.remove_prefix(3);}
            else{out+=zh[0];zh.remove_prefix(1);continue;}
            if(which>=parts.size())continue;
            std::string part;out+=translate(parts[which],part,depth+1)?part:std::string(parts[which]);
        }
        return true;
    }
    return false;
}
}
void setPanelChinese(bool on){wanted=on;}
bool panelChinese(){return wanted && ready;}
}

// ---- called by the copy of imgui_draw.cpp (the window's thread) ----

// A text about to be measured or drawn: begin and end moved to its translation, kept until a later call.
void vp2sPanelText(const char *&begin,const char *&end){
    using namespace vp2s;
    if(!panelChinese() || begin==end)return;
    bool letters=false;for(const char *c=begin;c<end && !letters;++c)letters=(*c>='A' && *c<='Z') || (*c>='a' && *c<='z');
    if(!letters)return;
    static std::unordered_map<std::string,std::string> seen;   // empty: no translation
    std::string key(begin,end);
    auto at=seen.find(key);
    if(at==seen.end()){
        if(seen.size()>4096)seen.clear();   // texts with numbers that change
        std::string zh;const bool found=translate(key,zh);
        // VP2S_PANEL_ZH_LOG=1 lists what stays in English (a check that nothing is missing).
        static const bool log=[]{const char *v=std::getenv("VP2S_PANEL_ZH_LOG");return v && *v=='1';}();
        if(log && !found)std::fprintf(stderr,"[vp2s:panel-zh] not translated: %s\n",key.c_str());
        at=seen.emplace(std::move(key),found?std::move(zh):std::string()).first;
    }
    if(at->second.empty())return;
    begin=at->second.data();end=begin+at->second.size();
}
// The first font was loaded from a file: the system's Chinese glyphs merged into it.
void vp2sPanelFont(ImFontAtlas *atlas,float size){
    using namespace vp2s;
    if(ready)return;   // in English too: the item names of the cheats page are the disc's
    static std::vector<char> data;   // the atlas makes the glyphs as they are shown
    std::vector<std::string> files;
#ifdef _WIN32
    const char *root=std::getenv("SystemRoot");
    for(const char *name:{"msyh.ttc","msyh.ttf","Deng.ttf","simhei.ttf","simsun.ttc"})files.push_back(std::string(root && *root?root:"C:\\Windows")+"\\Fonts\\"+name);
#else
    files={"/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc","/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
           "/usr/share/fonts/google-noto-sans-cjk-fonts/NotoSansCJK-Regular.ttc","/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
           "/usr/share/fonts/wqy-microhei/wqy-microhei.ttc","/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
           "/usr/share/fonts/wenquanyi/wqy-microhei/wqy-microhei.ttc","/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"};
#endif
    int face=0;   // of Noto Sans CJK's collection: Japanese, Korean, then simplified Chinese
    for(const auto &file:files){
        std::ifstream in(file,std::ios::binary);
        data.assign(std::istreambuf_iterator<char>(in),std::istreambuf_iterator<char>());
        if(!data.empty()){face=file.find("NotoSansCJK")!=std::string::npos?2:0;break;}
    }
    if(data.empty()){std::fprintf(stderr,"[vp2s:panel-zh] no Chinese font found: the settings window is in English, item names show as boxes\n");return;}
    ImFontConfig config;config.MergeMode=true;config.FontNo=face;config.FontDataOwnedByAtlas=false;
    ready=atlas->AddFontFromMemoryTTF(data.data(),int(data.size()),size,&config)!=nullptr;
}
// Whether a line can end between two characters: ImGui wraps at blanks and ASCII punctuation only.
bool vp2sPanelBreak(unsigned before,unsigned c){
    const auto chinese=[](unsigned u){return (u>=0x2E80 && u<0xA000) || (u>=0xF900 && u<0xFB00) || (u>=0xFF00 && u<0xFFF0);};
    if(!before || !(chinese(before) || chinese(c)))return false;
    static const char32_t closing[]=U"，。、；：！？）》」』】”’…,.;:!?)% ",opening[]=U"（《「『【“‘(";
    return std::u32string_view(closing).find(char32_t(c))==std::u32string_view::npos &&
           std::u32string_view(opening).find(char32_t(before))==std::u32string_view::npos;
}
