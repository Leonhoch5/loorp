/* Stand-ins for the Zephyr and Nordic calls in band/src/afe.c and power.c, for test_wired.c. The answers come from the made-up world there. Every call takes the time it would take on the chip. */
#pragma once
#include <errno.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <sys/types.h>
#define ARG_UNUSED(x) (void)(x)
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#define DT_PATH(x) 0
enum { P_afe_pwr_gpios = 1, P_ledi_gpios, P_led_sel_gpios, P_chrg_gpios, P_arm_gpios, P_fault_gpios, P_fault_clear_gpios };
struct gpio_dt_spec { int pin; };
#define GPIO_DT_SPEC_GET(n, p) {P_##p}
#define GPIO_DT_SPEC_GET_BY_IDX(n, p, i) {P_##p}
enum { GPIO_INPUT = 1, GPIO_OUTPUT_LOW, GPIO_OUTPUT_HIGH, GPIO_OUTPUT_INACTIVE };
/* the world */
void world_pin(int pin, int mode);
void world_set(int pin, int v);
int world_get(int pin);
double world_volts(int ain);       /* what the converter sees, V */
void world_us(double us);          /* time passes */
uint32_t world_ms(void);
void world_wait(void);             /* until the next 40 ms */
void world_say(const char *what, int v);
static inline int gpio_pin_configure_dt(const struct gpio_dt_spec *s, int m) { world_pin(s->pin, m); return 0; }
static inline int gpio_pin_set_dt(const struct gpio_dt_spec *s, int v) { world_set(s->pin, v); return 0; }
static inline int gpio_pin_get_dt(const struct gpio_dt_spec *s) { return world_get(s->pin); }
/* converter */
typedef int nrf_saadc_gain_t, nrf_saadc_acqtime_t, nrf_saadc_reference_t, nrf_saadc_input_t;
typedef int16_t nrf_saadc_value_t;
typedef struct { int resistor_p, resistor_n, gain, reference, acq_time, mode, burst; } nrf_saadc_channel_config_t;
enum { NRF_SAADC_RESISTOR_DISABLED, NRF_SAADC_MODE_SINGLE_ENDED, NRF_SAADC_BURST_ENABLED, NRF_SAADC_INPUT_DISABLED, NRF_SAADC_EVENT_STARTED, NRF_SAADC_EVENT_END, NRF_SAADC_EVENT_STOPPED, NRF_SAADC_EVENT_CALIBRATEDONE, NRF_SAADC_TASK_START, NRF_SAADC_TASK_SAMPLE, NRF_SAADC_TASK_STOP, NRF_SAADC_TASK_CALIBRATEOFFSET, NRF_SAADC_RESOLUTION_14BIT, NRF_SAADC_OVERSAMPLE_8X, NRF_SAADC_REFERENCE_INTERNAL, NRF_SAADC_REFERENCE_VDD4, NRF_SAADC_ACQTIME_3US, NRF_SAADC_ACQTIME_10US, NRF_SAADC_ACQTIME_40US, NRF_SAADC_GAIN1 = 100, NRF_SAADC_GAIN1_2 = 50, NRF_SAADC_GAIN1_4 = 25, NRF_SAADC_GAIN1_5 = 20 };
#define NRF_SAADC 0
static nrf_saadc_channel_config_t adc_c_; static int adc_in_; static nrf_saadc_value_t *adc_to_;
static inline void nrf_saadc_channel_init(int s, int c, const nrf_saadc_channel_config_t *k) { (void)s; (void)c; adc_c_ = *k; }
static inline void nrf_saadc_channel_input_set(int s, int c, int p, int n) { (void)s; (void)c; (void)n; adc_in_ = p; }
static inline void nrf_saadc_buffer_init(int s, nrf_saadc_value_t *b, int n) { (void)s; (void)n; adc_to_ = b; }
static inline void nrf_saadc_event_clear(int s, int e) { (void)s; (void)e; }
static inline int nrf_saadc_event_check(int s, int e) { (void)s; (void)e; return 1; }
static inline void nrf_saadc_task_trigger(int s, int t) { (void)s; if (t == NRF_SAADC_TASK_SAMPLE) { double v = 0; for (int i = 0; i < 8; i++) { v += world_volts(adc_in_) / 8; world_us(2 + (adc_c_.acq_time == NRF_SAADC_ACQTIME_40US ? 40 : adc_c_.acq_time == NRF_SAADC_ACQTIME_10US ? 10 : 3)); } double r = adc_c_.reference == NRF_SAADC_REFERENCE_VDD4 ? v : v * adc_c_.gain / 100. / .6; r = r < 0 ? 0 : r > 1 ? 1 : r; *adc_to_ = (int16_t)(r * 16383); } }
static inline void nrf_saadc_resolution_set(int s, int r) { (void)s; (void)r; }
static inline void nrf_saadc_oversample_set(int s, int r) { (void)s; (void)r; }
static inline void nrf_saadc_enable(int s) { (void)s; }
static inline void nrf_saadc_disable(int s) { (void)s; }
/* system */
typedef int atomic_t, atomic_val_t;
static inline int atomic_get(const atomic_t *a) { return *a; }
static inline int atomic_set(atomic_t *a, int v) { int o = *a; *a = v; return o; }
static inline int atomic_cas(atomic_t *a, int o, int n) { if (*a != o) return 0; *a = n; return 1; }
struct k_mutex { int held; }; struct k_sem { int n; }; struct k_timer { void (*f)(struct k_timer *); }; struct k_thread { int x; };
struct k_msgq { size_t size; int in, out, max; char *b; };
typedef int k_timeout_t;
#define K_NO_WAIT 0
#define K_FOREVER -1
#define K_MSEC(x) (x)
#define K_FP_REGS 0
#define CONFIG_MAIN_THREAD_PRIORITY 0
#define K_MSGQ_DEFINE(n, s, m, a) static char n##_b[(s) * (m)]; static struct k_msgq n = {(s), 0, 0, (m), n##_b}
static inline int k_msgq_put(struct k_msgq *q, const void *d, int t) { (void)t; if (q->in - q->out >= q->max) return -1; memcpy(q->b + q->size * (size_t)(q->in++ % q->max), d, q->size); return 0; }
static inline int k_msgq_get(struct k_msgq *q, void *d, int t) { (void)t; if (q->in == q->out) return -1; memcpy(d, q->b + q->size * (size_t)(q->out++ % q->max), q->size); return 0; }
static inline void k_msgq_purge(struct k_msgq *q) { q->in = q->out = 0; }
#define K_SEM_DEFINE(n, a, b) struct k_sem n = {a}
static inline void k_sem_give(struct k_sem *s) { s->n = 1; }
static inline int k_sem_take(struct k_sem *s, int t) { (void)t; world_wait(); s->n = 0; return 0; }
#define K_TIMER_DEFINE(n, a, b) struct k_timer n = {a}
static inline void k_timer_start(struct k_timer *t, int a, int b) { (void)t; (void)a; (void)b; }
static inline void k_usleep(int u) { world_us(u); }
static inline void k_busy_wait(int u) { world_us(u); }
static inline uint32_t k_uptime_get_32(void) { return world_ms(); }
#define K_THREAD_STACK_DEFINE(n, s) char n[8]
#define K_THREAD_STACK_SIZEOF(n) 8
static void (*thread_f)(void *, void *, void *);
static inline void k_thread_create(struct k_thread *t, char *s, int n, void (*f)(void *, void *, void *), void *a, void *b, void *c, int p, int o, int w) { (void)t; (void)s; (void)n; (void)a; (void)b; (void)c; (void)p; (void)o; (void)w; thread_f = f; }
static inline void k_thread_name_set(struct k_thread *t, const char *n) { (void)t; (void)n; }
typedef ssize_t (*settings_read_cb)(void *arg, void *d, size_t n);
#define SETTINGS_STATIC_HANDLER_DEFINE(a, b, c, set, e, f) int (*const settings_##a)(const char *, size_t, settings_read_cb, void *) = set
int settings_save_one(const char *k, const void *d, size_t n);
#define LOG_MODULE_REGISTER(...) extern int nothing_
