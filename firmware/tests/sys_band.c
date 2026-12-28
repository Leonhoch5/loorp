/* The band's half of test_system.c: the real light thread, power.c and talking code. Built as a library, so that loading it again is a restart. */
#include "../band/src/afe.c"
#undef U
#include "../band/src/power.c"
#include "../core/loorp_talk.c"
extern int world_kept; /* what the flash holds of "loorpm/v" */
float band_offset; bool band_has_offset;
static ssize_t rd_(void *a, void *d, size_t n) { (void)a; memcpy(d, &band_offset, n); return (ssize_t)n; }
int settings_save_one(const char *k, const void *d, size_t n) { if (k[5] == '/') memcpy(&band_offset, d, n); else world_kept = *(const uint8_t *)d; return 0; } /* loorp/t and loorpm/v */
static ssize_t rd2_(void *a, void *d, size_t n) { (void)a; (void)n; *(uint8_t *)d = (uint8_t)world_kept; return 1; }
void band_run(float offset, bool have) { power_init(); settings_loorp_moved("v", 1, rd2_, NULL); if (have) { band_offset = offset; settings_loorp("t", sizeof t_off, rd_, NULL); } afe_init(); thread_f(NULL, NULL, NULL); }
int band_why(void) { return power_why(); }
void band_keep(void) { power_keep(); }       /* the main loop does this every 10 s */
void band_checked(void) { power_checked(); } /* somebody has calibrated by hand */
