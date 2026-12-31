/* loorp, band side of the charging with the magnetic head. Plain C, no hardware calls, tested on a PC (tests/test_charge.c, tests/test_wired.c).
 * The hardware protects without this program: charger off by default, three heat trips and a trip for too much cell current, all with a memory, heartbeat, limiter and wet check in the head.
 * This program decides WHEN it may charge, and only it can start the charger or release a stored fault. */
#pragma once
#include <stdbool.h>
#include <stdint.h>
#define CH_HZ 25
#define CH_NONE INT16_MIN /* sensor missing, open or shorted */
/* limits, degrees x 100 and mV */
#define CH_COLD 500        /* below: no charging */
#define CH_HOT 3400        /* above: stop. The hardware trips at 34.7 to 37.7 */
#define CH_AGAIN 3050      /* a stop for heat ends only below this */
#define CH_SKIN_HOT 3850   /* skin side. The hardware trips at 39.7 to 43.1 */
#define CH_APART 500       /* the two sensors on the cell may differ by this much */
#define CH_BOARD_MV 4400   /* the head is on: 5 V minus losses */
#define CH_HIGH_MV 5700    /* more than USB may have: wrong or broken source */
#define CH_DROP_MV 400     /* contact voltage may fall by this much under load */
#define CH_CELL_MIN 2500   /* below: only a short, gentle recovery (the charger does it) */
#define CH_CELL_MAX 4300
#define CH_STEADY (2 * CH_HZ)              /* everything good for 2 s before the start */
#define CH_LONGEST (6 * 3600u * CH_HZ)     /* never longer than 6 h in one go (28 mA fill 120 mAh in about 4.5 h) */
#define CH_EMPTY (30 * 60u * CH_HZ)        /* a cell that stays below 3.0 V this long is broken */
#define CH_START (3 * CH_HZ)               /* the charger must have power this long after the first pulse */
#define CH_ODD 5                           /* a reading from the charger must be wrong this many times in a row, 0.2 s: the head's looks at the contacts disturb single ones */
enum { CH_OK, CH_WHY_CELL_HOT, CH_WHY_CELL_COLD, CH_WHY_SKIN_HOT, CH_WHY_SENSOR, CH_WHY_APART, CH_WHY_FAULT, CH_WHY_SOURCE, CH_WHY_CONTACT,
       CH_WHY_TIME, CH_WHY_CELL, CH_WHY_SWITCH, CH_WHY_WORN, CH_WHY_NOSTART }; /* why it does not charge */
typedef struct {
    uint16_t vin_mv, cell_mv; /* contacts, cell */
    int16_t bead_c100;  /* sensor 1 on the cell (J7), comparator side. Only valid while the head is on */
    int16_t cell_c100;  /* sensor 2 on the cell (J9), charger side. Only valid while the charger has power */
    int16_t skin_c100;  /* skin side diode, CH_NONE = not known */
    uint16_t ts_mv;     /* raw voltage of sensor 2: more than a few mV means that the charger has power */
    bool latched;       /* FAULT pin: the hardware has stored a heat fault */
    bool busy;          /* CHG_N pin low: the charger says it is charging */
    bool worn;          /* a pulse was seen in the last seconds: on a wrist */
    bool confirm;       /* the owner has confirmed in the app that the band may charge again */
} charge_in_t;
typedef struct {
    uint8_t why, locks;    /* reason; heat faults since the last confirmation */
    bool on, full, locked; /* running; done; stays off until confirm */
    uint8_t odd;           /* wrong readings in a row */
    uint16_t steady, away, release, quiet, fresh; /* ticks */
    uint32_t run, low;
    uint16_t vin_idle, last_vin;
} charge_t;
typedef struct { bool beat, release; } charge_out_t; /* level of ARM; pull FCLR_N low */
charge_out_t charge_tick(charge_t *c, const charge_in_t *in); /* exactly CH_HZ times a second */
