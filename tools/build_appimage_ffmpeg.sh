#!/bin/bash
# The small static FFmpeg of the Linux AppImage (docs/APPIMAGE.md): only the MPEG-1/2 and IPU video decoders the engine
# uses, LGPL, built with the AppImage's own compiler so that it needs no newer glibc.
#
#   tools/build_appimage_ffmpeg.sh [prefix] [compiler environment] [work folder]
#
# Defaults: /var/tmp/vp2s-ffmpeg /var/tmp/vp2s-env /var/tmp/vp2s-ffmpeg-work. Paths that name nobody: FFmpeg writes its
# configuration, with them, into the library. The release tarball is downloaded into the work folder unless it is there.
set -euo pipefail
PREFIX=${1:-/var/tmp/vp2s-ffmpeg}; ENV=${2:-/var/tmp/vp2s-env}; WORK=${3:-/var/tmp/vp2s-ffmpeg-work}
VERSION=9.0.2
SHA256=8c3850283eb25fa026482078a04051e0be17347b09ef81a0849bec15a96e002e
URL=https://ffmpeg.org/releases/ffmpeg-$VERSION.tar.xz
TOOL=$ENV/bin/x86_64-conda-linux-gnu

[ -x "$TOOL-gcc" ] || { echo "no $TOOL-gcc: make the compiler environment first (docs/APPIMAGE.md)" >&2; exit 1; }
mkdir -p "$WORK"; cd "$WORK"
TAR=ffmpeg-$VERSION.tar.xz
[ -f "$TAR" ] || { curl -fsSL -o "$TAR.part" "$URL"; mv "$TAR.part" "$TAR"; }
echo "$SHA256  $TAR" | sha256sum -c -
rm -rf "ffmpeg-$VERSION"; tar xJf "$TAR"; cd "ffmpeg-$VERSION"

# A clean environment: nothing of this PC's (CFLAGS, a home folder) gets into the build.
clean() { env -i PATH=/usr/bin:/bin HOME=/var/tmp "$@"; }
OPTIONS=(--prefix="$PREFIX" --cc="$TOOL-gcc" --ar="$TOOL-ar" --nm="$TOOL-nm" --ranlib="$TOOL-ranlib" --strip="$TOOL-strip"
  --enable-static --disable-shared --enable-pic --disable-everything --disable-autodetect --disable-programs --disable-doc
  --disable-network --disable-avdevice --disable-avformat --disable-avfilter --disable-swscale --disable-swresample
  --enable-decoder=mpeg2video,mpeg1video,ipu --enable-parser=mpegvideo,ipu --disable-debug --disable-x86asm)
clean ./configure "${OPTIONS[@]}" > configure.log
grep -q '^License: LGPL' configure.log || { echo 'not an LGPL build:' >&2; grep '^License' configure.log >&2; exit 1; }
clean make -j "$(nproc)" > make.log 2>&1 || { tail -30 make.log >&2; exit 1; }
clean make install > /dev/null
cp COPYING.LGPLv2.1 LICENSE.md "$PREFIX/"
printf 'FFmpeg %s, unchanged: %s\nSHA-256 %s\nconfigured: %s\n' "$VERSION" "$URL" "$SHA256" "${OPTIONS[*]}" > "$PREFIX/SOURCE.txt"
ls -l "$PREFIX"/lib/*.a
