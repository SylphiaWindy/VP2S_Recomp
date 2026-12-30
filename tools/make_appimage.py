#!/usr/bin/env python3
"""Makes VP2S_Recomp-<version>-x86_64.AppImage from the Linux release (tools/make_release.py --linux): the same launcher
and sources, with the compiler, CMake, Ninja, Python, FFmpeg and the development files the build needs, so that systems
without them (SteamOS and its like) need no package. Run on Linux:

  python3 tools/make_appimage.py --release VP2S_Recomp-<version>-linux.tar.gz --env <prefix> --ffmpeg <prefix>
      --runtime runtime-x86_64 --font-dir <folder> --out <folder>

--env is a conda-forge environment (relocatable programs, glibc 2.28 as the target; docs/APPIMAGE.md has its package list),
--ffmpeg a folder with include/ and lib/ (static libavcodec and libavutil), --runtime the AppImage project's static runtime.
The AppImage is read-only: AppRun gives the launcher a work folder (VP2S_Recomp/ beside the AppImage) for build/ and game/,
and a fixed link to the mounted files (<user folder>/app), as CMake records paths and the mount's changes at each start.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tarfile

TRIPLET = 'x86_64-conda-linux-gnu'
TOP = 'VP2S_Recomp'
GCC_TOOLS = ('gcc', 'g++', 'ar', 'as', 'ld', 'ld.bfd', 'nm', 'objcopy', 'objdump', 'ranlib', 'readelf', 'strip', 'gcc-ar', 'gcc-nm',
             'gcc-ranlib')
PROGRAMS = ('cmake', 'ninja', 'wayland-scanner', 'python3.13')
# What SDL opens at run time: only its headers and names are used here, the player's own libraries run.
LIBRARIES = ('X11', 'X11-xcb', 'xcb', 'Xext', 'Xcursor', 'Xi', 'Xfixes', 'Xrandr', 'Xss', 'Xtst', 'Xrender', 'wayland-client',
             'wayland-egl', 'wayland-cursor', 'EGL', 'GL', 'xkbcommon', 'decor-0', 'dbus-1', 'pulse', 'pulse-simple', 'pipewire-0.3',
             'asound', 'udev', 'drm')
HEADERS = ('X11', 'xcb', 'wayland-*.h', 'xkbcommon', 'EGL', 'GL', 'KHR', 'glvnd', 'alsa', 'asoundlib.h', 'pulse', 'pipewire-0.3',
           'spa-0.2', 'libdecor-0', 'dbus-1.0', 'libudev.h', 'libdrm', 'xf86drm*.h', 'libsync.h')
MODULES = ('x11', 'x11-xcb', 'xcb', 'xau', 'xdmcp', 'pthread-stubs', 'xext', 'xcursor', 'xi', 'xfixes', 'xrandr', 'xscrnsaver', 'xtst',
           'xrender', 'wayland-client', 'wayland-egl', 'wayland-cursor', 'wayland-scanner', 'wayland-egl-backend', 'egl', 'gl', 'glx',
           'libglvnd', 'xkbcommon', 'libdecor-0', 'dbus-1', 'libpulse', 'libpulse-simple', 'libpipewire-0.3', 'libspa-0.2', 'alsa',
           'libudev', 'libdrm', 'libffi')
# Their recipes are not in the packages.
GNU_SOURCES = (('gcc_impl', 'https://ftp.gnu.org/gnu/gcc/gcc-%s/'), ('gxx_impl', 'https://ftp.gnu.org/gnu/gcc/gcc-%s/'),
               ('libstdcxx', 'https://ftp.gnu.org/gnu/gcc/gcc-%s/'), ('libgcc', 'https://ftp.gnu.org/gnu/gcc/gcc-%s/'),
               ('binutils_impl', 'https://ftp.gnu.org/gnu/binutils/binutils-%s.tar.xz'),
               ('ld_impl', 'https://ftp.gnu.org/gnu/binutils/binutils-%s.tar.xz'),
               ('sysroot', 'https://ftp.gnu.org/gnu/glibc/glibc-%s.tar.xz'))
PYTHON_LEFT_OUT = {'test', 'idlelib', 'tkinter', 'turtledemo', 'ensurepip', 'site-packages', '__pycache__', 'lib2to3'}
SYSTEM_LIBRARIES = re.compile(r'(ld-linux-x86-64|lib(c|m|dl|rt|pthread|util|resolv|nsl|crypt|anl))\.so')

TOOLCHAIN_CMAKE = '''# The compiler set of the AppImage (tools/make_appimage.py). CMake finds headers and libraries only in the kit.
set(VP2S_TOOLS "${CMAKE_CURRENT_LIST_DIR}")
get_filename_component(VP2S_KIT "${VP2S_TOOLS}/.." ABSOLUTE)
set(CMAKE_C_COMPILER "${VP2S_TOOLS}/bin/gcc")
set(CMAKE_CXX_COMPILER "${VP2S_TOOLS}/bin/g++")
set(CMAKE_FIND_ROOT_PATH "${VP2S_TOOLS}" "${VP2S_TOOLS}/x86_64-conda-linux-gnu/sysroot" "${VP2S_KIT}")
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)
set(PKG_CONFIG_EXECUTABLE "${VP2S_TOOLS}/bin/pkg-config" CACHE FILEPATH "")
set(CMAKE_C_FLAGS_INIT "-idirafter ${VP2S_TOOLS}/include")
set(CMAKE_CXX_FLAGS_INIT "-idirafter ${VP2S_TOOLS}/include")
# glibc 2.28 still has these apart from libc, and static libraries (FFmpeg) do not name them.
set(CMAKE_C_STANDARD_LIBRARIES_INIT "-lpthread -ldl -lm")
set(CMAKE_CXX_STANDARD_LIBRARIES_INIT "-lpthread -ldl -lm")
foreach(kind EXE SHARED MODULE)
    set(CMAKE_${kind}_LINKER_FLAGS_INIT "-static-libgcc -static-libstdc++ -Wl,-rpath-link,${VP2S_TOOLS}/lib")
endforeach()
'''

APPRUN = '''#!/bin/sh
# VP2S_Recomp's AppImage (tools/make_appimage.py).
#   (no argument)       the launcher
#   --build <image>     builds the game from your disc image without the launcher
#   --play [options]    starts the built game
here="$(dirname "$(readlink -f "$0")")"
user="${PS2X_USER_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/vp2s-bozoengine}"
mkdir -p "$user" || exit 1
work="${VP2S_APPIMAGE_WORK:-}"
if [ -z "$work" ]; then
    work="$(dirname "$(readlink -f "${APPIMAGE:-$user/x}")")/VP2S_Recomp"
    if ! mkdir -p "$work" 2>/dev/null || [ ! -w "$work" ]; then
        work="$user/VP2S_Recomp"
    fi
fi
mkdir -p "$work" || exit 1
work="$(readlink -f "$work")"
export VP2S_APPIMAGE_WORK="$work"
# CMake records paths and the mount point is another one at each start: everything goes through this link.
ln -sfn "$here/VP2S_Recomp" "$user/app.$$" && mv -Tf "$user/app.$$" "$user/app" || exit 1
app="$user/app"
case "${1:-}" in
--build)
    [ -n "${2:-}" ] || { echo "--build needs your disc image" >&2; exit 2; }
    disc="$(readlink -f "$2")"; shift 2
    exec "$app/kit/toolchain/bin/python3" -I -X utf8 "$app/source/tools/vp2s_build.py" --kit "$app/kit" --disc "$disc" \\
        --out "$work/build" --game "$work/game" "$@"
    ;;
--play)
    shift
    [ -x "$work/game/play_vp2s.sh" ] || { echo "no game in $work/game yet" >&2; exit 1; }
    exec "$work/game/play_vp2s.sh" "$@"
    ;;
esac
exec "$here/VP2S_Recomp/vp2s-launcher" --release "$app" "$@"
'''

DESKTOP = '''[Desktop Entry]
Type=Application
Name=VP2S Launcher
Comment=Valkyrie Profile 2: Silmeria, native port
Exec=vp2s-launcher
Icon=vp2s
Categories=Game;
Terminal=false
'''


def log(text):
    print(text, flush=True)


def fail(text):
    raise SystemExit('ERROR ' + text)


def is_elf(path):
    try:
        with open(path, 'rb') as f:
            return f.read(4) == b'\x7fELF'
    except OSError:
        return False


def needed(path):
    out = subprocess.run(['readelf', '-d', path], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True).stdout
    return re.findall(r'\(NEEDED\)\s+Shared library: \[([^\]]+)\]', out)


def soname(path):
    out = subprocess.run(['readelf', '-d', path], stdout=subprocess.PIPE, universal_newlines=True).stdout
    return re.search(r'\(SONAME\)\s+Library soname: \[([^\]]+)\]', out).group(1)


def check_sdl(build):
    """SDL opens the player's libraries by name: a full version (libXi.so.6.1.0) would only fit this set's own."""
    config = glob.glob(os.path.join(build, '_deps', 'sdl3-build', '**', 'SDL_build_config.h'), recursive=True)[0]
    with open(config) as f:
        text = f.read()
    names = re.findall(r'^#define \w+ "(lib[^"]+)"', text, re.M)
    bad = [n for n in names if not re.search(r'\.so(\.\d+)?$', n) and not n.startswith('libpipewire-')]
    if bad:
        fail('SDL would open %s' % ', '.join(bad))
    for need in ('SDL_VIDEO_DRIVER_X11 1', 'SDL_VIDEO_DRIVER_WAYLAND 1', 'HAVE_DBUS_DBUS_H 1', 'HAVE_LIBUDEV_H 1'):
        if '#define ' + need not in text:
            fail('SDL was built without %s' % need.split()[0])


class Tools:
    def __init__(self, env, dest):
        self.env, self.dest = env, dest

    def copy(self, rel):
        """A file or link of the environment, at the same place; a link's target comes along."""
        src, dst = os.path.join(self.env, rel), os.path.join(self.dest, rel)
        if os.path.lexists(dst):
            return
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.islink(src):
            target = os.readlink(src)
            if os.path.isabs(target):
                fail('%s is an absolute link' % src)
            os.symlink(target, dst)
            self.copy(os.path.relpath(os.path.normpath(os.path.join(os.path.dirname(src), target)), self.env))
        elif os.path.isfile(src):
            shutil.copy2(src, dst)
        else:
            fail('%s is missing' % src)

    def tree(self, rel, skip=lambda rel: False):
        base = os.path.join(self.env, rel)
        for folder, dirs, names in os.walk(base):
            at = os.path.relpath(folder, self.env)
            dirs[:] = [d for d in dirs if not skip(os.path.join(at, d))]
            for n in names + [d for d in dirs if os.path.islink(os.path.join(folder, d))]:
                r = os.path.join(at, n)
                p = os.path.join(folder, n)
                if skip(r) or os.path.islink(p) and not os.path.exists(p):
                    continue
                if os.path.islink(p) and os.path.isdir(p):
                    os.makedirs(os.path.dirname(os.path.join(self.dest, r)), exist_ok=True)
                    if not os.path.lexists(os.path.join(self.dest, r)):
                        os.symlink(os.readlink(p), os.path.join(self.dest, r))
                    continue
                self.copy(r)

    def fill(self):
        gcc = os.path.relpath(glob.glob(os.path.join(self.env, 'libexec/gcc', TRIPLET, '*'))[0], self.env)
        for t in GCC_TOOLS:
            self.copy('bin/%s-%s' % (TRIPLET, t))
            if not os.path.lexists(os.path.join(self.dest, 'bin', t)):
                os.symlink('%s-%s' % (TRIPLET, t), os.path.join(self.dest, 'bin', t))
        for alias, t in (('cc', 'gcc'), ('c++', 'g++'), ('python3', 'python3.13')):
            os.symlink(t, os.path.join(self.dest, 'bin', alias))
        for t in PROGRAMS:
            self.copy('bin/' + t)
        self.copy('bin/pkg-config.bin')
        with open(os.path.join(self.dest, 'bin/pkg-config'), 'w') as f:
            f.write('#!/bin/sh\nexec "$(dirname "$0")/pkg-config.bin" "$@"\n')
        os.chmod(os.path.join(self.dest, 'bin/pkg-config'), 0o755)
        self.tree(gcc, lambda r: re.search(r'/(plugin|install-tools|cc1obj|cc1objplus|addr2line|elfedit|size|strings|c\+\+filt)$', r))
        # Without conda's "specs" file: it writes this environment's folder into every program as a search path.
        self.tree('lib/gcc', lambda r: re.search(r'/(specs|builtin\.specs|plugin|install-tools|finclude|lib(asan|tsan|hwasan|lsan|ubsan|itm|gomp|'
                                                 r'quadmath|cc1|sanitizer|gfortran)[^/]*)$', r))
        self.tree(TRIPLET, lambda r: re.search(r'/sysroot/(usr/)?(share|sbin|libexec|bin|etc)$|/bin/(gprof|elfedit|addr2line|size|strings|'
                                               r'c\+\+filt)$|/sysroot/usr/lib64/(locale|gconv|audit)$|_p\.a$', r))
        shutil.copytree(os.path.join(self.env, 'include', 'c++'), os.path.join(self.dest, 'include', 'c++'), symlinks=True) \
            if os.path.isdir(os.path.join(self.env, 'include', 'c++')) else None
        cmake = os.path.basename(glob.glob(os.path.join(self.env, 'share/cmake-*'))[0])
        self.tree('share/' + cmake, lambda r: re.search(r'/(Help|completions|editors)$', r))
        self.tree('lib/python3.13', lambda r: os.path.basename(r) in PYTHON_LEFT_OUT or r.endswith(('.a', '.pyc')) or 'config-3.13' in r
                  or re.search(r'/(_tkinter|_test\w*|_xxtest\w*|_ctypes_test)\.', r))
        for name in LIBRARIES:
            self.copy('lib/lib%s.so' % name)
            # and its run-time name (libXi.so.6): SDL's CMake takes the name to open from there
            self.copy('lib/' + soname(os.path.join(self.env, 'lib', 'lib%s.so' % name)))
        for pattern in HEADERS:
            found = glob.glob(os.path.join(self.env, 'include', pattern))
            if not found:
                fail('no header %s' % pattern)
            for p in found:
                rel = os.path.relpath(p, self.env)
                self.tree(rel) if os.path.isdir(p) else self.copy(rel)
        self.tree('lib/dbus-1.0')
        for m in MODULES:
            for d in ('lib', 'share'):
                rel = '%s/pkgconfig/%s.pc' % (d, m)
                if os.path.exists(os.path.join(self.env, rel)):
                    self.copy(rel)
        self.tree('share/pkgconfig', lambda r: 'proto' not in os.path.basename(r) and not r.endswith('pkgconfig'))
        for p in glob.glob(os.path.join(self.dest, '*/pkgconfig/*.pc')):
            with open(p, encoding='utf-8') as f:
                text = f.read()
            with open(p, 'w', encoding='utf-8') as f:
                f.write(text.replace(self.env, '${pcfiledir}/../..'))
        self.libraries()
        with open(os.path.join(self.dest, 'vp2s_toolchain.cmake'), 'w') as f:
            f.write(TOOLCHAIN_CMAKE)

    def libraries(self):
        """The libraries the copied programs load, and those these load."""
        sysroot = os.path.join(self.dest, TRIPLET, 'sysroot')
        todo = [os.path.join(d, n) for d, _s, names in os.walk(self.dest) if not d.startswith(sysroot) for n in names]
        seen = set()
        while todo:
            p = todo.pop()
            if os.path.islink(p) or not is_elf(p):
                continue
            for lib in needed(p):
                if lib in seen or SYSTEM_LIBRARIES.match(lib):
                    continue
                seen.add(lib)
                rel = next((r for r in ('lib/' + lib, 'lib/pulseaudio/' + lib) if os.path.exists(os.path.join(self.env, r))), None)
                if not rel:
                    fail('%s needs %s, which the environment does not have' % (p, lib))
                self.copy(rel)
                todo.append(os.path.realpath(os.path.join(self.dest, rel)))

    def strip(self):
        strip = os.path.join(self.env, 'bin', TRIPLET + '-strip')
        for d, _s, names in os.walk(self.dest):
            for n in names:
                p = os.path.join(d, n)
                if os.path.islink(p) or '/sysroot/' in p or '/pkgconfig/' in p:
                    continue
                if is_elf(p) and not n.endswith('.o') or n.endswith('.a'):
                    mode = os.stat(p).st_mode
                    os.chmod(p, mode | 0o200)
                    subprocess.run([strip, '--strip-debug' if n.endswith('.a') else '--strip-unneeded', p], check=True)
                    os.chmod(p, mode)


def licences(env, tools, dest):
    """The bundled packages' licences, with where each package and its source come from."""
    os.makedirs(dest)
    used = set(os.path.relpath(os.path.join(d, n), tools) for d, _s, names in os.walk(tools) for n in names)
    lines = ['The compiler set in kit/toolchain, unchanged programs of conda-forge (https://conda-forge.org) without debug',
             'information. Each package\'s recipe, with the address of its source code, is in the package at the address given.', '']
    for meta in sorted(glob.glob(os.path.join(env, 'conda-meta', '*.json'))):
        with open(meta) as f:
            m = json.load(f)
        if not used.intersection(m.get('files') or ()):
            continue
        lines.append('%s %s  (%s)\n    %s' % (m['name'], m['version'], m.get('license') or '?', m.get('url') or ''))
        pkg = m.get('extracted_package_dir') or (m.get('link') or {}).get('source') or ''
        src = os.path.join(pkg, 'info', 'licenses')
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dest, m['name']))
        recipe = os.path.join(pkg, 'info', 'recipe')
        for name in ('rendered_recipe.yaml', 'meta.yaml'):
            if os.path.isfile(os.path.join(recipe, name)):
                with open(os.path.join(recipe, name), encoding='utf-8', errors='replace') as f:
                    urls = sorted(set(u for u in re.findall(r'\burl:\s*["\']?(\w+://\S+?)["\']?\s*$', f.read(), re.M)
                                      if '://conda.anaconda.org/' not in u))
                lines += ['    source: ' + u for u in urls]
                break
        for start, address in GNU_SOURCES:
            if m['name'].startswith(start):
                lines.append('    source: ' + address % m['version'])
    with open(os.path.join(dest, 'PACKAGES.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')


def icon_png(ico):
    with open(ico, 'rb') as f:
        data = f.read()
    best = b''
    for i in range(struct.unpack_from('<H', data, 4)[0]):
        size, at = struct.unpack_from('<II', data, 6 + 16 * i + 8)
        image = data[at:at + size]
        if image[:4] == b'\x89PNG' and len(image) > len(best):
            best = image
    if not best:
        fail('%s holds no PNG picture' % ico)
    return best


def build_launcher(root, tools, fonts, version, commit, work):
    """The launcher again with the bundled compiler: it then runs on glibc 2.28 and newer, and the set is proven."""
    deps, build = os.path.join(root, 'kit', 'deps'), os.path.join(work, 'launcher')
    env = {k: v for k, v in os.environ.items() if k in ('HOME', 'LANG', 'TMPDIR')}
    env['PATH'] = os.path.join(tools, 'bin') + ':/usr/bin:/bin'
    env['CMAKE_TOOLCHAIN_FILE'] = os.path.join(tools, 'vp2s_toolchain.cmake')
    env['PKG_CONFIG_LIBDIR'] = ':'.join(os.path.join(tools, d, 'pkgconfig') for d in ('lib', 'share'))
    with open(os.path.join(work, 'launcher.log'), 'w') as out:
        for cmd in (['cmake', '-S', os.path.join(root, 'source', 'launcher'), '-B', build, '-G', 'Ninja', '-DCMAKE_BUILD_TYPE=Release',
                     '-DFETCHCONTENT_FULLY_DISCONNECTED=ON', '-DFETCHCONTENT_SOURCE_DIR_SDL3=' + os.path.join(deps, 'sdl3-src'),
                     '-DFETCHCONTENT_SOURCE_DIR_IMGUI=' + os.path.join(deps, 'imgui-src'), '-DLAUNCHER_FONT_DIR=' + fonts,
                     '-DLAUNCHER_VERSION=' + version, '-DLAUNCHER_COMMIT=' + commit],
                    ['cmake', '--build', build, '-j', str(min(8, os.cpu_count() or 2))]):
            cmd[0] = os.path.join(tools, 'bin', 'cmake')
            if subprocess.run(cmd, env=env, stdout=out, stderr=subprocess.STDOUT).returncode:
                fail('the launcher does not build with the bundled compiler: %s' % out.name)
    check_sdl(build)
    dest = os.path.join(root, 'vp2s-launcher')
    os.remove(dest)
    shutil.copy2(os.path.join(build, 'vp2s-launcher'), dest)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    for name in ('release', 'env', 'ffmpeg', 'runtime', 'font-dir', 'out'):
        ap.add_argument('--' + name, required=True)
    args = ap.parse_args()
    for name in ('release', 'env', 'ffmpeg', 'runtime', 'font_dir', 'out'):
        setattr(args, name, os.path.realpath(getattr(args, name)))
    m = re.fullmatch(r'(VP2S_Recomp-(.+))-linux\.tar\.gz', os.path.basename(args.release))
    if not m:
        fail('%s is not a Linux release' % args.release)
    name, version = m.groups()
    work = os.path.join(args.out, 'work-appimage')
    shutil.rmtree(work, ignore_errors=True)
    app = os.path.join(work, 'AppDir')
    os.makedirs(app)
    with tarfile.open(args.release) as tf:
        tf.extractall(app, filter='data')
    root = os.path.join(app, TOP)
    with open(os.path.join(root, 'source', 'release.ini')) as f:
        ini = f.read()
        commit = re.search(r'^commit = (\w+)', ini, re.M).group(1)
        epoch = str(int(os.stat(os.path.join(root, 'source', 'release.ini')).st_mtime))
    log('[toolchain]')
    tools = os.path.join(root, 'kit', 'toolchain')
    os.makedirs(os.path.join(tools, 'bin'))
    t = Tools(args.env, tools)
    t.fill()
    t.strip()
    kit_ffmpeg = os.path.join(root, 'kit', 'ffmpeg')
    os.makedirs(os.path.join(kit_ffmpeg, 'lib'))
    for lib in ('avcodec', 'avutil'):
        shutil.copytree(os.path.join(args.ffmpeg, 'include', 'lib' + lib), os.path.join(kit_ffmpeg, 'include', 'lib' + lib))
        static = os.path.join(args.ffmpeg, 'lib', 'lib%s.a' % lib)
        if not os.path.isfile(static):
            fail('%s is missing: the game must carry its decoder inside' % static)
        shutil.copy2(static, os.path.join(kit_ffmpeg, 'lib'))
    for n in os.listdir(args.ffmpeg):
        if re.match(r'(COPYING|LICENSE|SOURCE)', n):
            d = os.path.join(root, 'LICENSES', 'libraries', 'ffmpeg')
            os.makedirs(d, exist_ok=True)
            shutil.copy2(os.path.join(args.ffmpeg, n), d)
    licences(args.env, tools, os.path.join(root, 'LICENSES', 'toolchain'))
    log('[launcher]')
    build_launcher(root, tools, args.font_dir, version, commit, work)
    log('[AppImage]')
    for d, dirs, _n in os.walk(root):
        if '__pycache__' in dirs:
            shutil.rmtree(os.path.join(d, '__pycache__'))
    with open(os.path.join(app, 'AppRun'), 'w') as f:
        f.write(APPRUN)
    os.chmod(os.path.join(app, 'AppRun'), 0o755)
    with open(os.path.join(app, 'vp2s.desktop'), 'w') as f:
        f.write(DESKTOP)
    with open(os.path.join(app, 'vp2s.png'), 'wb') as f:
        f.write(icon_png(os.path.join(root, 'source', 'launcher', 'vp2s.ico')))
    os.symlink('vp2s.png', os.path.join(app, '.DirIcon'))
    leaks = [p for p in (args.env, os.path.expanduser('~')) if len(p) > 5]
    for d, _s, names in os.walk(app):
        for n in names:
            p = os.path.join(d, n)
            if os.path.islink(p):
                if not os.path.exists(p) or not os.path.realpath(p).startswith(app):
                    fail('%s links outside (%s)' % (p, os.readlink(p)))
                continue
            with open(p, 'rb') as f:
                data = f.read()
            if leaks[-1].encode() in data:
                fail('%s holds this computer\'s home folder' % p)
    squash = os.path.join(work, 'app.squashfs')
    subprocess.run(['mksquashfs', app, squash, '-root-owned', '-noappend', '-comp', 'zstd', '-Xcompression-level', '19', '-b', '256K',
                    '-mkfs-time', epoch, '-no-progress', '-quiet'], check=True)
    result = os.path.join(args.out, name + '-x86_64.AppImage')
    with open(result, 'wb') as out:
        for part in (args.runtime, squash):
            with open(part, 'rb') as f:
                shutil.copyfileobj(f, out, 1 << 20)
    os.chmod(result, 0o755)
    h = hashlib.sha256()
    with open(result, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    with open(result + '.sha256', 'w', newline='\n') as f:
        f.write('%s *%s\n' % (h.hexdigest(), os.path.basename(result)))
    size = sum(os.lstat(os.path.join(d, n)).st_size for d, _s, names in os.walk(app) for n in names)
    log('%s: %.0f MB (unpacked %.0f MB), SHA-256 %s' % (result, os.path.getsize(result) / 1e6, size / 1e6, h.hexdigest()))


if __name__ == '__main__':
    sys.exit(main())
