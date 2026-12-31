// The cameras' shape in Widescreen (updateCameraShapes, bozo/native_widescreen.cpp): a camera in use takes the 4:3 shape
// and is marked changed; a freed one, whose memory now holds something else, is left alone (battle 0xa7: the mark landed
// in an effect script and the game jumped to 0).
#include "native_widescreen.h"
#include "native_reflections.h"
#include "bozo/ee/dispatcher.h"
#include "bozo/port.h"
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <source_location>
#include <stdexcept>
namespace {
void check(bool b,std::source_location at=std::source_location::current()){
    if(!b)throw std::runtime_error("widescreen camera assertion failed at "+std::to_string(at.line()));
}
template<class T>void put(Runtime &rt,uint32_t at,T v){std::memcpy(rt.memory.hostPointer(at,sizeof(T)),&v,sizeof(T));}
template<class T>T get(Runtime &rt,uint32_t at){T v;std::memcpy(&v,rt.memory.hostPointer(at,sizeof(T)),sizeof(T));return v;}
struct Host:bozo::ee::Host,bozo::port::Host {
    bozo::libs::Libraries &libraries()override{throw std::runtime_error("libraries");}
    bool nativeGraphics()const override{return true;}
    bool nativeInstruction(uint8_t *,R5900Context *,Runtime *,uint32_t)override{throw std::runtime_error("instruction");}
    void frameEnd(Runtime *,R5900Context *)override{throw std::runtime_error("frame");}
    bool callLibrary(Runtime *,R5900Context *,uint32_t)override{return false;}
    void libraryCall(bozo::ee::Dispatcher &,R5900Context *,uint32_t)override{throw std::runtime_error("leaf");}
    void vu0Microprogram(bozo::ee::Dispatcher &,R5900Context *,uint32_t)override{throw std::runtime_error("VU");}
    void ioRead(bozo::ee::Dispatcher &,R5900Context *,uint32_t,uint32_t,uint64_t[2])override{throw std::runtime_error("device read");}
    void ioWrite(bozo::ee::Dispatcher &,R5900Context *,uint32_t,uint32_t,const uint64_t[2])override{throw std::runtime_error("device write");}
    void fault(bozo::ee::Dispatcher &,R5900Context *,const std::string &s)override{throw std::runtime_error(s);}
};
}
int main(){try{
    Host host;bozo::ee::Dispatcher d(host);Runtime &rt=d.runtime();
    constexpr uint32_t record=0x200000,frame=0x210000,field=0x220000,camera=0x230000,cameraType=0x153090,otherType=0x1597c0;
    put(rt,0x1d3690,record);put<uint8_t>(rt,record+3,0x10);            // the game's answer: 16:9
    put(rt,0x35de60,frame);put<int16_t>(rt,frame+0x3c6c,640);put<int16_t>(rt,frame+0x3c6e,448);
    put(rt,0x1ca090,field);put(rt,field,cameraType);put(rt,camera,cameraType);
    const float standard=15.f/14*4/3*448.f/640.f,wide=standard*4/3;
    vp2s::requestWidescreen(true);uint64_t now=1;
    const auto shape=[&](uint32_t at,float v){put(rt,at+0x238,v);put<uint8_t>(rt,at+0x44a,0);};
    const auto changed=[&](uint32_t at){return get<uint8_t>(rt,at+0x44a)==1 && get<float>(rt,at+0x238)==standard;};
    const auto untouched=[&](uint32_t at){return get<uint8_t>(rt,at+0x44a)==0 && get<float>(rt,at+0x238)==wide;};
    vp2s::updateCameraShapes(&rt,now++);
    shape(field,wide);shape(camera,wide);vp2s::noteShapeCamera(camera);
    vp2s::updateCameraShapes(&rt,now++);check(changed(field) && changed(camera));
    // Freed, its memory given to something else with the old shape still there, or not even written yet: neither is used.
    put(rt,camera,otherType);shape(camera,wide);vp2s::updateCameraShapes(&rt,now++);check(untouched(camera));
    put(rt,camera,cameraType);vp2s::updateCameraShapes(&rt,now++);check(untouched(camera));
    // Used again: a camera. Then a change to the stretched 16:9 and back.
    vp2s::noteShapeCamera(camera);vp2s::updateCameraShapes(&rt,now++);check(changed(camera));
    vp2s::requestWidescreen(false);vp2s::updateCameraShapes(&rt,now++);
    check(get<float>(rt,camera+0x238)==wide && get<float>(rt,field+0x238)==wide);
    vp2s::requestWidescreen(true);vp2s::updateCameraShapes(&rt,now++);check(changed(camera) && changed(field));
    // The same with the camera freed in between.
    vp2s::requestWidescreen(false);put(rt,camera,otherType);put<uint8_t>(rt,camera+0x44a,0);
    vp2s::updateCameraShapes(&rt,now++);check(get<uint8_t>(rt,camera+0x44a)==0 && get<float>(rt,camera+0x238)==standard);
    // Ultrawide: kept in display.ini, off by default; an online session and the game's cutscenes (+c8 at 0.8) keep 16:9.
    vp2s::requestWidescreen(true);
    const auto file=std::filesystem::temp_directory_path()/"vp2s_widescreen_check"/"display.ini";
    std::filesystem::create_directories(file.parent_path());std::filesystem::remove(file);
    const auto factor=[&](bool session){vp2s::updateWideFactor(now++,session);return vp2s::wideFactor();};
    vp2s::loadDisplaySettings(file);check(!vp2s::ultrawide() && factor(false)==vp2s::kWideFactor);
    vp2s::setUltrawide(true);check(factor(false)==vp2s::kUltrawideFactor && factor(true)==vp2s::kWideFactor && factor(false)==vp2s::kUltrawideFactor);
    check(vp2s::widePictureAspect()>2.36f && vp2s::widePictureAspect()<2.38f);
    {std::ifstream in(file);const std::string kept{std::istreambuf_iterator<char>(in),{}};check(kept.find("\nwide_aspect = 21:9")!=std::string::npos);}
    constexpr uint32_t manager=0x240000;R5900Context c{};c.r[19].uw[0]=manager;c.r[16].uw[0]=field;
    put(rt,manager+0xc8,.8f);check(vp2s::nativeWidescreenInstruction(&c,&rt,0x379834));check(factor(false)==vp2s::kWideFactor);
    put(rt,manager+0xc8,1.f);check(vp2s::nativeWidescreenInstruction(&c,&rt,0x379834));check(factor(false)==vp2s::kUltrawideFactor);
    // A cutscene that ends with its field gone (a battle, the title): 16:9 is not kept on.
    put(rt,manager+0xc8,.8f);check(vp2s::nativeWidescreenInstruction(&c,&rt,0x379834));check(factor(false)==vp2s::kWideFactor);
    now+=30;check(factor(false)==vp2s::kUltrawideFactor);
    vp2s::setUltrawide(false);check(factor(false)==vp2s::kWideFactor);
    {std::ofstream out(file);out<<"wide_aspect = 21:9\n";}
    vp2s::loadDisplaySettings(file);check(vp2s::ultrawide());
    // Floor reflections: kept there too, off by default.
    check(!vp2s::floorReflections());vp2s::setFloorReflections(true);vp2s::saveDisplaySettings();vp2s::setFloorReflections(false);
    vp2s::loadDisplaySettings(file);check(vp2s::floorReflections());
    vp2s::setFloorReflections(false);vp2s::saveDisplaySettings();vp2s::setFloorReflections(true);
    vp2s::loadDisplaySettings(file);check(!vp2s::floorReflections());
    check(!vp2s::ambientOcclusion());vp2s::setAmbientOcclusion(true);vp2s::saveDisplaySettings();vp2s::setAmbientOcclusion(false);
    vp2s::loadDisplaySettings(file);check(vp2s::ambientOcclusion() && !vp2s::floorReflections());
    vp2s::setAmbientOcclusion(false);vp2s::saveDisplaySettings();vp2s::setAmbientOcclusion(true);
    vp2s::loadDisplaySettings(file);check(!vp2s::ambientOcclusion());
    // Near cloud shadows: off by default, kept in display.ini.
    check(vp2s::nearCloudShadows()==0 && vp2s::nearCloudShadowStrength().ground==0);vp2s::setNearCloudShadows(1);
    {std::ifstream in(file);const std::string kept{std::istreambuf_iterator<char>(in),{}};check(kept.find("\nnear_cloud_shadows = faint")!=std::string::npos);}
    {std::ofstream out(file);out<<"near_cloud_shadows = medium\n";}vp2s::loadDisplaySettings(file);check(vp2s::nearCloudShadows()==2);
    {const auto s=vp2s::nearCloudShadowStrength();check(s.ground<1 && s.wall<s.ground && s.wall>0);}
    vp2s::setNearCloudShadows(0);
    // They keep one size and drift slowly: the same place an hour later differs by whole pictures at most, never faster.
    {const auto uv=[](float px,double drift){return vp2s::nearCloudShadowUv({px,-100,700},drift);};
     check(std::abs(uv(1900,0)[0]-uv(100,0)[0]-1)<1.e-5f && std::abs(uv(1900,252000)[0]-uv(100,252000)[0]-1)<1.e-5f);
     vp2s::updateWideFactor(1000,false);const double a=vp2s::nearCloudShadowDrift();vp2s::updateWideFactor(1060,false);const double b=vp2s::nearCloudShadowDrift();
     check(std::abs(b-a-70)<1.e-6);check(std::abs(uv(100,a)[0]-uv(100,b)[0])<.05f);}
    std::filesystem::remove(file);std::filesystem::remove(file.parent_path());
    std::puts("widescreen cameras: ok");return 0;
}catch(const std::exception &e){std::fprintf(stderr,"%s\n",e.what());return 1;}}
