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
    bool gentle, full, stop_heat; /* stop_heat: too hot, too cold or warmed up too much. Stays until the pack is off */
    int16_t coolest; /* lowest skin side reading since the band lies on the pack */
    uint16_t away;   /* ticks without the pack. Heat is only forgotten after two minutes of them */
    uint16_t high;  /* rectified volts between the dips, mV */
    uint32_t since; /* ticks on the pack */
} talk_band_t;
typedef struct {
    uint16_t rect_mv, cell_mv;
    uint16_t prog_mv; /* pin PROG while CHG_CTL floats: 1000 mV = 21 mA, less when the cell takes less */
    bool done;        /* the charger chip says done */
    int16_t temp_c100; /* skin side, 0 = not known */
    bool temp_true;    /* it has been calibrated. If not, only its changes can be trusted */
    int16_t cell_c100; /* thermistor on the cell, TALK_NO_CELL = none fitted or broken */
} talk_in_t;
/* Heat. A calculation, never measured: about 0.11 W arrive in the band at 51 mA, 0.05 W at 21 mA (sim/link_report.py).
 * The skin limit is below 43 degrees, the usual limit for long contact, because the sensor lies behind 1 mm of plastic. */
#define TALK_NO_CELL INT16_MIN
#define TALK_CELL_STOP 4200
#define TALK_CELL_SLOW 3900
#define TALK_CELL_COLD 500
#define TALK_SKIN_STOP 4100
#define TALK_SKIN_SLOW 3850
#define TALK_RISE_STOP 800 /* warmer by this much since it lies on the pack. Works without calibration */
#define TALK_RISE_SLOW 500
#define TALK_MV 4900 /* wanted at the charger chip. Every volt more only makes heat */
#define TALK_PRESENT_MV 4200
#define TALK_GENTLE_MV 4060 /* a nearly full cell: 21 mA from here on, so that the current can be read */
#define TALK_THIN_MV 660    /* 14 mA is full enough. Below about 10 mA the pack can no longer hear the dips */
/* Returns what the charger chip may take right now. */
int talk_band_tick(talk_band_t *t, const talk_in_t *in);
/* ---- pack side, call every 5 ms ---- */
#define PACK_MAX_RUN_MS (8 * 3600000u) /* a full charge at the slow rate takes 6 hours */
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
void talk_pack_hot(talk_pack_t *p); /* the pack itself is too hot: coil off, and no new try until the band was taken off */
void talk_pack_slept(talk_pack_t *p, uint32_t ms);
