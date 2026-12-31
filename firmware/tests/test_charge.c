/* charge.c against a small model of the band's hardware: latch, heartbeat timer, heat trips with memory, charger, cell, heat. The way from the pins to these decisions: test_wired.c */
#include "charge.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
typedef struct {
    bool head, latched, armed, lastpin, q7short, beadopen, beadoff, ntcopen, wet, dead, stuckpin, worn, confirm, trip, ovp, cellbad, nostart;
    float cell, skin, amb, soc, mv, heat, extra; /* extra: watts from somewhere else */
    float wd; uint32_t edges; float maxcell; float rbad;
} hw_t;
static charge_t c; static charge_in_t in; static charge_out_t o;
static void hw_new(hw_t *h) { memset(h, 0, sizeof *h); h->cell = h->skin = h->amb = 25; h->soc = .3f; h->maxcell = 25; memset(&c, 0, sizeof c); memset(&in, 0, sizeof in); }
static float ocv(float s) { return s < 0 ? 2.4f : 3.45f + .75f * s; }
static void tick(hw_t *h) {
    const float dt = 1.f / CH_HZ;
    float bead = h->beadoff ? h->amb : h->cell;
    bool vp = h->head && !(h->latched && 1) && !h->wet; /* the head cuts the power when the band has stored a fault or the contacts are wet */
    bool pin = h->dead ? h->stuckpin : o.beat;
    if (pin && !h->lastpin) h->edges++, h->wd = 1.4f;
    if (vp) {
        bool hot = h->beadopen || bead > 36.2f || h->skin > 41.7f || h->trip;
        if (hot) h->latched = true;
        if (hot || h->latched || h->wd <= 0) h->armed = false;
        else if (pin && !h->lastpin && h->edges > 1) h->armed = !h->nostart;
    } else h->armed = false;
    if (!h->dead && o.release && !(vp && (h->beadopen || bead > 36.2f || h->skin > 41.7f || h->trip))) h->latched = false;
    h->lastpin = pin; h->wd -= dt;
    bool power = vp && (h->armed || h->q7short); float i = 0, ts = h->cell;
    if (power && !h->ntcopen && ts < 40.8f && ts > .3f && h->soc < 1) i = fminf(.0285f, (4.2f - ocv(h->soc)) / .25f);
    h->soc += h->cellbad ? 0 : i * dt / 3600 / .12f;
    float p = (vp ? .02f : .002f) + i * (4.6f - ocv(h->soc)) + h->extra * vp; h->cell += (p * 45 * .8f + h->amb - h->cell) * dt / 240; h->skin += (p * 45 + h->amb - h->skin) * dt / 200; h->maxcell = fmaxf(h->maxcell, h->cell);
    memset(&in, 0, sizeof in);
    in.vin_mv = h->ovp && h->head ? 6200 : vp ? 4950 - (uint16_t)(i * 1000 * (2.5f + h->rbad)) : h->head ? 220 : 0;
    in.cell_mv = (uint16_t)(1000 * (ocv(h->cellbad ? -1 : h->soc) + i * .25f));
    in.bead_c100 = !vp || h->beadopen ? CH_NONE : (int16_t)(bead * 100); in.ts_mv = power ? (h->ntcopen ? 1500 : (uint16_t)(500 * expf(-.036f * (ts - 25)))) : 2;
    in.cell_c100 = power && !h->ntcopen ? (int16_t)(ts * 100) : CH_NONE; in.skin_c100 = (int16_t)(h->skin * 100);
    in.latched = h->latched; in.busy = i > .006f; in.worn = h->worn; in.confirm = h->confirm; h->confirm = false;
    if (!h->dead) o = charge_tick(&c, &in);
}
static void run(hw_t *h, float s) { for (int n = (int)(s * CH_HZ); n > 0; n--) tick(h); }
static int bad;
#define OK(x, ...) (printf("%s  ", (x) ? "ok  " : (bad++, "FAIL")), printf(__VA_ARGS__), printf("\n"))
int main(void) {
    hw_t h;
    hw_new(&h); run(&h, 5); OK(!h.armed, "no head: off"); h.head = true; run(&h, 1); OK(!h.armed, "1 s after the head: still off"); run(&h, 4); OK(h.armed && c.on, "after 2 s of good readings: on");
    run(&h, 5 * 3600); OK(!h.armed && c.full && h.soc > .95f, "5 h later: full (%.0f %%), off, highest cell temperature %.1f C", 100 * h.soc, h.maxcell); run(&h, 3600); OK(!h.armed, "stays off as long as the head is on"); h.head = false; run(&h, 60); h.soc = .5f; h.head = true; run(&h, 6); OK(h.armed, "taken off and put on: charges again");
    hw_new(&h); h.head = h.worn = true; run(&h, 20); OK(!h.armed && c.why == CH_WHY_WORN, "on a wrist: does not start"); h.worn = false; run(&h, 5); OK(h.armed, "pulse gone: starts"); h.worn = true; run(&h, .1f); run(&h, 2.f); OK(!h.armed, "put on while charging: off");
    hw_new(&h); h.head = true; h.amb = h.cell = h.skin = 3; run(&h, 20); OK(!h.armed && c.why == CH_WHY_CELL_COLD, "3 C: does not start"); h.amb = h.cell = h.skin = 15; run(&h, 5); OK(h.armed, "15 C: starts by itself");
    hw_new(&h); h.head = true; run(&h, 10); h.extra = .6f; float t = 0; while (c.on && t < 3600) run(&h, 1), t++; OK(!h.armed || (run(&h, 2), !h.armed), "warms up from outside: program stops after %.0f s at %.1f C, reason %d", t, h.cell, c.why); OK(c.why == CH_WHY_CELL_HOT || c.why == CH_WHY_SKIN_HOT || c.why == CH_WHY_FAULT, "reason is heat"); float m = h.cell; run(&h, 60); OK(!h.armed, "does not start again while warm (%.1f C)", m);
    hw_new(&h); h.head = true; run(&h, 10); h.trip = true; run(&h, .1f); h.trip = false; OK(!h.armed && h.latched, "hardware trip: off and stored"); run(&h, 600); OK(!h.armed && h.latched && c.locked && c.why == CH_WHY_FAULT, "10 min later: still off, waits for the owner"); h.head = false; run(&h, 60); h.head = true; run(&h, 60); OK(!h.armed, "head off and on: still off"); h.confirm = true; run(&h, 30); OK(h.armed && !h.latched, "confirmed and cool: charges again");
    hw_new(&h); h.head = true; run(&h, 10); h.trip = true; run(&h, .1f); h.confirm = true; run(&h, 30); OK(!h.armed && h.latched, "confirmed while the reason is still there: stays off");
    hw_new(&h); h.head = true; run(&h, 10); h.head = false; run(&h, .4f); h.latched = true; run(&h, 5); OK(!h.latched && !c.locked, "false fault stored while the head was pulled off: released by itself"); h.head = true; run(&h, 5); OK(h.armed, "and charges again");
    hw_new(&h); h.head = h.beadopen = true; run(&h, 20); OK(!h.armed, "bead missing: off, reason %d", c.why); h.confirm = true; run(&h, 20); OK(!h.armed, "bead missing, confirmed: still off");
    hw_new(&h); h.head = h.ntcopen = true; run(&h, 20); OK(!h.armed && !c.on, "second sensor open: off, reason %d", c.why); run(&h, 600); OK(!h.armed, "and stays off");
    hw_new(&h); h.head = true; h.beadoff = true; run(&h, 5); h.extra = .5f; t = 0; while (c.on && t < 3600) run(&h, 1), t++; run(&h, 2); OK(!h.armed && h.cell < 38, "bead hangs in the air while the cell warms: off at %.1f C, reason %d", h.cell, c.why);
    hw_new(&h); h.head = h.q7short = true; run(&h, 20); OK(!c.on && c.why == CH_WHY_SWITCH && c.locked, "Q7 shorted: found before the start, locked");
    hw_new(&h); h.head = true; h.rbad = 20; run(&h, 10); OK(!h.armed && c.why == CH_WHY_CONTACT, "dirty contacts, 20 ohm: stops, reason %d", c.why);
    hw_new(&h); h.head = h.ovp = true; run(&h, 10); OK(!h.armed && c.why == CH_WHY_SOURCE, "6.2 V at the contacts: does not start");
    hw_new(&h); h.head = true; h.nostart = true; run(&h, 10); OK(!c.on && c.why == CH_WHY_NOSTART, "charger does not start: gives up, reason %d", c.why);
    hw_new(&h); h.head = true; run(&h, 10); h.dead = true; h.stuckpin = false; run(&h, 3); OK(!h.armed, "program hangs, pin low: heartbeat ends the charge"); hw_new(&h); h.head = true; run(&h, 10); h.dead = h.stuckpin = true; run(&h, 3); OK(!h.armed, "program hangs, pin high: same");
    hw_new(&h); h.head = true; h.soc = .1f; h.cellbad = true; run(&h, 1900); OK(!h.armed && c.why == CH_WHY_CELL && c.locked, "cell stays below 3 V for 30 min: locked");
    hw_new(&h); h.head = true; h.soc = .0f; h.cellbad = false; run(&h, 10); for (int i = 0; i < 6 * 3600 + 60; i++) { h.soc = .5f; run(&h, 1); } OK(!h.armed && c.why == CH_WHY_TIME, "cell never gets full: stops after 6 h");
    hw_new(&h); h.head = true; run(&h, 10); h.wet = true; run(&h, 1); OK(!h.armed, "gets wet, head cuts: off"); h.wet = false; run(&h, 5); OK(h.armed, "dry again: goes on");
    printf(bad ? "%d FAILED\n" : "charging program: pass\n", bad); return bad > 0;
}
