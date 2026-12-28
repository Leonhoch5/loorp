#include "loorp_talk.h"
#include <string.h>
static int band_tick(talk_band_t *t, const talk_in_t *in) {
    uint16_t mv = in->rect_mv;
    int16_t temp = in->temp_c100;
    if (mv < (t->was ? 3600 : TALK_PRESENT_MV)) {
        talk_band_t old = *t;
        memset(t, 0, sizeof *t);
        if (old.away < 120 * 25) { /* the voltage can dip for a moment, and the pack comes and goes: the warming goes on counting */
            t->away = old.away + 1;
            t->why = old.why;
            t->coolest = old.coolest;
        } else {
            t->away = old.away;
            t->why = old.why == WHY_CELL_JUMP ? old.why : WHY_NOT; /* a bead that has moved does not go back by itself: until somebody has looked */
        }
        return CUR_SLOW; /* the pin floats, as in an empty band */
    }
    t->was = true;
    t->away = 0;
    t->since++;
    t->gentle |= in->cell_mv > TALK_GENTLE_MV;
    if (t->gentle && t->cur == CUR_SLOW && t->since > 8)
        t->thin = in->prog_mv < TALK_THIN_MV && mv > 4500 ? t->thin + (t->thin < 255) : 0;
    t->full |= in->done || t->thin > 25;
    bool cell_ok = in->cell_c100 != TALK_NO_CELL, skin_ok = temp && in->temp_true;
    if (temp && (!t->coolest || temp < t->coolest))
        t->coolest = temp;
    int rise = temp ? temp - t->coolest : 0;
    if (cell_ok && (t->since == 1 || t->cell_age >= 250))
        t->cell_then = in->cell_c100, t->cell_age = 0;
    t->cell_age += t->cell_age < 255;
    int jump = cell_ok ? in->cell_c100 - t->cell_then : 0, apart = cell_ok && skin_ok ? in->cell_c100 - temp : 0;
    /* told to stop one tick ago, after a tick at 21 mA: has the voltage risen? The first words are all at 21 mA for this */
    if (t->pairs < TALK_OBEY_PAIRS && t->cur == CUR_NONE && t->since > 9) {
        t->gain += (int)mv - t->before;
        if (++t->pairs == TALK_OBEY_PAIRS && t->gain >= TALK_OBEY_MV * TALK_OBEY_PAIRS)
            t->pairs = 255;
    }
    t->before = mv;
    if (!t->why) /* no charging without a thermistor that can be believed. The skin side alone does not see the cell */
        t->why = !cell_ok                            ? WHY_NO_THERMISTOR
                 : in->cell_c100 > TALK_CELL_STOP    ? WHY_CELL_HOT
                 : in->cell_c100 < TALK_CELL_COLD    ? WHY_CELL_COLD
                 : skin_ok && temp > TALK_SKIN_STOP  ? WHY_SKIN_HOT
                 : rise > TALK_RISE_STOP             ? WHY_RISE
                 : jump > TALK_CELL_JUMP || jump < -TALK_CELL_JUMP ? WHY_CELL_JUMP
                 : apart > TALK_CELL_APART || apart < -TALK_CELL_APART ? WHY_APART
                 : t->pairs == TALK_OBEY_PAIRS       ? WHY_CHIP
                                                     : WHY_NOT;
    bool full = t->full, no = t->why != WHY_NOT;
    bool warm = !cell_ok || in->cell_c100 > TALK_CELL_SLOW || (skin_ok && temp > TALK_SKIN_SLOW) || rise > TALK_RISE_SLOW || t->gentle || t->pairs != 255;
    /* A word is a row of short dips. A band that takes nothing between its words cannot be read: the pack hears one long dip, and
     * until 0.2.1 it never understood "too hot". So the band first stays at 21 mA between the dips, for 3 s at most, and then takes nothing */
    t->told = no ? t->told + (t->told < 60000) : 0;
    int cur = no ? (t->told > TALK_TELL || t->why == WHY_CHIP ? CUR_NONE : CUR_SLOW) : warm ? CUR_SLOW : CUR_FAST;
    if (t->since < 8)
        return CUR_SLOW;
    if (++t->tick >= 15) { /* a new word */
        t->tick = 0;
        t->word = full || no ? SAY_STOP : t->high < TALK_MV - 200 ? SAY_MORE : t->high > TALK_MV + 300 ? SAY_LESS : SAY_GOOD;
        t->left = (uint8_t)(t->word * 2);
        t->high = 0;
    }
    if (t->left) {
        t->left--;
        return t->left & 1 ? CUR_NONE : cur;
    }
    if (t->tick > (uint8_t)(t->word * 2 + 1))
        t->high = mv; /* measured under load, after the ripples of the dips */
    return cur;
}
int talk_band_tick(talk_band_t *t, const talk_in_t *in) {
    int c = band_tick(t, in);
    t->cur = (uint8_t)c;
    return c;
}

void talk_pack_init(talk_pack_t *p) {
    memset(p, 0, sizeof *p);
    p->step = PACK_STEPS;
    p->learn = true;
}
static void go(talk_pack_t *p, uint8_t s, uint16_t duty) {
    p->state = s;
    p->duty = duty;
    p->in_state = p->heard = p->gap = 0;
    p->dips = 0;
    p->step = s == PK_PING ? 0 : PACK_STEPS;
    p->low = p->news = false;
    p->base = p->fast = 0;
    p->over = 0;
}
static void listen(talk_pack_t *p, float ma) {
    p->fast += 0.5f * (ma - p->fast);
    if (p->in_state < 60) {
        p->base = p->fast;
        return;
    }
    p->base += (p->fast > p->base ? 0.10f : 0.002f) * (p->fast - p->base); /* follows the top, not the dips */
    bool low = p->low ? p->fast < 0.80f * p->base : p->fast < 0.68f * p->base;
    if (low && !p->low) {
        p->dips++;
        p->gap = 0;
    }
    p->low = low;
    p->gap += 5;
    if (p->dips && p->gap > 130) {
        p->word = p->dips;
        p->news = p->dips <= SAY_STOP; /* more dips than any word has: noise */
        p->dips = 0;
        if (low) { /* it stayed low: not a dip but a new level */
            p->base = p->fast;
            p->low = p->news = false;
        }
    }
}
static float diff(float a, float b) { return a > b ? a - b : b - a; }
void talk_pack_tick(talk_pack_t *p, float ma, uint16_t cell, bool poke) {
    p->in_state += 5;
    p->heard += 5;
    p->idle = poke || (p->duty && p->state != PK_PING) ? 0 : p->idle + 5;
    uint32_t pause = p->idle > 600000 ? 5000 : 2000;
    if (cell < (p->duty && p->state != PK_PING ? 3150 : 3300) && p->state != PK_EMPTY)
        go(p, PK_EMPTY, 0);
    if (p->duty && ma > PACK_MAX_MA && p->in_state > 10)
        go(p, PK_FAULT, 0);
    if (p->duty && p->state != PK_PING)
        listen(p, ma);
    switch (p->state) {
    case PK_EMPTY:
        if (cell > 3500)
            go(p, PK_REST, 0);
        break;
    case PK_FAULT:
        if (p->in_state > 10000)
            go(p, PK_BLOCK, 0);
        break;
    case PK_REST:
        if (poke || p->in_state >= pause) {
            go(p, PK_PING, PACK_PING_DUTY);
            p->forced = poke;
        }
        break;
    case PK_BLOCK: /* something lies there that does not answer: leave it alone until it is gone */
        if (poke || p->in_state >= pause) {
            go(p, PK_PING, PACK_PING_DUTY);
            p->forced = poke;
            p->blocked = !poke;
        }
        break;
    case PK_PING: /* 5 short steps through the frequencies. A band, or metal, shifts the coil's resonance */
        p->forced |= poke; /* a press during a search was lost before */
        if (p->in_state % 10 == 0) {
            p->sig[p->step] = ma * 3800.0f / cell;
            if (++p->step < PACK_STEPS)
                break;
            float d = 0, all = 0, dw = 0, aw = 0;
            for (int i = 0; i < PACK_STEPS; i++) {
                d += diff(p->sig[i], p->bare[i]);
                all += p->bare[i];
                dw += diff(p->sig[i], p->with[i]);
                aw += p->with[i];
            }
            if (p->lost) { /* silent in the middle of a charge. Band gone: this is the bare coil. Band still there: talk to it again */
                p->lost = false;
                p->learn = dw > 0.15f * aw;
                p->known = p->learn ? 0 : 8; /* 45 s, enough for a restart after an update */
                p->losses += !p->learn;
                p->blocked = p->losses > PACK_LOSSES;
            }
            bool changed = !p->learn && d > 0.3f * all, was = p->blocked;
            p->bare_seen = changed ? 0 : p->bare_seen < 255 ? p->bare_seen + 1 : 255;
            if (p->bare_seen >= PACK_BARE || p->forced) /* really gone, or somebody pressed the button: start afresh */
                p->talked = p->fed = p->blocked = was = false, p->losses = 0;
            if (p->learn || !changed) {
                for (int i = 0; i < PACK_STEPS; i++)
                    p->bare[i] = p->learn ? p->sig[i] : p->forced ? p->bare[i] : p->bare[i] + 0.1f * (p->sig[i] - p->bare[i]);
                p->learn = false;
                p->blind = p->forced; /* the button counts more than the search: it may have been switched on with the band on it */
            }
            if (changed || p->forced) {
                memcpy(p->with, p->sig, sizeof p->with);
                p->blind &= !changed;
                go(p, was ? PK_BLOCK : PK_TRY, was ? 0 : PACK_DUTY_START);
            } else
                go(p, was ? PK_BLOCK : PK_REST, 0);
            p->forced = false;
        }
        break;
    case PK_TRY:
    case PK_WAKE:
        if (p->news) {
            uint16_t d = p->duty;
            p->known = 0;
            p->talked = true;
            go(p, PK_RUN, d);
            break;
        }
        if (p->state == PK_TRY && p->in_state % 600 == 0 && p->duty < 420) /* a snug fit on a low cell needs a little more to wake up */
            p->duty += 40;
        if (p->state == PK_TRY && p->in_state > 3500) { /* silent: an empty band cannot talk yet. Little power, and not for long */
            if (p->blind || p->known) {
                p->known -= p->known > 0;
                go(p, PK_REST, 0);
            } else if (ma < PACK_WAKE_MA && !p->talked && !p->fed) { /* once. A band that has talked was not empty: its silence means stop */
                p->fed = true;
                go(p, PK_WAKE, PACK_DUTY_START);
            } else
                go(p, PK_BLOCK, 0);
        }
        p->over = ma > PACK_WAKE_MA ? p->over + 5 : 0;
        if (p->state == PK_WAKE && (p->over > 1000 || p->in_state > 600000)) /* 1 s: the first words of a band that wakes up */
            go(p, PK_BLOCK, 0);
        break;
    case PK_RUN:
        if (p->news) {
            p->news = false;
            p->heard = 0;
            if (p->in_state > 600000)
                p->losses = 0;
            if (p->word == SAY_MORE)
                p->duty += p->duty < PACK_DUTY_MAX ? 12 : 0;
            if (p->word == SAY_LESS)
                p->duty -= p->duty > PACK_DUTY_MIN ? 12 : 0;
            if (p->word == SAY_STOP)
                go(p, PK_FULL, 0);
        } else if (p->in_state > PACK_MAX_RUN_MS) {
            go(p, PK_BLOCK, 0); /* something is wrong: not again until the band was taken off or the button pressed */
        } else if (p->heard > 3000) {
            go(p, PK_PING, PACK_PING_DUTY);
            p->lost = true;
        }
        break;
    case PK_FULL: /* top up after 20 minutes, or when the button is pressed */
        if (poke || p->in_state > 1200000) {
            go(p, PK_PING, PACK_PING_DUTY);
            p->forced = poke;
        }
        break;
    }
}
void talk_pack_hot(talk_pack_t *p) {
    if (p->duty)
        go(p, PK_FAULT, 0);
}
/* the processor slept for ms with the coil off */
void talk_pack_slept(talk_pack_t *p, uint32_t ms) {
    p->in_state += ms;
    p->heard += ms;
    p->idle += ms;
}
