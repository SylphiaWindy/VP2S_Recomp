#include "disc_warmer.h"
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <winioctl.h>
#endif
namespace vp2s {
#ifdef _WIN32
namespace {
constexpr uint64_t kSpare=4ull<<30;   // left free beside the image

bool seekPenalty(const std::filesystem::path &file){
    wchar_t root[MAX_PATH]{},volume[MAX_PATH]{};
    if(!GetVolumePathNameW(file.c_str(),root,MAX_PATH) || !GetVolumeNameForVolumeMountPointW(root,volume,MAX_PATH))return false;
    std::wstring name=volume;if(!name.empty() && name.back()==L'\\')name.pop_back();
    const HANDLE h=CreateFileW(name.c_str(),0,FILE_SHARE_READ|FILE_SHARE_WRITE,nullptr,OPEN_EXISTING,0,nullptr);
    if(h==INVALID_HANDLE_VALUE)return false;
    STORAGE_PROPERTY_QUERY query{};query.PropertyId=StorageDeviceSeekPenaltyProperty;query.QueryType=PropertyStandardQuery;
    DEVICE_SEEK_PENALTY_DESCRIPTOR answer{};DWORD got=0;
    const bool ok=DeviceIoControl(h,IOCTL_STORAGE_QUERY_PROPERTY,&query,sizeof(query),&answer,sizeof(answer),&got,nullptr);
    CloseHandle(h);return ok && got>=sizeof(answer) && answer.IncursSeekPenalty;
}
void warm(const std::string &name,const std::atomic<bool> &stop){
    const auto file=std::filesystem::path(name);if(!seekPenalty(file))return;
    const HANDLE h=CreateFileW(file.c_str(),GENERIC_READ,FILE_SHARE_READ|FILE_SHARE_WRITE|FILE_SHARE_DELETE,nullptr,OPEN_EXISTING,0,nullptr);
    if(h==INVALID_HANDLE_VALUE)return;
    LARGE_INTEGER size{};GetFileSizeEx(h,&size);MEMORYSTATUSEX memory{};memory.dwLength=sizeof(memory);GlobalMemoryStatusEx(&memory);
    if(memory.ullAvailPhys<uint64_t(size.QuadPart)+kSpare){
        std::fprintf(stderr,"[vp2s:disc] %s is on a hard disk; not read ahead: %.1f GB of memory free\n",name.c_str(),double(memory.ullAvailPhys)/(1<<30));
        CloseHandle(h);return;}
    FILE_IO_PRIORITY_HINT_INFO hint{};hint.PriorityHint=IoPriorityHintLow;SetFileInformationByHandle(h,FileIoPriorityHintInfo,&hint,sizeof(hint));
    std::vector<char> block(1u<<20);uint64_t done=0;DWORD got=0;const auto from=std::chrono::steady_clock::now();
    while(!stop && ReadFile(h,block.data(),DWORD(block.size()),&got,nullptr) && got)done+=got;
    CloseHandle(h);
    std::fprintf(stderr,"[vp2s:disc] %s: %.2f GB read ahead in %.1f s\n",name.c_str(),double(done)/(1<<30),
                 std::chrono::duration<double>(std::chrono::steady_clock::now()-from).count());
}
}
DiscWarmer::DiscWarmer(std::vector<std::string> images){
    if(const char *off=std::getenv("VP2S_DISC_WARM");off && *off=='0')return;
    std::vector<std::string> once;
    for(auto &image:images)if(!image.empty() && std::find(once.begin(),once.end(),image)==once.end())once.push_back(std::move(image));
    worker=std::thread([this,once=std::move(once)]{
        SetThreadPriority(GetCurrentThread(),THREAD_PRIORITY_LOWEST);
        for(const auto &image:once)if(!stop)try{warm(image,stop);}catch(const std::exception &){}});
}
#else
DiscWarmer::DiscWarmer(std::vector<std::string>){}
#endif
DiscWarmer::~DiscWarmer(){stop=true;if(worker.joinable())worker.join();}
}
