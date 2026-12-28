/* The release's launcher is built on a recent Linux and runs on older ones. glibc 2.43 gave these five functions a new
   version, which a program built there would ask for; the linker sends every call here (--wrap, launcher/CMakeLists.txt),
   to the version all x86-64 systems have. Without them the launcher needs glibc 2.38 (tools/make_release.py checks). */
#if defined(__x86_64__) && defined(__linux__)
float old_acosf(float), old_asinf(float), old_log10f(float), old_sqrtf(float), old_atan2f(float, float);
__asm__(".symver old_acosf,acosf@GLIBC_2.2.5");
__asm__(".symver old_asinf,asinf@GLIBC_2.2.5");
__asm__(".symver old_log10f,log10f@GLIBC_2.2.5");
__asm__(".symver old_sqrtf,sqrtf@GLIBC_2.2.5");
__asm__(".symver old_atan2f,atan2f@GLIBC_2.2.5");
float __wrap_acosf(float x) { return old_acosf(x); }
float __wrap_asinf(float x) { return old_asinf(x); }
float __wrap_log10f(float x) { return old_log10f(x); }
float __wrap_sqrtf(float x) { return old_sqrtf(x); }
float __wrap_atan2f(float y, float x) { return old_atan2f(y, x); }
#endif
