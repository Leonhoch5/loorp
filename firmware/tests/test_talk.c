/* band and pack together on the simulated coils */
#include "../core/loorp_talk.h"
#include "link_table.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static float pick(const float *T, int geo, float vb, float d, float l) {
    int di = 0, li = 0; while (di < 5 && d > T_DUTY[di + 1]) di++; while (li < 2 && l > T_LOAD[li + 1]) li++;
    float fd = (d - T_DUTY[di]) / (T_DUTY[di + 1] - T_DUTY[di]), fl = (l - T_LOAD[li]) / (T_LOAD[li + 1] - T_LOAD[li]), fv = (vb - 3.4f) / .8f; if (fd < 0) fd = 0;
    float r = 0; for (int v = 0; v < 2; v++) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++)
        r += (v ? fv : 1 - fv) * (a ? fd : 1 - fd) * (b ? fl : 1 - fl) * T[((geo * 2 + v) * 7 + di + a) * 4 + li + b];
    return r;
}
static float empty(float vb, float d) { int i = 0; while (i < 5 && d > T_DUTY[i + 1]) i++; float f = (d - T_DUTY[i]) / (T_DUTY[i + 1] - T_DUTY[i]), g = (vb - 3.4f) / .8f; if (f < 0) f = 0;
    return (1 - g) * ((1 - f) * T_EMPTY[i] + f * T_EMPTY[i + 1]) + g * ((1 - f) * T_EMPTY[7 + i] + f * T_EMPTY[8 + i]); }
static int bad; static void ok(int c, const char *w, int g, float v) { if (!c) { bad++; printf("FAILED %s (fit %d, cell %.1f)\n", w, g, v); } }
int main(void) {
    for (int g = 0; g < 3; g++) for (float vb = 3.45f; vb < 4.2f; vb += .24f) for (int nz = 0; nz < 2; nz++) {
        talk_pack_t p; talk_band_t b = {0}; talk_pack_init(&p); srand(g * 7 + nz);
        float vr = 0, ma = 0, cell = vb * 1000; int cur = CUR_SLOW; long ms = 0; int first = -1; double heat = 0, vs = 0; int n = 0; bool full = false; float lim_now = 1; int left_at = 0; int again = 0; float vmax = 0; int stop_ms = -1, gone_ms = -1; int16_t temp = 3300; int hotphase = 0; double slow = 0; int sn = 0;
        for (; ms < 400000; ms += 5) {
            bool there = ms > 3300 && ms < 300000; if (ms == 120000) temp = 3700; if (ms == 160000) temp = 3400; /* warmed up by 4 to 5 degrees: slow */ hotphase = ms > 125000 && ms < 160000; if (ms > 200000 && lim_now < .005f) full = true;
            float duty = p.duty / 1000.f, lim[3] = {.051f, .021f, 0}; if (ms > 200000) { float tap = .051f * expf(-(ms - 200000) / 25000.f); for (int i = 0; i < 2; i++) if (lim[i] > tap) lim[i] = tap; } /* the cell itself takes less and less */
            if (duty > 0 && there) { float l = vr > 4 ? lim[cur] : 0; float vt = pick(T_VRECT, g, vb, duty, l); vr += (vt > vr ? .7f : .3f) * (vt - vr); ma += .93f * (pick(T_IPACK, g, vb, duty, l) - ma); }
            else { vr *= .85f; float t = duty > 0 ? empty(vb, duty) : 0; ma += .93f * (t - ma); }
            if (p.state == PK_PING) { ma = T_SWEEP[((nz + (int)(vb * 10) % 2) * 5 + (there ? 1 + g : 0)) * 5 + (p.step < 5 ? p.step : 4)] * vb / 3.8f; if (there) vr *= .9f; }
            float mn = ma + (nz ? 2.5f * (rand() / (float)RAND_MAX - .5f) * 2 : 0);
            if (ms % 40 == 0) { lim_now = lim[0]; talk_in_t in = {(uint16_t)(vr * 1000), ms > 190000 ? 4150 : 3800, (uint16_t)(cur == CUR_SLOW ? lim[1] / .021f * 1000 : 200), full && vr > 4, temp, true, (int16_t)(ms < 60000 ? 3400 : ms < 120000 ? 3400 + (ms - 60000) / 100 : ms < 160000 ? 4000 : ms < 220000 ? 4000 - (ms - 160000) / 100 : 3400) /* 1 degree in 10 s: faster no cell can go */}; cur = talk_band_tick(&b, &in); }
            talk_pack_tick(&p, mn, (uint16_t)cell, false);
            if (p.state == PK_RUN && first < 0) first = (int)ms; if (vr > vmax) vmax = vr;
            if (ms > 40000 && ms < 119000 && p.state == PK_RUN && cur == CUR_FAST) { vs += vr; heat += (vr - 3.8) * 51; n++; }
            if (hotphase && cur != CUR_NONE) { slow += lim[cur]; sn++; }
            if (ms > 200000 && stop_ms < 0 && p.state == PK_FULL) stop_ms = (int)(lim[0] * 1e4f); if (ms > 130000 && ms < 300000 && p.state != PK_RUN && p.state != PK_FULL) again++;
            if (ms > 300000 && gone_ms < 0 && p.duty == 0) gone_ms = (int)ms - 300000; (void)left_at;
        }
        float mean = n ? (float)(vs / n) : 0;
        if (nz) printf("fit %d cell %.2f V: charging after %.1f s, %.2f V at the charger, highest %.2f V, stops at %.1f mA\n", g, vb, (first - 3300) / 1000., mean, vmax, stop_ms / 10.);
        ok(first > 0 && first < 8000, "found the band", g, vb); ok(n > 9000, "keeps charging", g, vb); ok(mean > 4.6f && mean < 5.4f, "holds the voltage", g, vb); ok(vmax < 8.4f, "never above the clamp", g, vb); ok(stop_ms > 90 && stop_ms < 150, "stops when full", g, vb); ok(!again, "never loses the band", g, vb); ok(sn && slow / sn < .0215, "slows down when warm", g, vb);
    }
    /* things that are not a band, laid on after 10 s for 50 minutes */
    struct { const char *n; float ma; int sig; } c[] = {{"coin, 40 mA", 40, 4}, {"coin, 90 mA", 90, 4}, {"steel, 300 mA", 300, 4}, {"nothing", -1, 0}};
    for (int k = 0; k < 4; k++) { talk_pack_t p; talk_pack_init(&p); double e = 0, onit = 0; int run = 0;
        for (long ms = 0; ms < 3600000; ms += 5) { bool on = ms > 10000 && ms < 3000000; float d = p.duty / 1000.f, m = 0;
            if (p.state == PK_PING) m = T_SWEEP[(5 + (on ? c[k].sig : 0)) * 5 + (p.step < 5 ? p.step : 4)]; else if (d > 0) m = c[k].ma < 0 || !on ? empty(3.8f, d) : c[k].ma * d / .3f;
            talk_pack_tick(&p, m, 3800, false); e += m * 5; if (on && p.state != PK_PING) onit += m * 5 * 3.8 / 1000; run |= p.state == PK_RUN; }
        printf("%-14s never charged: %s, energy into it %.0f J, mean over the hour %.2f mA from the cell\n", c[k].n, run ? "NO" : "yes", onit / 1000, e / 3600000);
        ok(!run, c[k].n, 0, 0); ok(onit / 1000 < 150, "too much heat", k, 0); if (k == 3) ok(e / 3600000 < .4, "resting current", 0, 0); }
    { /* a band whose cell is empty: silent for 90 s, then its processor starts and talks */
        talk_pack_t p; talk_pack_init(&p); int woke = 0, st = 0; for (long ms = 0; ms < 200000; ms += 5) { bool on = ms > 5000; int phase = (int)(ms - 95000) % 600; bool dip = ms > 95000 && phase < 160 && (phase / 40) % 2 == 0;
            float m = p.state == PK_PING ? T_SWEEP[(5 + (on ? 2 : 0)) * 5 + (p.step < 5 ? p.step : 4)] : p.duty ? (on ? (ms < 95000 ? 22 : dip ? 20 : 45) : 47) : 0; talk_pack_tick(&p, m, 3800, false); if (p.state == PK_WAKE) st = 1; if (p.state == PK_RUN) woke = 1; }
        printf("empty band: fed quietly %s, then charging %s\n", st ? "yes" : "NO", woke ? "yes" : "NO"); ok(st && woke, "empty band", 0, 0); }
    /* real life: 0 taken off in the middle and put back, 1 the band restarts for 5 s, 2 the pack is switched on with the band on it and the button pressed */
    const char *N[] = {"off and on again", "band restarts", "pack started with band on"};
    for (int k = 0; k < 3; k++) for (int g = 0; g < 3; g++) { talk_pack_t p; talk_band_t b = {0}; talk_pack_init(&p); float vr = 0, ma = 0; int cur = CUR_SLOW, run1 = 0, run2 = 0, idle = 0;
        for (long ms = 0; ms < 150000; ms += 5) { bool there = k == 2 ? ms < 60000 || ms > 90000 : ms > 5000 && !(k == 0 && ms > 60000 && ms < 90000), dead = k == 1 && ms > 60000 && ms < 65000; float d = p.duty / 1000.f, lim[3] = {.051f, .021f, 0};
            if (d > 0 && there) { float l = vr > 4 ? lim[cur] : 0, vt = pick(T_VRECT, g, 3.8f, d, l); vr += (vt > vr ? .7f : .3f) * (vt - vr); ma += .93f * (pick(T_IPACK, g, 3.8f, d, l) - ma); } else { vr *= .85f; ma += .93f * ((d > 0 ? empty(3.8f, d) : 0) - ma); }
            if (p.state == PK_PING) ma = T_SWEEP[(5 + (there ? 1 + g : 0)) * 5 + (p.step < 5 ? p.step : 4)];
            if (dead) { cur = CUR_SLOW; memset(&b, 0, sizeof b); } else if (ms % 40 == 0) { talk_in_t in = {(uint16_t)(vr * 1000), 3800, 1000, false, 3300, true, 3300}; cur = talk_band_tick(&b, &in); }
            talk_pack_tick(&p, ma, 3800, k == 2 && ms == 10000); if (ms > 40000 && ms < 59000) run1 += p.state == PK_RUN; if (ms > 75000 && ms < 89000) idle += p.state == PK_RUN; if (ms > 110000) run2 += p.state == PK_RUN; }
        printf("%-26s fit %d: %s\n", N[k], g, run1 > 3700 && run2 > 7900 && (k == 1 || !idle) ? "charges again" : "NO"); ok(run1 > 3700 && run2 > 7900 && (k == 1 || !idle), N[k], g, 3.8f); }
    /* heat: what the charger is told, minute by minute. skin/cell in degrees, true = calibrated */
    /* the charger obeys: without current the voltage rises */
    struct { const char *n; float skin0, skin1, cell0, cell1; bool tr; int want, why; } h[] = { /* want: 0 fast to the end, 1 slow, 2 stops, and why */
        {"all normal", 33, 35, 33, 36, true, 0, 0}, {"cell too hot", 33, 36, 33, 44, true, 2, WHY_CELL_HOT}, {"skin side too hot", 35, 42, 33, 38, true, 2, WHY_SKIN_HOT}, {"cell frozen", 20, 20, 2, 3, true, 2, WHY_CELL_COLD},
        {"no thermistor, not calibrated", 23, 25, -999, -999, false, 2, WHY_NO_THERMISTOR}, {"9 degrees warmer, not calibrated", 23, 32.5f, 23, 30, false, 2, WHY_RISE}, {"thermistor broken, calibrated", 33, 35, -999, -999, true, 2, WHY_NO_THERMISTOR},
        {"diode reads 10 low, cell hot", 23, 30, 33, 43, false, 2, WHY_CELL_HOT}, {"no thermometer at all", 0, 0, -999, -999, false, 2, WHY_NO_THERMISTOR}, {"cell warm: slowly", 33, 35, 39.5f, 41, true, 1, 0}};
    for (unsigned k = 0; k < sizeof h / sizeof *h; k++) { talk_band_t b = {0}; int fast = 0, slow = 0, stop = 0;
        for (int i = 0; i < 25 * 600; i++) { float f = i / (25 * 600.f); talk_in_t in = {b.cur == CUR_NONE ? 6500 : 5000, 3800, 1000, false, (int16_t)(100 * (h[k].skin0 + f * (h[k].skin1 - h[k].skin0))), h[k].tr, h[k].cell0 < -100 ? TALK_NO_CELL : (int16_t)(100 * (h[k].cell0 + f * (h[k].cell1 - h[k].cell0)))};
            int c = talk_band_tick(&b, &in); if (i > 25 * 60) { fast += c == CUR_FAST; slow += c == CUR_SLOW; } stop |= b.word == SAY_STOP; }
        int got = stop ? 2 : fast ? 0 : 1; printf("%-32s %s, why %d\n", h[k].n, got == 2 ? "stops" : got ? "slow only" : "fast", b.why); ok(got == h[k].want && b.why == h[k].why, h[k].n, 0, 0); }
    { /* too hot, then the voltage drops out for 5 s: still stopped. After 3 minutes without the pack it may try again */
        talk_band_t b = {0}; talk_in_t in = {5000, 3800, 1000, false, 3500, true, 4500}; int c = 0, early = 0, late = 0;
        for (int i = 0; i < 25 * 30; i++) talk_band_tick(&b, &in);
        in.cell_c100 = 3500; in.rect_mv = 0; for (int i = 0; i < 25 * 5; i++) talk_band_tick(&b, &in);
        for (int i = 0; i < 25 * 30; i++) { in.rect_mv = b.cur == CUR_NONE ? 6500 : 5000; c = talk_band_tick(&b, &in); early += c == CUR_FAST; }
        in.rect_mv = 0; for (int i = 0; i < 25 * 180; i++) talk_band_tick(&b, &in);
        for (int i = 0; i < 25 * 30; i++) { in.rect_mv = b.cur == CUR_NONE ? 6500 : 5000; c = talk_band_tick(&b, &in); late += c == CUR_FAST; }
        printf("heat is not forgotten in a dropout: fast for %d ticks after 5 s, %d after 3 min\n", early, late); ok(!early && late > 100, "heat memory", 0, 0); }
    { talk_pack_t p; talk_pack_init(&p); p.state = PK_RUN; p.duty = 300; talk_pack_hot(&p); ok(p.duty == 0 && p.state == PK_FAULT, "pack too hot", 0, 0); }
    printf(bad ? "talk: %d FAILED\n" : "band and pack: pass\n", bad); return bad != 0;
}
