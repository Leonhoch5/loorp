/* The band's half of test_system.c: the real light thread, power.c and talking code. Built as a library, so that loading it again is a restart. */
#include "../band/src/afe.c"
#undef U
#include "../band/src/power.c"
#include "../core/loorp_talk.c"
float band_offset; bool band_has_offset;
static ssize_t rd_(void *a, void *d, size_t n) { (void)a; memcpy(d, &band_offset, n); return (ssize_t)n; }
int settings_save_one(const char *k, const void *d, size_t n) { if (k[5] == '/') memcpy(&band_offset, d, n); return 0; }
void band_run(float offset, bool have) { power_init(); if (have) { band_offset = offset; settings_loorp("t", sizeof t_off, rd_, NULL); } afe_init(); thread_f(NULL, NULL, NULL); }
int band_why(void) { return power_why(); }
int band_cell_c100(void) { return afe_cell_temp(); }
