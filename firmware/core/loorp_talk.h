/* How the band and its pack talk. The band has no wire to the pack, but it can stop taking current for a moment: the pack sees
 * its own supply current dip. Every 0.6 s the band sends one word, coded as a number of dips (40 ms each).
 * No word for 3 s: no band there, the pack switches off. Plain C, tested on a PC. */
#pragma once
#include <stdbool.h>
#include <stdint.h>
enum { SAY_MORE = 1, SAY_GOOD = 2, SAY_LESS = 3, SAY_STOP = 4 };
enum { CUR_FAST, CUR_SLOW, CUR_NONE }; /* what the charger chip may take: 51, 21, 0 mA */
/* ---- band side, call 25 times a second ---- */
typedef struct {
    uint8_t tick, left, word;
    bool on, was;
    uint8_t cur, thin; /* what the charger was told last; ticks in a row with little current */
    bool gentle, full;
    uint16_t high;  /* rectified volts between the dips, mV */
    uint32_t since; /* ticks on the pack */
} talk_band_t;
typedef struct {
    uint16_t rect_mv, cell_mv;
    uint16_t prog_mv; /* pin PROG while CHG_CTL floats: 1000 mV = 21 mA, less when the cell takes less */
    bool done;        /* the charger chip says done */
    int16_t temp_c100; /* skin side, 0 = not known */
} talk_in_t;
#define TALK_MV 4900 /* wanted at the charger chip. Every volt more only makes heat */
#define TALK_PRESENT_MV 4200
#define TALK_GENTLE_MV 4060 /* a nearly full cell: 21 mA from here on, so that the current can be read */
#define TALK_THIN_MV 660    /* 14 mA is full enough. Below about 10 mA the pack can no longer hear the dips */
/* Returns what the charger chip may take right now. */
int talk_band_tick(talk_band_t *t, const talk_in_t *in);
/* ---- pack side, call every 5 ms ---- */
enum { PK_REST, PK_PING, PK_TRY, PK_WAKE, PK_RUN, PK_FULL, PK_FAULT, PK_EMPTY, PK_BLOCK };
typedef struct {
    uint8_t state, dips, word;
    bool low, news;
    uint16_t duty;        /* per mille, 0 = coil off */
    uint32_t in_state;    /* ms */
    uint32_t heard;       /* ms since the last word */
    uint32_t gap;         /* ms since the last dip */
    float base, fast;     /* mA */
    uint8_t step;         /* which frequency the coil should run at: 0 to 4 while searching, PACK_STEPS for charging */
    float sig[5], bare[5]; /* search current per frequency, now and with nothing on the coil */
    float with[5];        /* the same with the band on it, from the last time */
    bool learn, blocked, forced, lost, blind;
    uint8_t known;        /* a band that fell silent in the middle of a charge gets this many more chances */
    uint16_t over;        /* ms above the current a silent band may take */
    uint32_t idle;        /* ms since something happened: it looks less often then */
} talk_pack_t;
#define PACK_DUTY_START 300
#define PACK_DUTY_MIN 120
#define PACK_DUTY_MAX 480
#define PACK_MAX_MA 260
#define PACK_WAKE_MA 66
#define PACK_STEPS 5
#define PACK_PING_DUTY 50
/* timer counts at 48 MHz for each step: 87 to 120 kHz to search, 127.7 kHz to charge */
#define PACK_ARR {552, 510, 470, 434, 400, 376}
void talk_pack_init(talk_pack_t *p);
/* coil_ma: supply current of the coil driver, mean of the last 5 ms. cell_mv: the pack's cell, at rest while the coil is off. poke: button or USB just plugged */
void talk_pack_tick(talk_pack_t *p, float coil_ma, uint16_t cell_mv, bool poke);
void talk_pack_slept(talk_pack_t *p, uint32_t ms);
