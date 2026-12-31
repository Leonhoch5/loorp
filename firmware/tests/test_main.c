/* The band's real main loop (band/src/main.c) and its memory (keep.c) on a computer, with a made-up arm, cell, clock and phone.
 * Every case runs in a process of its own, from the first start. What it cannot show: timing on the chip, drivers, radio. */
#define main band_main
#include "../band/src/main.c"
#undef main
#include "../band/src/keep.c"
#include <setjmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>
static const char *title;
static int64_t ms, head_at;
#define CHECK(c, ...) do { if (!(c)) { printf("FAIL  %s, line %d, at %.1f s: ", title, __LINE__, ms / 1000.); printf(__VA_ARGS__); puts(""); exit(1); } } while (0)
/* the world */
static bool skin = true, shake, on_head, still_arm = true, imu_dead, afe_dead, afe_hangs, true_temp, glare; static int ntc_c100 = 2300, cell_v = 3900, race; static double bpm = 57, jit = 20, noise = .02;
/* what the band did */
static int64_t fed, alive; static bool light, pending; static int64_t last_frame; static int calib = -99999, buzzes; static uint8_t reply_[256]; static int reply_n; static bool rebooted; static jmp_buf out; static void (*script)(void);
static uint8_t *nor_;
static NRF_POWER_Type pw_; static NRF_FICR_Type ficr_ = {{0x1234, 0x5678}}; NRF_POWER_Type *NRF_POWER = &pw_; NRF_FICR_Type *NRF_FICR = &ficr_; const struct device dev_flash = {1}, dev_wdt = {2};
static double u_(void) { return (rand() + 1.) / (RAND_MAX + 2.); } static double gs(void) { return sqrt(-2 * log(u_())) * cos(6.283185307 * u_()); }
static double hump(double x, double c, double w) { x = (x - c) / w; return exp(-.5 * x * x); }
int64_t k_uptime_get(void) { return ms; } uint32_t k_uptime_get_32(void) { return (uint32_t)ms; }
static void light_thread(void) { if (!afe_hangs && ms >= last_frame + 40) { last_frame += 40 * ((ms - last_frame) / 40); alive = ms; pending = light && !afe_dead; } }
static void dog(void) { CHECK(ms - fed <= 4000, "the watchdog has bitten"); }
int32_t k_sleep(k_timeout_t t) { int64_t end = t.abs ? t.ms : ms + t.ms; while (ms < end) { ms++; if (!race) light_thread(); if (head_at && ms > head_at) on_head = true; } dog(); if (t.abs) script(); return 0; }
int k_mutex_lock(struct k_mutex *m, k_timeout_t t) { (void)t; m->held++; return 0; } int k_mutex_unlock(struct k_mutex *m) { m->held--; return 0; }
void ble_tick(void) { if (race) { ms++; light_thread(); } } /* the light thread wins the processor right after the loop has read the clock */
bool device_is_ready(const struct device *d) { (void)d; return true; }
#define NOR (16 << 20)
int flash_read(const struct device *d, long a, void *b, size_t n) { (void)d; CHECK(a + (long)n <= NOR, "read past the end"); memcpy(b, nor_ + a, n); return 0; }
int flash_write(const struct device *d, long a, const void *b, size_t n) { (void)d; for (size_t i = 0; i < n; i++) { CHECK(nor_[a + (long)i] == 0xFF, "written twice without erasing"); nor_[a + (long)i] = ((const uint8_t *)b)[i]; } return 0; }
int flash_erase(const struct device *d, long a, size_t n) { (void)d; memset(nor_ + a, 0xFF, n); return 0; }
int wdt_install_timeout(const struct device *d, const struct wdt_timeout_cfg *c) { (void)d; (void)c; return 0; } int wdt_setup(const struct device *d, uint8_t o) { (void)d; (void)o; fed = ms; return 0; } int wdt_feed(const struct device *d, int c) { (void)d; (void)c; fed = ms; return 0; }
int bt_disable(void) { return 0; } void sys_reboot(int h) { (void)h; rebooted = true; longjmp(out, 1); }
int power_init(void) { return 0; } bool power_charging(void) { return on_head; } bool power_full(void) { return false; } bool power_heat(void) { return false; } uint8_t power_why(void) { return 0; } void power_keep(void) {} void power_checked(void) {} void power_worn(bool on) { (void)on; } uint8_t power_percent(void) { return 70; } bool power_low(void) { return cell_v < 3350 && !on_head; }
int out_init(void) { return 0; } int out_buzz(uint8_t e) { (void)e; buzzes++; return 0; } void out_side(bool g, bool r) { (void)g; (void)r; }
int afe_init(void) { light = true; last_frame = ms; return 0; } int afe_light(bool on) { light = on; return 0; } bool afe_simulated(void) { return false; } int afe_spo2(bool on) { (void)on; return 0; } int afe_red_ir(float v[2]) { (void)v; return -EAGAIN; }
int afe_temp(int16_t *c) { *c = 3300; return 0; } int afe_temp_set(int16_t c) { calib = c; true_temp = true; return 0; } bool afe_temp_true(void) { return true_temp; } int16_t afe_cell_temp(void) { return (int16_t)ntc_c100; } uint16_t afe_cell_mv(void) { return (uint16_t)cell_v; } uint16_t afe_head_mv(void) { return 0; } uint32_t afe_alive_at(void) { return (uint32_t)alive; } uint8_t afe_level(void) { return 3; }
int afe_ppg(float *g) { static double tb, rr = 1000, next = 1000; static float held = 200000; if (!pending) return -EAGAIN; pending = false; while (ms >= tb + next) { tb += next; rr = 60000 / bpm; next = rr + jit * gs(); }
    double s = 200000 - (skin ? 1500 * (hump((ms - tb) / rr, .2, .09) + .35 * hump((ms - tb) / rr, .5, .12)) : 0) + 1500 * noise * gs() + (shake ? 4000 * sin(ms * .011) : 0); if (glare) { *g = held; return 1; } held = *g = (float)s; return 0; }
int imu_init(void) { return imu_dead ? -1 : 0; } bool imu_alive(void) { return !imu_dead; } bool imu_take(float g[3]) { if (imu_dead) return false; double w = still_arm ? 0 : .6 * sin(ms * .0002); g[0] = (float)sin(w) + (shake ? .5f * sinf(ms * .011f) : 0) + .002f * (float)gs(); g[1] = .002f * (float)gs(); g[2] = (float)cos(w); return true; } bool imu_double_tap(void) { return false; }
static const uint32_t dummy_ = 0; static int nrd(void *c, uint32_t p, uint16_t o, void *b, size_t n) { (void)c; return flash_read(0, (2 << 20) + p * 4096l + o, b, n); } static int npg(void *c, uint32_t p, const void *b, size_t n) { (void)c; return flash_write(0, (2 << 20) + p * 4096l, b, n); } static int ner(void *c, uint32_t b) { (void)c; return flash_erase(0, (2 << 20) + b * 32768l, 32768); } static int nob(void *c, uint32_t b) { (void)c; (void)b; (void)dummy_; return 0; }
lp0_raw_t *raw_init(void) { static lp0_raw_t r; static const lp0_nand_t f = {0, nrd, npg, ner, nob, nob}; lp0_raw_open(&r, &f); return &r; }
void update_init(lp0_dev_t *d) { (void)d; } void update_tick(uint32_t n, bool p) { (void)n; (void)p; } int ble_init(lp0_dev_t *d, struct k_mutex *l) { (void)d; (void)l; return 0; } bool ble_forget(void) { return true; } bool ble_room(lp0_dev_t *d) { (void)d; return true; } bool ble_pairing(void) { return false; } bool ble_paired(void) { return false; } void ble_standard(uint16_t b, uint8_t c) { (void)b; (void)c; }
void ble_send(lp0_dev_t *d, const uint8_t *f, size_t n) { (void)d; if (f[0] & 128) { memcpy(reply_, f, n); reply_n = (int)n; } }
static void cmd(uint8_t c, const void *p, uint8_t n) { uint8_t f[64]; band.now_ms = (uint32_t)ms; lp0_receive(&band, f, lp0_frame(f, c, 1, p, n)); }
static void tell_time(uint32_t t) { uint8_t p[6] = {(uint8_t)t, (uint8_t)(t >> 8), (uint8_t)(t >> 16), (uint8_t)(t >> 24), 0, 0}; cmd(LP0_CMD_SET_TIME, p, 6); }
static int minutes(lp0_log_record_t *r, int max) { int n = 0; for (uint32_t i = logbook.first; i < logbook.next && n < max; i++) if (!lp0_log_get(&logbook, i, r + n)) n++; return n; }
static lp0_log_record_t M[4000]; static int64_t stop_at; static void until(void) { if (ms >= stop_at) longjmp(out, 2); }
static int run(double s) { stop_at = ms + (int64_t)(s * 1000); if (!script) script = until; int w = setjmp(out); if (!w) band_main(); return w; }
static void restart(void) { /* everything but `keep` is lost, as after a watchdog */ keep_t k = keep; keep_t *kk = &keep; ms = 0; fed = alive = last_frame = 0; memset(&band, 0, sizeof band); memset(&safety, 0, sizeof safety); memset(&ppg, 0, sizeof ppg); memset(&hrv, 0, sizeof hrv); memset(&logbook, 0, sizeof logbook); memset(&worn, 0, sizeof worn); memset(&motion, 0, sizeof motion); memset(&minute, 0, sizeof minute); t0 = 0; pending = false; *kk = k; pw_.RESETREAS = 2; rebooted = false; }
#define T0 1798400000u
/* ---- cases */
static void c_race(void) { race = 1; run(600); }
static void c_hang(void) { script = until; int s = 0; (void)s; stop_at = 60000; if (!setjmp(out)) band_main(); afe_hangs = true; light = false; int64_t t = ms; pid_t p = fork(); if (!p) { if (!freopen("/dev/null", "w", stdout)) _exit(2); stop_at = ms + 20000; restart(); if (!setjmp(out)) band_main(); _exit(0); } int st; waitpid(p, &st, 0); (void)t; CHECK(WEXITSTATUS(st) == 1, "a dead light thread must end in a restart"); }
static void s_day(void) { if (ms == 40) tell_time(T0); until(); }
static void c_night(void) { script = s_day; run(8 * 3600); int n = minutes(M, 4000), hr = 0, hv = 0, sl = 0, cf = 0, bad = 0; for (int i = 5; i < n; i++) { hr += abs(M[i].hr_x10 - 570) < 25; hv += M[i].rmssd_ms > 0; bad += M[i].rmssd_ms && abs(M[i].rmssd_ms - 28) > 12; sl += !!(M[i].flags & LP0_FLAG_ASLEEP); cf += M[i].confidence; CHECK(M[i].time - M[i - 1].time == 60 || M[i].time - M[i - 1].time == 61 || M[i].time - M[i - 1].time == 59, "minute %d jumps", i); CHECK(!(M[i].flags & LP0_FLAG_NO_CLOCK), "clock is known"); }
    CHECK(n >= 479 && hr > 470 && hv > 450 && !bad && sl > 465 && cf / n > 70, "minutes %d, pulse %d, variability %d, wild %d, asleep %d, confidence %d", n, hr, hv, bad, sl, cf / n); }
static void c_noclock(void) { run(300); int n = minutes(M, 99); CHECK(n >= 4 && (M[n - 1].flags & LP0_FLAG_NO_CLOCK) && M[n - 1].time < 1000, "must say that it has no clock"); }
static void s_keep(void) { if (ms == 40) tell_time(T0); if (ms == 400) { uint32_t a = T0 + 900; uint8_t p[5] = {(uint8_t)a, (uint8_t)(a >> 8), (uint8_t)(a >> 16), (uint8_t)(a >> 24), 14}; cmd(LP0_CMD_ALARM, p, 5); } until(); }
static void c_keep(void) { script = s_keep; run(600); script = until; restart(); run(200); CHECK(labs((long)band.unix_s - (long)(T0 + 800)) <= 3, "clock off by %ld s", (long)band.unix_s - (long)(T0 + 800)); CHECK(!buzzes, "too early"); ms = ms; restart(); run(200); CHECK(buzzes > 5, "the alarm is lost, %d", buzzes); int n = minutes(M, 99); CHECK(!(M[n - 1].flags & LP0_FLAG_NO_CLOCK), "clock known"); }
static void s_empty(void) { if (ms == 40) tell_time(T0); if (ms > 600000) cell_v = 3300; until(); }
static void c_empty(void) { script = s_empty; head_at = 48 * 3600000ll; pid_t dummy = 0; (void)dummy; stop_at = INT64_MAX; if (!setjmp(out)) band_main(); CHECK(rebooted, "must restart when the head comes"); CHECK(ms >= head_at, "too early"); long real = T0 + (long)(ms / 1000); script = until; cell_v = 3900; restart(); run(100); CHECK(labs((long)band.unix_s - real - 100) < 10, "clock is %.1f hours behind and claims to be right", (real + 100 - (long)band.unix_s) / 3600.); }
static void c_imu(void) { imu_dead = true; script = s_day; run(1800); int n = minutes(M, 99); for (int i = 3; i < n; i++) CHECK(!M[i].rmssd_ms && (M[i].flags & LP0_FLAG_SENSOR_FAULT), "variability %d without a motion sensor", M[i].rmssd_ms); CHECK(M[n - 1].hr_x10 > 540, "but the pulse goes on"); }
static void s_fault(void) { afe_dead = ms > 100000 && ms < 110000; until(); }
static void c_fault(void) { script = s_fault; run(900); CHECK(safety.led_on && !safety.fault && ppg.conf > .6f, "the light must come back"); }
static void s_glare(void) { glare = ms > 100000 && ms < 400000; until(); }
static void c_glare(void) { script = s_glare; run(395); CHECK(!safety.fault, "sunlight is no fault"); int n = minutes(M, 99); CHECK(M[n - 2].hr_x10 == 0 && !M[n - 2].rmssd_ms, "no pulse in glare, got %d", M[n - 2].hr_x10); ms = ms; }
static void c_table(void) { skin = false; script = s_day; run(2 * 3600); CHECK(calib == 2300, "calibrates itself on a table: %d", calib); int n = minutes(M, 200), w = 0; for (int i = 0; i < n; i++) w += M[i].hr_x10 > 0; CHECK(w <= 2, "a table has no pulse, %d minutes", w); }
static void c_arm(void) { script = s_day; run(2 * 3600); CHECK(calib == -99999, "never calibrates on an arm"); }
static void c_diag(void) { skin = false; run(100); cmd(LP0_CMD_DIAG, 0, 0); int z = reply_[4 + 22] | reply_[4 + 23] << 8; CHECK(reply_n == 5 + 1 + LP0_DIAG_SIZE && reply_[3] == 0, "answer of %d bytes", reply_n); CHECK(z == 1000, "without a pulse the noise is not known, but it says %d", z); CHECK(reply_[4 + 28] == MOVE_STILL, "lies still, but the live view says %d", reply_[4 + 28]); imu_dead = true; run(20); cmd(LP0_CMD_DIAG, 0, 0); CHECK(reply_[4 + 28] == MOVE_UNKNOWN, "no motion sensor, but the live view says %d", reply_[4 + 28]); }
static void c_noisy(void) { noise = .25; script = s_day; run(1800); int n = minutes(M, 99), h = 0; for (int i = 2; i < n; i++) { CHECK(!M[i].rmssd_ms, "variability %d from noise", M[i].rmssd_ms); h += M[i].hr_x10 > 0; } CHECK(h > 20, "pulse goes on"); cmd(LP0_CMD_DIAG, 0, 0); int z = reply_[4 + 22] | reply_[4 + 23] << 8; CHECK(z > 150, "noise reported as %d", z); }
static struct { const char *n; void (*f)(void); } L[] = {{"light thread runs right after the clock is read", c_race}, {"light thread dies", c_hang}, {"a night of 8 hours", c_night}, {"no phone yet", c_noclock}, {"two restarts: clock and alarm", c_keep}, {"cell empty for 2 days, then the head", c_empty}, {"motion sensor dead", c_imu}, {"light fails for 10 s", c_fault}, {"five minutes of glare", c_glare}, {"two hours on a table", c_table}, {"two hours on an arm", c_arm}, {"state without a pulse", c_diag}, {"very noisy light", c_noisy}};
int main(void) { int bad = 0; for (unsigned i = 0; i < ARRAY_SIZE(L); i++) { fflush(stdout); pid_t p = fork(); if (!p) { title = L[i].n; srand(3); nor_ = malloc(NOR); memset(nor_, 0xFF, NOR); L[i].f(); printf("ok    %s\n", title); fflush(stdout); _exit(0); } int st; waitpid(p, &st, 0); if (st) { bad++; if (!WIFEXITED(st)) printf("CRASH %s\n", L[i].n); } } printf(bad ? "main loop: %d FAILED\n" : "main loop: pass\n", bad); return bad != 0; }
