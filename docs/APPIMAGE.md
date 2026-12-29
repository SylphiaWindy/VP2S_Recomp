# The Linux AppImage

`VP2S_Recomp-<version>-x86_64.AppImage` is the Linux release with everything the build needs inside: GCC, CMake, Ninja, Python,
a small static FFmpeg and the development files. It is for systems that cannot install packages, such as SteamOS and its
like. The game itself is still built on the player's PC from their own disc image.

| Part | Where |
|---|---|
| Launcher, sources, `kit/` | in the AppImage (read-only) |
| `build/`, `game/` | `VP2S_Recomp/` beside the AppImage; if that cannot be written, in the user folder (`VP2S_APPIMAGE_WORK` picks another) |
| Saves and settings | `~/.local/share/vp2s-bozoengine`, as with the `.tar.gz` |
| `~/.local/share/vp2s-bozoengine/app` | a link to the mounted files, made again at each start (CMake records paths) |

`--build <disc image>` builds the game without the launcher; `--play` starts it. The system still provides glibc (2.28 or
newer), the graphics driver, and the X11 or Wayland and audio libraries, which SDL opens at run time.

**Update** in the launcher downloads the release's new AppImage beside this one (`.<name>.vp2s-new`), checks it against its
`.sha256` and renames it over this one (`tools/apply_update.py --appimage`), then starts it. The file keeps its name, so a
Steam shortcut still works, but a version in the name is then the old one: the launcher shows the real one. Where the folder
cannot be written, the launcher asks to download the new one by hand.

## Making it

On Linux, after `tools/make_release.py --linux`:

1. The compiler set, a conda-forge environment at a path that names nobody (it is written into some programs):
   ```bash
   micromamba create -p /var/tmp/vp2s-env -c conda-forge gcc_impl_linux-64=15 gxx_impl_linux-64=15 binutils_impl_linux-64 \
     sysroot_linux-64=2.28 cmake ninja pkg-config python=3.13 make xorg-libx11 xorg-libxext xorg-libxcursor xorg-libxi \
     xorg-libxfixes xorg-libxrandr xorg-libxscrnsaver xorg-libxtst xorg-xorgproto wayland libxkbcommon libegl-devel \
     libgl-devel libglvnd-devel pulseaudio-client alsa-lib libudev pipewire libdecor squashfs-tools
   ```
2. `bash tools/build_appimage_ffmpeg.sh`: FFmpeg, static, with only what the engine uses (`mpeg2video`, `ipu` and their
   parsers), built with that compiler into `/var/tmp/vp2s-ffmpeg`.
3. `runtime-x86_64` from <https://github.com/AppImage/type2-runtime/releases>.
4. `python3 tools/make_appimage.py --release <the .tar.gz> --env /var/tmp/vp2s-env --ffmpeg /var/tmp/vp2s-ffmpeg --runtime <file>
   --font-dir <Exo 2's folder> --out <folder>`

The tool copies the needed part of the environment, builds the launcher again with it, adds the packages' licences with the
addresses of their sources (`LICENSES/toolchain/PACKAGES.txt`), and refuses files that name the home folder it was made in.
