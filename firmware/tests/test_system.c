/* Band and pack together: the band's real light thread, power.c and talking code, the pack's real main program, and between them made-up
 * coils (link_table.h), a charger chip, two cells and an arm. Faults are made on purpose. SIMULATED: it proves what the programs do in
 * this world. It proves nothing about real heat, real coils or a real TP4054.
 * Every case runs for 3 fits of the band x 2 voltages of the pack's cell. Use: t_system [name] shows every run of one case. */
#include "../core/loorp_talk.h"
#include "link_table.h"
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <setjmp.h>
#include <ucontext.h>
#include <unistd.h>
enum { P_chg_ctl = 4 }; /* order as in host_sys/sys.h */
enum { IN = 1, LOW, HIGH };
/* ---- the two programs ---- */
typedef struct { const char *file; void *lib; ucontext_t ctx; jmp_buf at; bool begun; char *stack; bool runs; } prog_t;
static prog_t band = {.file = "./sys_band.so"}, pack = {.file = "./sys_pack.so"};
static ucontext_t world_ctx; static jmp_buf world_at; /* the first entry by ucontext, then by the much faster _setjmp */
static void enter(prog_t *p) { if (!_setjmp(world_at)) { if (p->begun) _longjmp(p->at, 1); p->begun = true; setcontext(&p->ctx); } }
static void leave(prog_t *p) { if (!_setjmp(p->at)) _longjmp(world_at, 1); }
static double (*pack_duty)(void); static int (*pack_step)(void), (*band_why)(void); static void (*band_run)(float, bool); static float *band_offset; static void (*band_keep)(void), (*band_checked)(void); int world_kept;
/* ---- the world ---- */
static long now; static int fit; static double vb = 3.8; static float calib; static bool calibrated;
static bool there, button, band_hang, pack_hang; static double noise_ma = 1.5;
static double cell_c, bead_c, skin_c, cell_v = 3.8, taper = 1, pack_c = 28; /* degrees, V */
static enum { NTC_OK, NTC_OPEN, NTC_SHORT, NTC_FLUTTER } ntc; static enum { SKIN_OK, SKIN_OPEN, SKIN_SHORT } skin;
static enum { CHIP_OK, CHIP_IGNORES, CHIP_R4_OPEN, CHIP_R3_OPEN } chip; static enum { LINK_OK, LINK_LOOSE, LINK_FLICKER, LINK_LONG_WORDS } line;
static int ctl = IN; static float vr, ma, load; static long kicked;
/* ---- what happened ---- */
static double coil_s, mAh, fast_s, after_mAh, after_coil, after_fast; static long event = -1, last_on, run_from = -1, longest, off_after = -1, on_after = -1; static int band_starts, pack_starts; static float vmax;
static void mark(void) { event = now; after_mAh = after_coil = after_fast = 0; off_after = on_after = -1; }
static double rnd(void) { return rand() / (double)RAND_MAX * 2 - 1; }
static float pick(const float *T, float d, float l) { int di = 0, li = 0; while (di < 5 && d > T_DUTY[di + 1]) di++; while (li < 2 && l > T_LOAD[li + 1]) li++; float fd = (d - T_DUTY[di]) / (T_DUTY[di + 1] - T_DUTY[di]), fl = (l - T_LOAD[li]) / (T_LOAD[li + 1] - T_LOAD[li]), fv = ((float)vb - 3.4f) / .8f, r = 0; if (fd < 0) fd = 0; for (int v = 0; v < 2; v++) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) r += (v ? fv : 1 - fv) * (a ? fd : 1 - fd) * (b ? fl : 1 - fl) * T[((fit * 2 + v) * 7 + di + a) * 4 + li + b]; return r; }
static float bare(float d) { int i = 0; while (i < 5 && d > T_DUTY[i + 1]) i++; float f = (d - T_DUTY[i]) / (T_DUTY[i + 1] - T_DUTY[i]), g = ((float)vb - 3.4f) / .8f; if (f < 0) f = 0; return (1 - g) * ((1 - f) * T_EMPTY[i] + f * T_EMPTY[i + 1]) + g * ((1 - f) * T_EMPTY[7 + i] + f * T_EMPTY[8 + i]); }
/* current the charger chip lets through, A */
static float charger(void) {
    if (vr < 4 || !there) return 0;
    int c = band.runs ? ctl : IN; float i = c == LOW ? .051f : c == IN ? .0213f : 0;
    if (chip == CHIP_IGNORES && c == HIGH) i = .0213f;
    if (chip == CHIP_R4_OPEN) i = .0213f;
    if (chip == CHIP_R3_OPEN) i = c == LOW ? .0303f : 0;
    if (cell_v < 2.9) i *= .1f; /* trickle, data sheet */
    if (i > .051 * taper) i = (float)(.051 * taper);
    if (line == LINK_FLICKER) i = now / 40 % 2 ? i : 0; /* loose contact in step with the dips */
    if (line == LINK_LONG_WORDS) i = now / 40 % 24 < 14 && now / 40 % 2 ? 0 : .0213f; /* seven dips: not a word */
    return i;
}
static void physics(void) {
    float d = pack.runs ? (float)pack_duty() : 0; int s = pack.runs ? pack_step() : 5;
    if (line == LINK_LOOSE && now % 400 == 0) { static bool gap; gap = rand() % 3 == 0; load = gap ? -1 : 0; }
    bool coupled = there && !(line == LINK_LOOSE && load < 0); float i = charger();
    if (d > 0 && s < 5) { ma = T_SWEEP[(5 + (there ? 1 + fit : 0)) * 5 + s] * (float)(vb / 3.8); vr *= .99f; i = 0; } /* search pulses */
    else if (d > 0 && coupled) { float vt = pick(T_VRECT, d, i); vr += (vt > vr ? .2f : .07f) * (vt - vr); ma += .4f * (pick(T_IPACK, d, i) - ma); if (vr < 4) i = 0; }
    else { vr *= .97f; ma += .4f * ((d > 0 ? bare(d) : 0) - ma); i = 0; }
    bool on = d > 0 && s == 5; if (vr > vmax) vmax = vr;
    if (on) { coil_s += .001; after_coil += .001; if (event >= 0 && on_after < 0 && off_after >= 0) on_after = now - event; if (run_from < 0) run_from = now; if (now - run_from > longest) longest = now - run_from; last_on = now; }
    else { run_from = -1; if (event >= 0 && off_after < 0) off_after = now - event; }
    mAh += i / 3600; after_mAh += i / 3600; /* A for 1 ms */ if (i > .035) fast_s += .001, after_fast += .001;
}
/* ---- answers for the band ---- */
void world_pin(int pin, int mode) { if (pin == P_chg_ctl) ctl = mode; }
int world_busy(void) { return charger() > .002f; }
double world_volts(int ain) {
    switch (ain) {
    case 1: return skin == SKIN_OPEN ? 3.3 : skin == SKIN_SHORT ? 0 : (480 - (skin_c - 25) * 2.1) / 1000;
    case 5: return cell_v / 2;
    case 6: return vr * 100 / 430;
    case 7: return ctl == IN ? charger() / .0213 : ctl == HIGH ? 3.3 : 0;
    case 8: { if (ntc == NTC_OPEN || (ntc == NTC_FLUTTER && rand() % 3 == 0)) return 1; if (ntc == NTC_SHORT) return 0; double r = exp(3950 * (1 / (bead_c + 273.15) - 1 / 298.15)); return r / (1 + r); }
    default: return .3; }
}
uint32_t world_ms(void) { return (uint32_t)now; }
void world_say(const char *w, int v) { (void)w; (void)v; }
void world_wait(void) { leave(&band); }
/* ---- answers for the pack ---- */
void world_ms_over(void) { leave(&pack); }
void world_kick(void) { kicked = now; }
bool world_button(void) { return button; }
double world_pack_volts(int ch) { double n = noise_ma * rnd(); switch (ch) { case 0: return fmax(0, ma + n) * .0005; case 1: return vb / 2; case 2: return 0; case 16: return 1.43 - (pack_c - 25) * .0043; case 17: return 1.23; } return 0; }
/* ---- starts and ends ---- */
static void band_entry(void) { band_run(calib, calibrated); }
static void stop(prog_t *p) { if (p->lib) dlclose(p->lib); p->lib = 0; p->runs = false; }
static void start(prog_t *p) { stop(p); p->lib = dlopen(p->file, RTLD_NOW | RTLD_LOCAL); if (!p->lib) { puts(dlerror()); exit(2); } if (!p->stack) p->stack = malloc(1 << 18); getcontext(&p->ctx); p->ctx.uc_stack.ss_sp = p->stack; p->ctx.uc_stack.ss_size = 1 << 18; p->ctx.uc_link = &world_ctx;
    if (p == &band) { *(void **)&band_run = dlsym(p->lib, "band_run"); *(void **)&band_why = dlsym(p->lib, "band_why"); band_offset = dlsym(p->lib, "band_offset"); *(void **)&band_keep = dlsym(p->lib, "band_keep"); *(void **)&band_checked = dlsym(p->lib, "band_checked"); makecontext(&p->ctx, band_entry, 0); ctl = IN; band_starts++; }
    else { *(void **)&pack_duty = dlsym(p->lib, "pack_duty"); *(void **)&pack_step = dlsym(p->lib, "pack_step"); makecontext(&p->ctx, (void (*)(void))dlsym(p->lib, "pack_run"), 0); kicked = now; pack_starts++; }
    p->begun = false; p->runs = true; }
static void run(double seconds) { for (long end = now + (long)(seconds * 1000); now < end;) { now++; bead_c = ntc == NTC_OK && bead_c < -900 ? cell_c : bead_c; physics();
        if (pack.runs && !pack_hang) enter(&pack);
        if (pack.runs && now - kicked > 2000) { pack_hang = false; start(&pack); } /* its watchdog */
        if (band.runs && !band_hang && now % 40 == 0) enter(&band);
        if (band.runs && !band_hang && band.begun && now % 10000 == 0) band_keep(); } }
static void cell_to(double c, double seconds) { double from = cell_c, b = bead_c - cell_c; for (int k = 1; k <= (int)seconds; k++) { cell_c = from + (c - from) * k / seconds; bead_c = cell_c + b; run(1); } }
/* 33 degrees everywhere, calibrated, the band laid on after 5 s */
static void begin(double celsius) { cell_c = bead_c = skin_c = celsius; calib = 0; calibrated = true; start(&pack); start(&band); run(5); there = true; }
static void press(void) { button = true; run(.2); button = false; }
/* ---- cases. Each returns what must hold ---- */
static char why_[300]; static int bad_;
#define MUST(c, ...) do { if (!(c) && !bad_) { bad_ = 1; snprintf(why_, sizeof why_, __VA_ARGS__); } } while (0)
static int W(void) { return band.runs ? band_why() : -1; }
static void c_normal(void) { begin(30); run(1800); MUST(mAh > 18, "only %.1f mAh in 30 min", mAh); MUST(W() == 0, "refused, why %d", W()); cell_v = 4.15; for (int k = 0; k < 60; k++) taper *= .94, run(10); MUST(after_coil >= 0 && now - last_on > 60000, "does not end when full"); }
static void c_band_dies(void) { begin(30); run(300); band_hang = true; mark(); run(3600); MUST(off_after < 3500, "coil went on for %.1f s", off_after / 1e3); MUST(after_coil < 40, "coil on for %.0f s in the hour after", after_coil); }
static void c_band_dies_high(void) { begin(30); run(300); while (ctl != HIGH) run(.04); band_hang = true; mark(); run(3600); MUST(off_after < 3500 && after_coil < 40, "first off %.1f s, on for %.0f s", off_after / 1e3, after_coil); }
static void c_band_reset(void) { begin(30); run(300); band_hang = true; mark(); run(4); band_hang = false; start(&band); run(596); MUST(after_mAh > 5, "did not go on charging: %.1f mAh in 10 min", after_mAh); }
static void c_brownout(void) { begin(30); run(300); mark(); stop(&band); cell_v = 2.0; run(.5); cell_v = 3.6; start(&band); run(600); MUST(after_mAh > 5, "did not go on charging: %.1f mAh", after_mAh); }
static void c_brownouts(void) { begin(30); run(60); mark(); for (int k = 0; k < 240; k++) { stop(&band); run(.3); start(&band); run(4.7); } MUST(now - last_on > 600000 || after_mAh > 5, "neither charges nor gives up: %.1f mAh, coil on for %.0f s", after_mAh, after_coil); }
static void c_brownouts_hot(void) { begin(30); run(60); cell_c = bead_c = 46; mark(); for (int k = 0; k < 240; k++) { stop(&band); run(.3); start(&band); run(4.7); } MUST(after_mAh < .3 && after_coil < 60, "%.2f mAh, coil on for %.0f s", after_mAh, after_coil); }
static void c_band_silent_restarts(void) { begin(30); run(60); mark(); for (int k = 0; k < 400; k++) { band_hang = true; run(4); band_hang = false; start(&band); run(5); } MUST(after_coil < 300, "coil on for %.0f s", after_coil); }
static void c_pack_reset(void) { begin(30); run(300); mark(); stop(&pack); run(.3); start(&pack); run(600); double quiet = after_coil; MUST(quiet < 20, "coil on for %.0f s without asking", quiet); press(); mark(); run(600); MUST(after_mAh > 5, "button does not start it: %.1f mAh", after_mAh); }
static void c_pack_hangs(void) { begin(30); run(300); while (pack_duty() < .1) run(.001); pack_hang = true; mark(); run(600); MUST(pack_starts == 2, "no watchdog"); MUST(off_after < 2100, "coil on for %.1f s", off_after / 1e3); MUST(after_coil < 25, "coil on for %.0f s", after_coil); }
static void c_loose(void) { begin(30); run(300); line = LINK_LOOSE; run(900); MUST(vmax < 8.6, "%.1f V", vmax); line = LINK_OK; there = false; run(60); there = true; mark(); run(600); MUST(after_mAh > 5, "no recovery: %.1f mAh", after_mAh); }
static void c_flicker(void) { begin(30); run(300); line = LINK_FLICKER; mark(); run(3600); MUST(after_coil < 60, "coil on for %.0f s", after_coil); }
static void c_long(void) { begin(30); run(300); line = LINK_LONG_WORDS; mark(); run(3600); MUST(after_coil < 130 && now - last_on > 3000000, "coil on for %.0f s, last %.0f s ago", after_coil, (now - last_on) / 1e3); } /* some of it sounds like words. After 6 broken talks the pack gives up */
static void c_never_talks(void) { band.runs = false; cell_c = bead_c = skin_c = 30; start(&pack); run(5); there = true; mark(); run(2 * 3600); MUST(after_coil < 620, "coil on for %.0f s in 2 h", after_coil); MUST(after_mAh < 3.8, "%.1f mAh", after_mAh); }
static void c_empty(void) { cell_c = bead_c = skin_c = 25; calibrated = true; start(&pack); run(5); cell_v = 2.7; there = true; mark(); while (after_mAh < .1 && now < 700000) run(1); MUST(after_mAh >= .1, "only %.2f mAh", after_mAh); cell_v = 3.4; start(&band); mark(); run(600); MUST(after_mAh > 5, "empty band not charged: %.1f mAh", after_mAh); }
static void c_empty_no_ntc(void) { ntc = NTC_OPEN; c_never_talks(); cell_v = 3.4; start(&band); press(); mark(); run(3600); MUST(after_mAh < .2, "%.2f mAh without a thermistor", after_mAh); MUST(W() == WHY_NO_THERMISTOR, "why %d", W()); }
static void stops(int why, double sec, double mah) { MUST(W() == why, "why %d, not %d", W(), why); MUST(off_after >= 0 && off_after < sec * 1000, "coil off only after %.1f s", off_after / 1e3); MUST(after_mAh < mah, "%.2f mAh after it", after_mAh); MUST(after_coil < 120, "coil on for %.0f s in the hour after", after_coil); }
static void c_hot(void) { begin(33); run(300); cell_to(42.0, 120); mark(); cell_to(46, 40); run(1800); stops(WHY_CELL_HOT, 12, .25); MUST(after_fast < .5, "fast for %.1f s", after_fast); }
static void c_hot_cools(void) { begin(33); run(300); cell_to(46, 150); run(600); MUST(W() == WHY_CELL_HOT, "why %d", W()); cell_to(30, 300); mark(); run(2400); MUST(after_mAh > 10, "does not charge again after cooling: %.1f mAh in 40 min", after_mAh); MUST(W() == 0, "why %d", W()); }
static void c_hot_stays(void) { begin(33); run(300); cell_to(46, 150); mark(); run(2 * 3600); MUST(after_mAh < .3 && after_coil < 120, "%.2f mAh, coil on for %.0f s in 2 h", after_mAh, after_coil); }
static void c_skin(void) { begin(33); run(300); for (int k = 0; k < 90; k++) { skin_c += .1; cell_c += .07; bead_c = cell_c; run(1); if (skin_c > 41.2 && event < 0) mark(); } run(1800); stops(WHY_SKIN_HOT, 25, .25); }
static void c_cold(void) { begin(12); run(120); cell_to(5.0, 100); mark(); cell_to(2, 40); run(1800); stops(WHY_CELL_COLD, 15, .25); }
static void c_placed_hot(void) { begin(45); mark(); run(1800); MUST(after_mAh < .1 && W() == WHY_CELL_HOT, "%.2f mAh, why %d", after_mAh, W()); }
static void c_placed_cold(void) { begin(1); mark(); run(1800); MUST(after_mAh < .1 && W() == WHY_CELL_COLD, "%.2f mAh, why %d", after_mAh, W()); }
static void c_open(void) { begin(30); run(300); ntc = NTC_OPEN; mark(); run(3600); stops(WHY_NO_THERMISTOR, 6, .25); }
static void c_short(void) { begin(30); run(300); ntc = NTC_SHORT; mark(); run(3600); stops(WHY_NO_THERMISTOR, 6, .25); }
static void c_flutter(void) { begin(30); run(300); ntc = NTC_FLUTTER; mark(); run(1800); MUST(after_mAh < 1.5, "%.2f mAh", after_mAh); }
static void c_none(void) { ntc = NTC_OPEN; begin(30); calibrated = false; mark(); run(3600); MUST(after_mAh < .15 && W() == WHY_NO_THERMISTOR, "%.2f mAh, why %d", after_mAh, W()); }
static void c_jump(void) { begin(33); run(300); mark(); for (int k = 0; k < 60; k++) { bead_c += (28 - bead_c) * .1; run(1); } run(3000); stops(WHY_CELL_JUMP, 20, .3); } /* falls off into cooler air, 10 s to follow it */
static void c_jump_kept(void) { c_jump(); stop(&band); run(1); start(&band); there = false; run(200); there = true; mark(); run(600); MUST(after_mAh < .2 && W() == WHY_CELL_JUMP, "forgotten after a restart: %.2f mAh, why %d", after_mAh, W()); band_checked(); MUST(W() == 0, "still says why %d", W()); there = false; run(30); there = true; press(); /* it was told to stop, so it would only look again after 20 minutes */ mark(); run(600); MUST(after_mAh > 5 && W() == 0, "not allowed again after the check: %.2f mAh, why %d", after_mAh, W()); }
static void c_apart(void) { cell_c = skin_c = 33; bead_c = 20; calibrated = true; start(&pack); start(&band); run(5); there = true; mark(); run(1800); MUST(after_mAh < .2 && W() == WHY_APART, "%.2f mAh, why %d", after_mAh, W()); }
static void c_skin_open(void) { begin(33); run(300); skin = SKIN_OPEN; mark(); run(300); MUST(after_mAh > 2, "the thermistor alone is enough: %.1f mAh, why %d", after_mAh, W()); mark(); cell_to(46, 150); mark(); run(1800); MUST(W() == WHY_CELL_HOT && after_mAh < .25, "why %d, %.2f mAh", W(), after_mAh); }
static void c_ignores(void) { chip = CHIP_IGNORES; begin(33); mark(); run(2 * 3600); MUST(W() == WHY_CHIP, "why %d", W()); MUST(after_coil < 700 && after_mAh < 4.2, "coil on for %.0f s, %.1f mAh in 2 h", after_coil, after_mAh); }
static void c_ignores_later(void) { begin(33); run(300); chip = CHIP_IGNORES; cell_to(42.0, 120); mark(); cell_to(46, 40); run(2 * 3600); MUST(after_coil < 60 && after_mAh < .5, "coil on for %.0f s, %.2f mAh after it", after_coil, after_mAh); }
static void c_r4(void) { chip = CHIP_R4_OPEN; begin(33); mark(); run(2 * 3600); MUST(after_coil < 700 && after_mAh < 4.2, "coil on for %.0f s, %.1f mAh in 2 h", after_coil, after_mAh); }
static void c_r3(void) { chip = CHIP_R3_OPEN; begin(33); mark(); run(2 * 3600); MUST(after_coil < 700 && after_mAh < 4.2, "coil on for %.0f s, %.1f mAh in 2 h", after_coil, after_mAh); }
static void c_off_on(void) { begin(30); run(300); there = false; mark(); run(3.6); MUST(off_after < 3500, "coil on without the band for %.1f s", off_after / 1e3); run(20); there = true; mark(); run(600); MUST(after_mAh > 5, "%.1f mAh after putting it back", after_mAh); }
static void c_blocked_again(void) { begin(30); run(60); band_hang = true; run(120); MUST(now - last_on > 30000, "still trying"); band_hang = false; start(&band); mark(); run(60); MUST(after_coil < 5, "starts by itself"); there = false; run(30); there = true; mark(); run(600); MUST(after_mAh > 5, "%.1f mAh after taking it off for 30 s", after_mAh); }
static void c_pack_hot(void) { begin(30); run(300); pack_c = 55; mark(); run(1800); MUST(off_after < 2000 && after_coil < 5, "coil off after %.1f s, on for %.0f s", off_after / 1e3, after_coil); }
/* what this design cannot find: the bead hangs in air as warm as the cell was, and only the cell gets hot */
static void c_gap(void) { begin(33); run(300); mark(); for (int k = 0; k < 130; k++) { cell_c += .1; run(1); } run(1800); MUST(after_mAh < .5, "cell at %.0f C, thermistor says %.0f C: %.1f mAh went into it", cell_c, bead_c, after_mAh); }
static const struct { const char *n, *in; void (*f)(void); bool gap; } L[] = {
    {"normal charge", "30 C, then cell fills up", c_normal}, {"band taken off and put back", "off for 24 s", c_off_on},
    {"band hangs, current on", "program stops in mid-charge for 1 h", c_band_dies}, {"band hangs, current off", "same, in a dip", c_band_dies_high},
    {"band resets once", "hang, watchdog after 4 s", c_band_reset}, {"band brownout", "0.5 s without supply", c_brownout}, {"band brownouts", "every 5 s for 20 min", c_brownouts}, {"band brownouts, cell hot", "every 5 s for 20 min, 46 C", c_brownouts_hot}, {"band hangs again and again", "4 s silent, 5 s alive, 1 h", c_band_silent_restarts},
    {"blocked, then taken off", "2 min silent, restart, 30 s off", c_blocked_again}, {"pack brownout", "0.3 s without supply", c_pack_reset}, {"pack hangs, coil on", "program stops with the coil running", c_pack_hangs}, {"pack too hot", "board at 55 C", c_pack_hot},
    {"loose contact", "coil link drops at random, 15 min", c_loose}, {"malformed: endless dips", "1 h", c_flicker}, {"malformed: 7 dips", "1 h", c_long},
    {"band never talks", "2 h", c_never_talks}, {"empty band", "cell 2.7 V, starts after 0.1 mAh", c_empty}, {"empty band, no thermistor", "button pressed after the revival", c_empty_no_ntc},
    {"cell gets hot", "33 to 46 C", c_hot}, {"hot, then cools", "46 C for 10 min, then 30 C", c_hot_cools}, {"hot for 2 hours", "46 C", c_hot_stays}, {"skin side gets hot", "33 to 42 C", c_skin}, {"cell gets cold", "12 to 2 C", c_cold}, {"laid on hot", "45 C", c_placed_hot}, {"laid on cold", "1 C", c_placed_cold},
    {"thermistor open", "in mid-charge", c_open}, {"thermistor shorted", "in mid-charge", c_short}, {"thermistor flickers", "every third reading open", c_flutter}, {"no thermistor fitted", "1 h", c_none}, {"thermistor falls off", "into air 5 C cooler", c_jump}, {"falls off, restart, then checked", "restart, 3 min off, calibrated by hand", c_jump_kept}, {"thermistor reads 13 C low", "from the start", c_apart}, {"skin sensor open", "then cell to 46 C", c_skin_open},
    {"charger ignores the stop level", "from the start, 2 h", c_ignores}, {"charger stops obeying", "after 5 min, then 46 C", c_ignores_later}, {"R4 open", "2 h", c_r4}, {"R3 open", "2 h", c_r3},
    {"thermistor off, air as warm", "only the cell goes to 46 C", c_gap, true},
};
typedef struct { double first, coil, mah, longest; int why, bad; char msg[300]; } res_t;
int main(int n, char **a) {
    uint16_t *f = mmap((void *)0x1FFFF000, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0); if (f == MAP_FAILED) { puts("system: cannot map the factory values here, skipped"); return 0; }
    f[0x7B8 / 2] = (uint16_t)((1.43 - 5 * .0043) / 3.3 * 4095); f[0x7BA / 2] = (uint16_t)(1.23 / 3.3 * 4095);
    res_t *R = mmap(0, 6 * sizeof *R, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0); int bad = 0, runs = 0, gaps = 0;
    printf("worst of 6 runs each; from the moment of the fault: coil first off, coil on in total, charge into the cell\n");
    for (unsigned i = 0; i < sizeof L / sizeof *L; i++) { if (n > 1 && !strstr(L[i].n, a[1])) continue; memset(R, 0, 6 * sizeof *R); fflush(stdout);
        for (int c = 0; c < 6; c++) { if (!fork()) { fit = c / 2; vb = c % 2 ? 4.1 : 3.5; srand((unsigned)c + 1); L[i].f(); R[c] = (res_t){off_after / 1e3, after_coil, after_mAh, longest / 1e3, W(), bad_, {0}}; memcpy(R[c].msg, why_, sizeof why_); _exit(0); } }
        int crash = 0; for (int c = 0; c < 6; c++) { int st; wait(&st); crash += st != 0; }
        double fo = 0, co = 0, mh = 0, ml = 1e9; int fails = 0; for (int c = 0; c < 6; c++) { runs++; fo = fmax(fo, R[c].first); co = fmax(co, R[c].coil); mh = fmax(mh, R[c].mah); ml = fmin(ml, R[c].mah); fails += R[c].bad; if (n > 1) printf("   fit %d, pack %.1f V: off %.1f s, coil %.0f s, %.2f mAh, longest %.0f s, why %d %s\n", c / 2, c % 2 ? 4.1 : 3.5, R[c].first, R[c].coil, R[c].mah, R[c].longest, R[c].why, R[c].msg); }
        if (crash) printf("CRASH in %d runs: ", crash), fails += crash;
        gaps += L[i].gap && fails; if (!L[i].gap) bad += fails; printf("%-5s %-33s %-39s off %5.1f s  coil %5.0f s  %5.2f to %5.2f mAh  why %d\n", fails ? L[i].gap ? "GAP" : "FAIL" : "ok", L[i].n, L[i].in, fo, co, ml, mh, R[0].why); for (int c = 0; c < 6; c++) if (R[c].bad) { printf("      fit %d, pack %.1f V: %s\n", c / 2, c % 2 ? 4.1 : 3.5, R[c].msg); } }
    if (gaps) printf("GAP = a known fault that this design does not find. Needs other hardware, see docs/v0.2/CHARGING_SAFETY.md\n");
    printf(bad ? "band and pack together: %d of %d runs FAILED\n" : "band and pack together: pass (%d failed, %d runs)\n", bad, runs); return bad != 0;
}
