#pragma once
#include <atomic>
#include <string>
#include <thread>
#include <vector>
namespace vp2s {
// The disc images read once in the background into the system's file cache. The game's thread reads its disc as the
// game asks for it, an effect's files just before the effect: on a hard disk idle for some 8 seconds (its heads parked)
// that first read took 0.78 s, the picture and the sound stopped with it. Only for an image on a drive with a seek
// penalty, and only with memory to spare; low I/O priority, so the game's own reads go first. VP2S_DISC_WARM=0: off.
class DiscWarmer {
public:
    explicit DiscWarmer(std::vector<std::string> images);
    ~DiscWarmer();
    DiscWarmer(const DiscWarmer &)=delete;
    DiscWarmer &operator=(const DiscWarmer &)=delete;
private:
    std::atomic<bool> stop{false};
    std::thread worker;
};
}
