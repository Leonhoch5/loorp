/* The light front end is built from an op-amp and transistors, so the processor does the timing itself.
 * One turn, 25 times a second: amplifier on, 300 us to wake up, dark reading, LED on, 60 us to settle, 8 readings, LED off, dark
 * reading. LED light about 0.1 ms per colour and turn. Settling times from sim/afe_settle.py, to be checked on a real board. */
#include "app.h"
#include <errno.h>
#include <hal/nrf_saadc.h>
#include <math.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/logging/log.h>
#include <zephyr/settings/settings.h>
LOG_MODULE_REGISTER(afe, LOG_LEVEL_INF);
#define U DT_PATH(zephyr_user)
static const struct gpio_dt_spec pwr = GPIO_DT_SPEC_GET(U, afe_pwr_gpios);
static const struct gpio_dt_spec ledi[3] = {GPIO_DT_SPEC_GET_BY_IDX(U, ledi_gpios, 0), GPIO_DT_SPEC_GET_BY_IDX(U, ledi_gpios, 1), GPIO_DT_SPEC_GET_BY_IDX(U, ledi_gpios, 2)};
static const struct gpio_dt_spec sel[3] = {GPIO_DT_SPEC_GET_BY_IDX(U, led_sel_gpios, 0), GPIO_DT_SPEC_GET_BY_IDX(U, led_sel_gpios, 1), GPIO_DT_SPEC_GET_BY_IDX(U, led_sel_gpios, 2)};
enum { AIN_TEMP = 1, AIN_PPG = 2, AIN_CELL = 5, AIN_HEAD = 6, AIN_TS = 7, AIN_NTC = 8 }; /* PSELP numbers: AIN0, AIN1, AIN4 to AIN7 */
#define FULL 16383 /* 14 bit */
static int adc_ref(int pin, nrf_saadc_gain_t gain, nrf_saadc_acqtime_t t, nrf_saadc_reference_t ref) {
    static volatile int16_t out; /* the converter writes here by itself */
    nrf_saadc_channel_config_t c = {.resistor_p = NRF_SAADC_RESISTOR_DISABLED, .resistor_n = NRF_SAADC_RESISTOR_DISABLED, .gain = gain,
                                    .reference = ref, .acq_time = t, .mode = NRF_SAADC_MODE_SINGLE_ENDED, .burst = NRF_SAADC_BURST_ENABLED};
    nrf_saadc_channel_init(NRF_SAADC, 0, &c);
    nrf_saadc_channel_input_set(NRF_SAADC, 0, (nrf_saadc_input_t)pin, NRF_SAADC_INPUT_DISABLED);
    nrf_saadc_buffer_init(NRF_SAADC, (nrf_saadc_value_t *)(uintptr_t)&out, 1);
    nrf_saadc_event_clear(NRF_SAADC, NRF_SAADC_EVENT_STARTED);
    nrf_saadc_event_clear(NRF_SAADC, NRF_SAADC_EVENT_END);
    nrf_saadc_task_trigger(NRF_SAADC, NRF_SAADC_TASK_START);
    for (int i = 0; i < 1000 && !nrf_saadc_event_check(NRF_SAADC, NRF_SAADC_EVENT_STARTED); i++) {
    }
    nrf_saadc_task_trigger(NRF_SAADC, NRF_SAADC_TASK_SAMPLE);
    for (int i = 0; i < 20000 && !nrf_saadc_event_check(NRF_SAADC, NRF_SAADC_EVENT_END); i++) {
    }
    return out < 0 ? 0 : out;
}
static int adc(int pin, nrf_saadc_gain_t gain, nrf_saadc_acqtime_t t) { return adc_ref(pin, gain, t, NRF_SAADC_REFERENCE_INTERNAL); }
static void adc_on(bool on) {
    if (on) {
        nrf_saadc_resolution_set(NRF_SAADC, NRF_SAADC_RESOLUTION_14BIT);
        nrf_saadc_oversample_set(NRF_SAADC, NRF_SAADC_OVERSAMPLE_8X);
        nrf_saadc_enable(NRF_SAADC);
    } else {
        nrf_saadc_event_clear(NRF_SAADC, NRF_SAADC_EVENT_STOPPED);
        nrf_saadc_task_trigger(NRF_SAADC, NRF_SAADC_TASK_STOP);
        for (int i = 0; i < 1000 && !nrf_saadc_event_check(NRF_SAADC, NRF_SAADC_EVENT_STOPPED); i++) {
        }
        nrf_saadc_disable(NRF_SAADC); /* left on it takes over 1 mA */
    }
}
/* ---- one colour ---- */
typedef struct {
    uint8_t level; /* 1..7, 7 mA each */
    uint8_t wait;  /* turns until the level may change again */
} light_t;
static light_t col[3] = {{3, 0}, {1, 0}, {1, 0}};
static void drive(uint8_t level) {
    for (int i = 0; i < 3; i++)
        gpio_pin_set_dt(&ledi[i], level >> i & 1);
}
#define PPG_ADC() adc(AIN_PPG, NRF_SAADC_GAIN1_5, NRF_SAADC_ACQTIME_3US) /* full scale 3.0 V, 8 readings in 40 us */
/* light of this colour alone, less the daylight. Scaled to one LED step, so a new level makes no jump */
static float flash(int c, bool *spoilt) {
    light_t *l = &col[c];
    int before = PPG_ADC();
    gpio_pin_set_dt(&sel[c], 1);
    drive(l->level);
    k_busy_wait(60);
    int lit = PPG_ADC();
    drive(0);
    gpio_pin_set_dt(&sel[c], 0);
    k_busy_wait(40);
    int after = PPG_ADC();
    float net = (float)lit - 0.5f * (float)(before + after);
    *spoilt = lit > FULL * 97 / 100;
    if (l->wait)
        l->wait--;
    else if ((lit > FULL * 85 / 100 && l->level > 1) || (net < FULL * 0.25f && lit < FULL * 55 / 100 && l->level < 7)) {
        l->level += lit > FULL * 85 / 100 ? -1 : 1;
        l->wait = LP0_PPG_HZ; /* once a second at most */
        *spoilt = true;
    }
    return net > 0 ? net * 64.0f / l->level : 0;
}
/* ---- skin temperature: a diode on 28 uA loses about 2.1 mV per degree. Its level differs from part to part, so the band is
 * told its temperature once (afe_temp_set). Until then the error can be 10 degrees; changes are right from the start ---- */
#define DIODE_MV_25 480.0f
#define DIODE_MV_K 2.1f
static float t_off, t_now;
static atomic_t t_have, t_true;
static int t_load(const char *k, size_t n, settings_read_cb rd, void *arg) {
    ARG_UNUSED(k);
    if (n != sizeof t_off || rd(arg, &t_off, n) != (ssize_t)n)
        return -EINVAL;
    atomic_set(&t_true, 1);
    return 0;
}
SETTINGS_STATIC_HANDLER_DEFINE(loorp, "loorp", NULL, t_load, NULL, NULL);
int afe_temp(int16_t *c) {
    if (!atomic_get(&t_have))
        return -EAGAIN;
    *c = (int16_t)lroundf((t_now + t_off) * 100);
    return 0;
}
int afe_temp_set(int16_t c100) {
    if (!atomic_get(&t_have))
        return -EAGAIN;
    t_off = (float)c100 / 100 - t_now;
    atomic_set(&t_true, 1);
    return settings_save_one("loorp/t", &t_off, sizeof t_off);
}
bool afe_temp_true(void) { return atomic_get(&t_true); }
/* ---- bead on the cell, 10k and B 3435, against 100k from the cable supply VP. VP is the contact voltage less fuse and diode. Good to about 2 degrees.
 * Only alive while the head is on ---- */
static atomic_t cell_c100 = INT16_MIN, head_mv;
static int16_t ntc(int raw, int vin) {
    float r = (float)raw / FULL * 1200.0f / (float)(vin - 350);
    if (vin < 4000 || r < 0.012f || r > 0.24f) /* above 90 or below -4 degrees: broken, shorted or not there */
        return INT16_MIN;
    float k = 1.0f / (1.0f / 298.15f + logf(10.0f * r / (1.0f - r)) / 3435.0f);
    return (int16_t)lroundf((k - 273.15f) * 100);
}
static int contacts(void) { return (int)((uint32_t)adc(AIN_HEAD, NRF_SAADC_GAIN1_5, NRF_SAADC_ACQTIME_10US) * 3000u / FULL * 43 / 10); } /* 330k and 100k: 77k, 10 us will do. 40 us cost 10 uA on average */
int16_t afe_cell_temp(void) { return (int16_t)atomic_get(&cell_c100); }
/* ---- the thread ---- */
typedef struct {
    float green, red, ir;
    bool three, bad; /* bad: the light was just being adjusted. The value is the one before, so that no beat loses time */
} sample_t;
K_MSGQ_DEFINE(samples, sizeof(sample_t), 32, 4);
static atomic_t light_on, spo2_on, cell_mv;
static K_SEM_DEFINE(turn, 0, 1);
static atomic_t alive_at, lost;
static void tock(struct k_timer *t) {
    ARG_UNUSED(t);
    k_sem_give(&turn);
}
static K_TIMER_DEFINE(clock40, tock, NULL);
static void work(void *a, void *b, void *c) {
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    for (uint32_t n = 0;; n++) {
        k_sem_take(&turn, K_FOREVER);
        atomic_set(&alive_at, (atomic_val_t)k_uptime_get_32());
        bool light = atomic_get(&light_on), slow = n % (power_charging() ? LP0_PPG_HZ : 10 * LP0_PPG_HZ) == 0; /* on the head every second */
        if (light || slow) {
            gpio_pin_set_dt(&pwr, 1);
            k_usleep(300);
        }
        static uint8_t seen; /* the head was on within the last second: look every time, or one missed reading would count five times */
        bool look = n % 5 == 0 || seen || power_charging();
        if (light || slow || look)
            adc_on(true);
        if (light) {
            sample_t s = {0};
            bool bad, x;
            s.green = flash(0, &bad);
            if (atomic_get(&spo2_on)) {
                s.red = flash(1, &x);
                s.ir = flash(2, &x);
                s.three = !x;
            }
            static float before;
            s.bad = bad;
            before = s.green = bad && before > 0 ? before : s.green;
            if (k_msgq_put(&samples, &s, K_NO_WAIT))
                atomic_set(&lost, 1);
        }
        if (slow) {
            k_usleep(700); /* the diode's capacitor */
            float mv = (float)adc(AIN_TEMP, NRF_SAADC_GAIN1, NRF_SAADC_ACQTIME_40US) * 600.0f / FULL;
            float t = 25.0f + (DIODE_MV_25 - mv) / DIODE_MV_K;
            t_now = atomic_get(&t_have) ? t_now + 0.3f * (t - t_now) : t;
            atomic_set(&t_have, mv > 200 && mv < 595);
            uint32_t v = (uint32_t)adc(AIN_CELL, NRF_SAADC_GAIN1_4, NRF_SAADC_ACQTIME_40US) * 2400u / FULL * 2;
            atomic_val_t old = atomic_get(&cell_mv);
            atomic_set(&cell_mv, old ? (old * 3 + (atomic_val_t)v) / 4 : (atomic_val_t)v);
        }
        if (light || slow)
            gpio_pin_set_dt(&pwr, 0);
        uint16_t ts = 0;
        if (look) { /* five times a second is enough to notice the head */
            int v = contacts();
            seen = v > 4000 ? LP0_PPG_HZ : seen ? seen - 1 : 0;
            if (v > 4000) { /* Both sensors on the cell live from the head's voltage. The head takes it away for 1 ms, 7 times a second, to look at the contacts. So: voltage,
                             * sensors, voltage again, all within 1 ms. When the two voltages differ, this turn says nothing and must not look like a broken sensor */
                int bead = adc(AIN_NTC, NRF_SAADC_GAIN1_2, NRF_SAADC_ACQTIME_40US);
                if (power_charging())
                    ts = (uint16_t)((uint32_t)adc(AIN_TS, NRF_SAADC_GAIN1_5, NRF_SAADC_ACQTIME_40US) * 3000u / FULL);
                int after = contacts();
                if (after > 4000 && v - after < 150 && after - v < 150)
                    atomic_set(&cell_c100, ntc(bead, (v + after) / 2));
                else
                    v = MIN(MIN(v, after), 4300); /* below CH_BOARD_MV */
            } else if (!seen && !power_charging())
                atomic_set(&cell_c100, INT16_MIN);
            atomic_set(&head_mv, v);
        }
        if (light || slow || look)
            adc_on(false);
        int16_t t = 0;
        afe_temp(&t);
        power_sense((uint16_t)atomic_get(&head_mv), ts, afe_cell_temp(), t);
    }
}
static K_THREAD_STACK_DEFINE(stack, 1536);
static struct k_thread thread;
int afe_init(void) {
    int e = gpio_pin_configure_dt(&pwr, GPIO_OUTPUT_INACTIVE);
    for (int i = 0; i < 3; i++) {
        e |= gpio_pin_configure_dt(&ledi[i], GPIO_OUTPUT_INACTIVE);
        e |= gpio_pin_configure_dt(&sel[i], GPIO_OUTPUT_INACTIVE);
    }
    adc_on(true); /* the converter's own offset, once */
    nrf_saadc_event_clear(NRF_SAADC, NRF_SAADC_EVENT_CALIBRATEDONE);
    nrf_saadc_task_trigger(NRF_SAADC, NRF_SAADC_TASK_CALIBRATEOFFSET);
    for (int i = 0; i < 1000 && !nrf_saadc_event_check(NRF_SAADC, NRF_SAADC_EVENT_CALIBRATEDONE); i++)
        k_busy_wait(10);
    adc_on(false);
    atomic_set(&light_on, 1);
    /* above the main loop, which can be busy with the flash for 0.1 s */
    k_thread_create(&thread, stack, K_THREAD_STACK_SIZEOF(stack), work, NULL, NULL, NULL, CONFIG_MAIN_THREAD_PRIORITY - 2, K_FP_REGS, K_NO_WAIT);
    k_thread_name_set(&thread, "light");
    k_timer_start(&clock40, K_MSEC(40), K_MSEC(40));
    return e ? -EIO : 0;
}
bool afe_simulated(void) { return false; }
int afe_light(bool on) {
    atomic_set(&light_on, on);
    if (!on)
        k_msgq_purge(&samples);
    return 0;
}
static sample_t last;
int afe_ppg(float *g) {
    if (k_msgq_get(&samples, &last, K_NO_WAIT))
        return -EAGAIN;
    *g = last.green;
    if (atomic_cas(&lost, 1, 0)) /* the main loop was away for more than a second */
        return -EOVERFLOW;
    return last.bad ? 1 : 0;
}
uint32_t afe_alive_at(void) { return (uint32_t)atomic_get(&alive_at); }
uint8_t afe_level(void) { return col[0].level; }
int afe_spo2(bool on) {
    atomic_set(&spo2_on, on);
    return 0;
}
int afe_red_ir(float v[2]) {
    if (!last.three)
        return -EAGAIN;
    v[0] = last.red;
    v[1] = last.ir;
    return 0;
}
uint16_t afe_cell_mv(void) { return (uint16_t)atomic_get(&cell_mv); }
uint16_t afe_head_mv(void) { return (uint16_t)atomic_get(&head_mv); }
