/* The charger chip needs no commands. CHG_CTL sets its current: floating 21 mA, low 51 mA, high none. The same pin talks to the
 * pack (core/loorp_talk.c), and while it floats it shows the charging current: 1 V on PROG is 21 mA. If the processor hangs, the pin floats and the pack, hearing nothing, switches off. */
#include "app.h"
#include "loorp_talk.h"
#include <zephyr/drivers/gpio.h>
#include <zephyr/settings/settings.h>
#define U DT_PATH(zephyr_user)
static const struct gpio_dt_spec ctl = GPIO_DT_SPEC_GET(U, chg_ctl_gpios), done = GPIO_DT_SPEC_GET(U, chrg_gpios);
static atomic_t on_pack, full, why;
static atomic_t moved; /* the thermistor may have come off: 1 = just found, 2 = kept over a restart, 3 = somebody has looked at it */
int power_init(void) {
    return gpio_pin_configure_dt(&ctl, GPIO_INPUT) | gpio_pin_configure_dt(&done, GPIO_INPUT);
}
void power_talk(uint16_t mv, uint16_t prog, int16_t temp, int16_t cell) {
    static talk_band_t t;
    static int is = -1;
    static uint16_t quiet; /* turns without the charger's "busy" while current is allowed */
    if (!t.was)
        quiet = 0;
    else if (is != CUR_NONE) /* our own pause proves nothing */
        quiet = gpio_pin_get_dt(&done) == 1 ? 0 : quiet < 1000 ? quiet + 1 : quiet;
    talk_in_t in = {.rect_mv = mv, .cell_mv = afe_cell_mv(), .prog_mv = prog, .done = quiet > 10 * LP0_PPG_HZ, .temp_c100 = temp, .temp_true = afe_temp_true(), .cell_c100 = cell};
    if (atomic_cas(&moved, 3, 0) && t.why == WHY_CELL_JUMP)
        t.why = WHY_NOT;
    if (atomic_get(&moved) && !t.why)
        t.why = WHY_CELL_JUMP;
    int c = talk_band_tick(&t, &in);
    if (t.why == WHY_CELL_JUMP)
        atomic_cas(&moved, 0, 1);
    atomic_set(&full, t.was && t.full);
    atomic_set(&on_pack, t.was);
    if (t.was && (t.why || t.since > 50)) /* the last reason stays readable after the pack is gone */
        atomic_set(&why, t.why);
    if (c != is) {
        is = c;
        gpio_pin_configure_dt(&ctl, c == CUR_SLOW ? GPIO_INPUT : c == CUR_FAST ? GPIO_OUTPUT_LOW : GPIO_OUTPUT_HIGH);
    }
}
static int m_load(const char *k, size_t n, settings_read_cb rd, void *arg) {
    ARG_UNUSED(k);
    uint8_t m = 0;
    if (n == 1 && rd(arg, &m, 1) == 1 && m)
        atomic_set(&moved, 2);
    return 0;
}
SETTINGS_STATIC_HANDLER_DEFINE(loorp_moved, "loorpm", NULL, m_load, NULL, NULL);
/* from the main loop: writing takes too long for the light thread */
void power_keep(void) {
    const uint8_t one = 1;
    if (atomic_get(&moved) == 1 && !settings_save_one("loorpm/v", &one, 1))
        atomic_cas(&moved, 1, 2);
}
void power_checked(void) { /* the owner has checked the thermistor and calibrated by hand */
    const uint8_t zero = 0;
    if (atomic_get(&moved)) {
        settings_save_one("loorpm/v", &zero, 1);
        atomic_set(&moved, 3);
        atomic_cas(&why, WHY_CELL_JUMP, WHY_NOT);
    }
}
bool power_charging(void) { return atomic_get(&on_pack); }
uint8_t power_why(void) { return (uint8_t)atomic_get(&why); }
bool power_heat(void) { return atomic_get(&why) >= WHY_CELL_HOT && atomic_get(&why) <= WHY_RISE; }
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
