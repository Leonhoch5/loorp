/* see charge.h */
#include "charge.h"
static void stop(charge_t *c, uint8_t why, bool lock) {
    c->on = false;
    c->steady = 0;
    c->run = 0;
    if (why) /* the first reason stays until the head is taken off */
        c->why = c->why ? c->why : why;
    c->locked |= lock;
}
/* what must be right before and during charging. 0 = all good */
static uint8_t look(const charge_t *c, const charge_in_t *in) {
    bool again = c->why == CH_WHY_CELL_HOT || c->why == CH_WHY_SKIN_HOT || c->why == CH_WHY_FAULT;
    if (in->vin_mv > CH_HIGH_MV)
        return CH_WHY_SOURCE;
    if (in->bead_c100 == CH_NONE)
        return CH_WHY_SENSOR;
    if (in->bead_c100 > (again ? CH_AGAIN : CH_HOT))
        return CH_WHY_CELL_HOT;
    if (in->bead_c100 < CH_COLD)
        return CH_WHY_CELL_COLD;
    if (in->skin_c100 != CH_NONE && in->skin_c100 > (again ? CH_AGAIN + 200 : CH_SKIN_HOT))
        return CH_WHY_SKIN_HOT;
    if (in->cell_mv > CH_CELL_MAX)
        return CH_WHY_CELL;
    if (in->worn)
        return CH_WHY_WORN; /* off the wrist only */
    return CH_OK;
}
charge_out_t charge_tick(charge_t *c, const charge_in_t *in) {
    charge_out_t o = {0};
    bool there = in->vin_mv > CH_BOARD_MV;
    if (in->confirm && !c->on) {
        c->locked = false;
        c->locks = 0;
        if (there && (c->why == CH_WHY_SENSOR || c->why == CH_WHY_APART || c->why == CH_WHY_CELL || c->why == CH_WHY_SWITCH || c->why == CH_WHY_TIME || c->why == CH_WHY_SOURCE || c->why == CH_WHY_NOSTART))
            c->why = CH_OK;
    }
    /* the head checks the contacts a few times a second and is off for 1 ms: one low reading is not a loss */
    c->away = there ? 0 : c->away < 60000 ? c->away + 1 : c->away;
    if (c->away > 3 && c->on) /* a voltage in between: the contacts are dirty, not gone */
        stop(c, in->vin_mv > 2500 ? CH_WHY_CONTACT : CH_OK, false);
    if (c->away > 3) {
        c->full = false;
        c->steady = 0;
    }
    if (c->away == 5 * CH_HZ && !c->locked && !in->latched) /* taken off for 5 s: an old reason is forgotten, unless it is locked */
        c->why = CH_OK;
    /* a fault stored by the hardware. When the head is pulled off, the comparators can store a false one: then the contacts went first */
    if (in->latched) {
        bool real = c->on || c->fresh;
        c->on = false;
        c->steady = 0;
        if (real && !c->locked) {
            c->why = CH_WHY_FAULT;
            c->locks++;
            c->locked = true; /* the owner must look at it, every time */
        }
        if (there && in->bead_c100 == CH_NONE && !c->why)
            c->why = CH_WHY_SENSOR;
        /* released only on purpose: confirmed, or never real. And only when the band is cool. Without the head the bead cannot be read: the skin side must do */
        bool cool = in->skin_c100 != CH_NONE && in->skin_c100 < CH_AGAIN + 200 && (in->bead_c100 == CH_NONE ? !there : in->bead_c100 < CH_AGAIN);
        if (!c->locked && cool) {
            c->release = c->release < 1000 ? c->release + 1 : c->release;
            o.release = c->release > CH_HZ && c->release <= CH_HZ + 2; /* after one second, 80 ms long */
            if (c->release > 3 * CH_HZ)
                c->release = 0;
        } else
            c->release = 0;
        c->fresh = 0;
        return o;
    }
    c->release = 0;
    c->fresh = c->on && there ? 5 : c->fresh ? c->fresh - 1 : 0;
    if (!there)
        return o; /* pulses go on for the 1 ms gaps only because on stays set: see below */
    uint8_t w = look(c, in);
    if (!c->on) {
        if (c->locked || c->full)
            return o;
        if (w) {
            c->steady = 0;
            if (!c->why || c->why == CH_WHY_WORN || c->why == CH_WHY_CELL_COLD || w == CH_WHY_SENSOR)
                c->why = w;
            return o;
        }
        if (c->why == CH_WHY_SENSOR || c->why == CH_WHY_APART || c->why == CH_WHY_CELL || c->why == CH_WHY_SWITCH || c->why == CH_WHY_CONTACT || c->why == CH_WHY_TIME || c->why == CH_WHY_SOURCE || c->why == CH_WHY_NOSTART)
            return o; /* these end only when the head is taken off */
        if (in->ts_mv > 30) { /* the charger has power although nobody switched it on: Q7 is broken */
            stop(c, CH_WHY_SWITCH, true);
            return o;
        }
        if (++c->steady < CH_STEADY)
            return o;
        c->on = true;
        c->run = c->low = c->quiet = 0;
        c->vin_idle = in->vin_mv;
        c->why = CH_OK;
    }
    /* ---- running ---- */
    c->run++;
    if (w)
        stop(c, w, w == CH_WHY_CELL);
    else if (c->run > CH_START) {
        if (in->ts_mv < 30)
            stop(c, CH_WHY_NOSTART, false);
        else if (in->cell_c100 == CH_NONE)
            stop(c, CH_WHY_SENSOR, false);
        else if (in->cell_c100 - in->bead_c100 > CH_APART || in->bead_c100 - in->cell_c100 > CH_APART)
            stop(c, CH_WHY_APART, true);
        else if (c->vin_idle > in->vin_mv + CH_DROP_MV)
            stop(c, CH_WHY_CONTACT, false);
        else if (c->run > CH_LONGEST)
            stop(c, CH_WHY_TIME, false);
        c->low = in->cell_mv < 3000 ? c->low + 1 : 0;
        if (c->on && c->low > CH_EMPTY)
            stop(c, CH_WHY_CELL, true);
        c->quiet = in->busy ? 0 : c->quiet < 60000 ? c->quiet + 1 : c->quiet;
        if (c->on && c->quiet > 10 * CH_HZ && in->cell_mv > 4100) { /* charger says done */
            c->full = true;
            stop(c, CH_OK, false);
        }
    }
    o.beat = c->on && (c->run / 2) % 2; /* 6.25 pulses a second. No timer hardware makes them: they stop when this thread stops */
    return o;
}
