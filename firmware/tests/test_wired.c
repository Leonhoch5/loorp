/* The band's real light thread (band/src/afe.c), power.c and charge.c on a made-up board on its charging head. What the converter sees is volts, as on the board,
 * so this also tests the way from the pin to the decision. The head looks at the contacts 7 times a second and takes the 5 V away for 1 ms each time: that is in here, at
 * the right microsecond. Every case is a process of its own. What it cannot show: the real parts, noise, radio. test_charge.c tests the decisions alone. */
#include "../band/src/afe.c"
#undef U
#include "../band/src/power.c"
#include <setjmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>
static struct {
    double us, step, soc, cell, skin, room, watt, wd, rbad, gap_at; /* time, last model step, cell 0..1, degrees, extra heat, heartbeat timer s, bad contact ohm */
    bool head, latched, armed, arm, trip, open1, open2, off1, wet, dirty, slow_head;
    int edges, beats; double amp, most, hottest, charged; /* current now, highest, warmest cell, seconds with current */
} w;
static const char *title; static int kept = -1, step_n; static jmp_buf out; static double stop_s;
#define CHECK(c, ...) do { if (!(c)) { printf("FAIL  %s, line %d, at %.1f s: ", title, __LINE__, w.us / 1e6); printf(__VA_ARGS__); puts(""); exit(1); } } while (0)
static double ocv(void) { return 3.45 + .75 * w.soc; }
static bool supply(void) { return w.head && !w.latched && !w.wet; }             /* a stored fault pulls the contacts down, and the head switches off */
static bool gap(void) { return fmod(w.us - w.gap_at, 1e6 / 7) < (w.slow_head ? 1300 : 1000); }          /* the head is looking at the contacts */
static double vin(void) { return !supply() ? (w.head ? .22 : 0) : gap() ? .22 : 4.95 - w.amp * (2.5 + w.rbad); }
static double ohm(double t) { return 1e4 * exp(3435 * (1 / (t + 273.15) - 1 / 298.15)); }
void world_us(double u) { w.us += u; }
uint32_t world_ms(void) { return (uint32_t)(w.us / 1000); }
double world_volts(int a) {
    double r1 = w.open1 ? 1e9 : ohm(w.off1 ? w.room : w.cell), r2 = w.open2 ? 1e9 : ohm(w.cell), vp = supply() ? 4.95 - w.amp * 2.5 - .35 - (gap() ? .3 : 0) : 0; /* small capacitor behind the diode */
    return a == AIN_TEMP ? .48 - .0021 * (w.skin - 25) : a == AIN_CELL ? (ocv() + w.amp * .25) / 2 : a == AIN_HEAD ? vin() / 4.3 : a == AIN_NTC ? vp * r1 / (1e5 + r1) :
           a == AIN_TS ? (supply() && w.armed && !gap() ? 5e-5 * (r2 * 2e5 / (r2 + 2e5)) : 0) : .5;
}
void world_set(int pin, int v) {
    if (pin != P_arm_gpios) return;
    if (v && !w.arm) { w.edges++; w.beats++; w.wd = 1.4; if (supply() && !w.latched && w.edges > 1) w.armed = true; }
    w.arm = v;
}
void world_pin(int pin, int mode) { if (pin == P_fault_clear_gpios && mode == GPIO_OUTPUT_LOW && !w.trip) w.latched = false; }
int world_get(int pin) { return pin == P_fault_gpios ? w.latched : pin == P_chrg_gpios ? w.amp > .006 : 0; }
void world_wait(void) { /* to the next 40 ms, and what happened on the board until then */
    static double next; next = next ? next + 40000 : 40000; if (w.us < next) w.us = next;
    double dt = (w.us - w.step) / 1e6; w.step = w.us; w.wd -= dt;
    if (supply() && ((w.open1 ? 99 : w.off1 ? w.room : w.cell) > 36.2 || w.skin > 41.7 || w.trip)) w.latched = true;
    if (w.latched || w.wd <= 0 || !supply()) w.armed = false;
    if (!supply()) w.edges = 0;
    w.amp = w.armed && !w.open2 && w.cell < 40.8 && w.cell > .3 && w.soc < 1 ? fmin(.0285, (4.2 - ocv()) / .25) : 0;
    w.soc += w.amp * dt / 3600 / .12; double p = (supply() ? .02 : .002) + w.amp * (4.6 - ocv()) + (supply() ? w.watt : 0);
    w.cell += (p * 36 + w.room - w.cell) * dt / 240; w.skin += (p * 45 + w.room - w.skin) * dt / 200; w.hottest = fmax(w.hottest, w.cell); w.most = fmax(w.most, w.amp); w.charged += w.amp > .005 ? dt : 0;
    if (w.us / 1e6 >= stop_s) longjmp(out, 1);
    if (step_n++ % 250 == 0) power_keep(); /* the main loop does this every 10 s */
}
int settings_save_one(const char *k, const void *d, size_t n) { (void)n; if (!strcmp(k, "loorpq/v")) kept = *(const uint8_t *)d; return 0; }
static ssize_t rd(void *a, void *d, size_t n) { (void)a; (void)n; *(uint8_t *)d = (uint8_t)kept; return 1; }
static void boot(void) { w.room = w.cell = w.skin = 24; w.soc = .3; w.gap_at = 12345; power_init(); if (kept >= 0) settings_loorp_lock("v", 1, rd, NULL); afe_init(); }
static void run(double s) { stop_s = w.us / 1e6 + s; if (!setjmp(out)) thread_f(NULL, NULL, NULL); } /* the thread begins again at its first line, its memory stays */
#define ON (w.amp > .005)
static void c_start(void) { run(5); CHECK(!ON, "current without a head"); w.head = true; run(8); CHECK(ON, "the head is on for 8 s and nothing happens, reason %d", power_why()); CHECK(w.most < .034, "%.1f mA", w.most * 1e3); }
static void c_full(void) { w.head = true; run(8); CHECK(ON, "reason %d", power_why()); run(4.6 * 3600); CHECK(w.soc > .95 && power_full() && !ON, "after 4.6 h: %.0f %%, full %d, reason %d, current flowed for %.0f min", w.soc * 100, power_full(), power_why(), w.charged / 60); CHECK(w.hottest < 34, "%.1f C", w.hottest); run(1800); CHECK(!ON, "starts again though full"); w.head = false; run(60); w.soc = .5; w.head = true; run(8); CHECK(ON, "must charge again"); }
static void c_phase(void) { for (int i = 0; i < 40; i++) { w.gap_at = i * 3571; w.head = true; run(8); CHECK(ON, "contact check at %d us: nothing happens, reason %d", i * 3571, power_why()); w.head = false; run(20); } }
static void c_hours(void) { w.slow_head = true; w.head = true; w.soc = .1; run(3 * 3600); CHECK(ON && w.charged > 3 * 3600 - 20, "current only for %.0f of 180 min, reason %d", w.charged / 60, power_why()); }
static void c_worn(void) { power_worn(true); w.head = true; run(20); CHECK(!ON && power_why() == CH_WHY_WORN, "reason %d", power_why()); power_worn(false); run(8); CHECK(ON, "pulse gone, reason %d", power_why()); power_worn(true); run(2.4); CHECK(!ON, "put on while charging: the heartbeat timer ends it after 0.4 to 2.4 s"); double q = w.charged; run(60); CHECK(w.charged == q, "starts again on a wrist"); }
static void c_hot(void) { w.head = true; run(8); CHECK(ON, "start"); w.watt = .6; double t = w.us; while (ON && w.us - t < 3600e6) run(1); CHECK(!ON && w.cell > 33 && w.cell < 35.6 && power_heat(), "stopped at %.1f C, reason %d", w.cell, power_why()); w.watt = 0; run(1800); CHECK(ON, "cool again: must go on, reason %d", power_why()); }
static void c_cold(void) { w.room = w.cell = w.skin = 3; w.head = true; run(20); CHECK(!ON && power_why() == CH_WHY_CELL_COLD, "reason %d", power_why()); w.room = w.cell = w.skin = 15; run(8); CHECK(ON, "15 C, reason %d", power_why()); }
static void c_trip(void) { w.head = true; run(8); CHECK(ON, "start"); w.trip = true; run(.2); w.trip = false; run(60); CHECK(!ON && w.latched && power_why() == CH_WHY_FAULT && kept == 1, "reason %d, kept %d", power_why(), kept); w.head = false; run(30); w.head = true; run(60); CHECK(!ON, "must wait for the owner"); power_checked(); run(30); CHECK(ON && kept == 0, "released: must charge, reason %d, kept %d", power_why(), kept); }
static void c_restart(void) { kept = 1; settings_loorp_lock("v", 1, rd, NULL); w.latched = true; w.head = true; run(60); CHECK(!ON && w.latched, "a restart must not forget the fault"); power_checked(); run(30); CHECK(ON, "released, reason %d", power_why()); }
static void c_open1(void) { w.open1 = w.head = true; run(30); CHECK(!ON && w.charged == 0, "charged without sensor 1"); }
static void c_open2(void) { w.open2 = w.head = true; run(30); CHECK(!ON && power_why() == CH_WHY_SENSOR, "reason %d", power_why()); w.open2 = false; w.head = false; run(20); w.head = true; run(8); CHECK(ON, "repaired, reason %d", power_why()); }
static void c_pull(void) { w.head = true; run(60); CHECK(ON, "start"); w.open1 = true; run(1); CHECK(!ON && w.latched, "sensor 1 off while charging"); }
static void c_pull2(void) { w.head = true; run(60); w.open2 = true; run(2); CHECK(!ON && !w.armed && power_why() == CH_WHY_SENSOR, "sensor 2 off while charging: armed %d, reason %d", w.armed, power_why()); }
static void c_off1(void) { w.head = true; run(8); w.off1 = true; w.watt = .5; double t = w.us; while (ON && w.us - t < 3600e6) run(1); run(2); CHECK(!ON && w.cell < 34.5, "sensor hangs in the air: %.1f C, reason %d", w.cell, power_why()); }
static void c_dirty(void) { w.rbad = 20; w.head = true; run(12); CHECK(!ON && power_why() == CH_WHY_CONTACT, "20 ohm contact: reason %d", power_why()); }
static void c_loose(void) { for (int i = 0; i < 50; i++) { w.head = true; run(.3 + i * .05); w.head = false; run(.2); } w.head = true; run(12); CHECK(ON, "after a shaky start, reason %d", power_why()); }
static struct { const char *n; void (*f)(void); } L[] = {{"head on: charging begins", c_start}, {"a full charge, then stop", c_full}, {"head on at any moment of its contact check", c_phase}, {"three hours without a break, slow contact check", c_hours}, {"never on a wrist", c_worn}, {"cell gets warm", c_hot}, {"3 degrees", c_cold}, {"hardware trip: stored until the owner says so", c_trip}, {"restart with a stored fault", c_restart}, {"sensor 1 missing", c_open1}, {"sensor 2 missing", c_open2}, {"sensor 1 pulled off", c_pull}, {"sensor 2 pulled off", c_pull2}, {"sensor 1 hangs in the air", c_off1}, {"dirty contacts", c_dirty}, {"head wobbles 50 times", c_loose}};
int main(int n, char **v) {
    int bad = 0; for (size_t i = 0; i < sizeof L / sizeof *L; i++) { title = L[i].n; if (n > 1 && !strstr(title, v[1])) continue; fflush(stdout); pid_t p = fork(); if (!p) { boot(); L[i].f(); printf("ok    %s\n", title); exit(0); } int st; waitpid(p, &st, 0); bad += st != 0; }
    puts(bad ? "wired charging: FAILED" : "wired charging: pass"); return bad;
}
