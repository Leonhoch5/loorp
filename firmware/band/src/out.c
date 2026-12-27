/* motor and side lights */
#include "app.h"
#include <zephyr/drivers/gpio.h>
#define U DT_PATH(zephyr_user)
static const struct gpio_dt_spec motor = GPIO_DT_SPEC_GET(U, motor_gpios);
static const struct gpio_dt_spec side[2] = {GPIO_DT_SPEC_GET_BY_IDX(U, side_gpios, 0), GPIO_DT_SPEC_GET_BY_IDX(U, side_gpios, 1)};
/* on, off, on ... in 10 ms. The phone app speaks in effect numbers of a DRV2605L; these come closest */
static const uint8_t CLICK[] = {7, 0}, TWICE[] = {8, 12, 8, 0}, THREE[] = {8, 12, 8, 12, 8, 0}, BUZZ[] = {50, 0}, LONG[] = {100, 0}, SOFT[] = {4, 0};
static const uint8_t *play;
static void step(struct k_work *w);
static K_WORK_DELAYABLE_DEFINE(work, step);
static bool spin;
static void step(struct k_work *w) {
    ARG_UNUSED(w);
    if (!play || !*play) {
        spin = false;
        gpio_pin_set_dt(&motor, 0);
        return;
    }
    spin = !spin;
    gpio_pin_set_dt(&motor, spin);
    k_work_schedule(&work, K_MSEC(*play++ * 10));
}
int out_init(void) {
    return gpio_pin_configure_dt(&motor, GPIO_OUTPUT_INACTIVE) | gpio_pin_configure_dt(&side[0], GPIO_OUTPUT_INACTIVE) | gpio_pin_configure_dt(&side[1], GPIO_OUTPUT_INACTIVE);
}
int out_buzz(uint8_t e) {
    struct k_work_sync s;
    k_work_cancel_delayable_sync(&work, &s);
    gpio_pin_set_dt(&motor, 0);
    spin = false;
    play = e >= 10 && e <= 11 ? TWICE : e == 12 || e == 13 ? THREE : e == 14 || e == 47 || (e >= 48 && e <= 51) ? BUZZ : e == 15 || e == 16 ? LONG : e >= 7 && e <= 9 ? SOFT : e <= 6 ? CLICK : BUZZ;
    k_work_schedule(&work, K_NO_WAIT);
    return 0;
}
void out_side(bool g, bool r) {
    gpio_pin_set_dt(&side[0], g);
    gpio_pin_set_dt(&side[1], r);
}
