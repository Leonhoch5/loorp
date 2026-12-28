/* trial 3: charging over the magnetic contacts. Same calls as firmware/band/src/power.c, the decisions are in charge.c.
 * The pulses on ARM are made here, in the light thread, 25 calls a second. If that thread stops, the hardware switches the charger off within about 2 s. */
#include "app.h"
#include "charge.h"
#include "loorp_talk.h"
#include <math.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/settings/settings.h>
#define U DT_PATH(zephyr_user)
static const struct gpio_dt_spec arm = GPIO_DT_SPEC_GET(U, arm_gpios), chg = GPIO_DT_SPEC_GET(U, chrg_gpios), fault = GPIO_DT_SPEC_GET(U, fault_gpios), clear = GPIO_DT_SPEC_GET(U, fault_clear_gpios);
static atomic_t there, full, why, locked, worn, confirm, lock_change;
int power_init(void) {
    return gpio_pin_configure_dt(&arm, GPIO_OUTPUT_INACTIVE) | gpio_pin_configure_dt(&chg, GPIO_INPUT) | gpio_pin_configure_dt(&fault, GPIO_INPUT) | gpio_pin_configure_dt(&clear, GPIO_INPUT); /* clear stays open, a resistor holds it high */
}
void power_worn(bool on) { atomic_set(&worn, on); }
void power_sense(uint16_t vin, uint16_t ts, int16_t bead, int16_t skin) {
    static charge_t c;
    static bool releasing, begun;
    if (!begun) {
        begun = true;
        c.locked = atomic_get(&locked);
        c.why = c.locked ? CH_WHY_FAULT : CH_OK;
    }
    /* sensor 2: the charger sends 50 uA through it, 200k lie parallel */
    float r = ts * 20.0f, t2 = 0;
    bool good = ts > 100 && ts < 1500 && r < 190000;
    if (good) {
        r = r * 200000 / (200000 - r);
        t2 = 1 / (1 / 298.15f + logf(r / 10000) / 3435) - 273.15f;
    }
    charge_in_t in = {.vin_mv = vin, .cell_mv = afe_cell_mv(), .bead_c100 = vin > CH_BOARD_MV ? bead : CH_NONE, .cell_c100 = good ? (int16_t)(t2 * 100) : CH_NONE, .skin_c100 = skin ? skin : CH_NONE, .ts_mv = ts,
                      .latched = gpio_pin_get_dt(&fault) == 1, .busy = gpio_pin_get_dt(&chg) == 1, .worn = atomic_get(&worn), .confirm = atomic_cas(&confirm, 1, 0)};
    charge_out_t o = charge_tick(&c, &in);
    gpio_pin_set_dt(&arm, o.beat);
    if (o.release != releasing) {
        releasing = o.release;
        gpio_pin_configure_dt(&clear, releasing ? GPIO_OUTPUT_LOW : GPIO_INPUT);
    }
    if (atomic_get(&locked) != c.locked) {
        atomic_set(&locked, c.locked);
        atomic_set(&lock_change, 1);
    }
    atomic_set(&there, vin > CH_BOARD_MV || c.on);
    atomic_set(&full, c.full);
    atomic_set(&why, c.why);
}
static int m_load(const char *k, size_t n, settings_read_cb rd, void *arg) {
    ARG_UNUSED(k);
    uint8_t m = 0;
    if (n == 1 && rd(arg, &m, 1) == 1)
        atomic_set(&locked, m != 0);
    return 0;
}
SETTINGS_STATIC_HANDLER_DEFINE(loorp_lock, "loorpq", NULL, m_load, NULL, NULL);
void power_keep(void) { /* main loop: a stored heat fault survives a restart */
    if (atomic_cas(&lock_change, 1, 0)) {
        uint8_t m = (uint8_t)atomic_get(&locked);
        if (settings_save_one("loorpq/v", &m, 1))
            atomic_set(&lock_change, 1);
    }
}
void power_checked(void) { atomic_set(&confirm, 1); } /* the owner has looked at the band and says so in the app */
bool power_charging(void) { return atomic_get(&there); }
uint8_t power_why(void) { /* the app knows the reasons of the older band */
    static const uint8_t old[] = {[CH_OK] = WHY_NOT, [CH_WHY_CELL_HOT] = WHY_CELL_HOT, [CH_WHY_CELL_COLD] = WHY_CELL_COLD, [CH_WHY_SKIN_HOT] = WHY_SKIN_HOT, [CH_WHY_SENSOR] = WHY_NO_THERMISTOR, [CH_WHY_APART] = WHY_APART,
                                  [CH_WHY_FAULT] = WHY_CELL_HOT, [CH_WHY_SOURCE] = WHY_CHIP, [CH_WHY_CONTACT] = WHY_CHIP, [CH_WHY_TIME] = WHY_CHIP, [CH_WHY_CELL] = WHY_CHIP, [CH_WHY_SWITCH] = WHY_CHIP, [CH_WHY_WORN] = WHY_NOT, [CH_WHY_NOSTART] = WHY_CHIP};
    return old[atomic_get(&why)];
}
bool power_heat(void) { return power_why() >= WHY_CELL_HOT && power_why() <= WHY_RISE; }
bool power_full(void) { return atomic_get(&full); }
uint8_t power_percent(void) {
    /* rest voltage of an ordinary 4.2 V cell */
    static const uint16_t v[] = {3300, 3500, 3610, 3680, 3730, 3770, 3820, 3890, 3970, 4060, 4160};
    static int pct = -1;
    int mv = afe_cell_mv();
    if (!mv)
        return 0;
    if (power_charging())
        mv -= 40; /* what the charging current adds */
    int p = 0;
    while (p < 10 && mv >= v[p + 1 > 10 ? 10 : p + 1])
        p++;
    p = p >= 10 ? 100 : mv < v[0] ? 0 : p * 10 + (mv - v[p]) * 10 / (v[p + 1] - v[p]);
    if (power_full())
        p = 100;
    /* a voltage wobbles, a percentage should not: only down on the wrist, only up on the pack */
    pct = pct < 0 ? p : power_charging() ? MAX(pct, p) : p < pct ? pct - 1 : p > pct + 15 ? p : pct;
    return (uint8_t)MAX(pct, 1);
}
bool power_low(void) { return afe_cell_mv() && afe_cell_mv() < 3350 && !power_charging(); }
