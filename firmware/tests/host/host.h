/* Stand-ins for the Zephyr and Nordic calls in band/src/main.c and keep.c, so that the band's real main loop runs on a computer.
 * Idea and names from LOOPØ's tests (Het Bhavsar, Apache-2.0). Time passes in k_sleep, and where test_main.c says so. */
#pragma once
#include <errno.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#define ARG_UNUSED(x) (void)(x)
#define ARRAY_SIZE(a) (sizeof(a) / sizeof((a)[0]))
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#define CLAMP(v, a, b) ((v) < (a) ? (a) : (v) > (b) ? (b) : (v))
#define APP_VERSION_MAJOR 0
#define APP_VERSION_MINOR 2
#define __noinit
struct device { int id; };
extern const struct device dev_flash, dev_wdt;
#define DT_ALIAS(a) DEV_##a
#define DEV_log_flash (&dev_flash)
#define DEV_watchdog0 (&dev_wdt)
#define DEVICE_DT_GET(n) (n)
bool device_is_ready(const struct device *d);
struct k_mutex { int held; };
#define K_MUTEX_DEFINE(m) struct k_mutex m
typedef struct { int64_t ms; bool abs; } k_timeout_t;
#define K_FOREVER ((k_timeout_t){-1, false})
#define K_TIMEOUT_ABS_MS(t) ((k_timeout_t){(t), true})
#define K_SECONDS(s) ((k_timeout_t){(s) * 1000, false})
int k_mutex_lock(struct k_mutex *m, k_timeout_t t);
int k_mutex_unlock(struct k_mutex *m);
int32_t k_sleep(k_timeout_t t);
int64_t k_uptime_get(void);
uint32_t k_uptime_get_32(void);
int flash_read(const struct device *d, long a, void *b, size_t n);
int flash_write(const struct device *d, long a, const void *b, size_t n);
int flash_erase(const struct device *d, long a, size_t n);
struct wdt_timeout_cfg { struct { uint32_t min, max; } window; void *callback; uint8_t flags; };
#define WDT_FLAG_RESET_SOC 1
int wdt_install_timeout(const struct device *d, const struct wdt_timeout_cfg *c);
int wdt_setup(const struct device *d, uint8_t o);
int wdt_feed(const struct device *d, int ch);
int bt_disable(void);
#define SYS_REBOOT_COLD 1
void sys_reboot(int how);
typedef struct { uint32_t RESETREAS; } NRF_POWER_Type;
typedef struct { uint32_t DEVICEID[2]; } NRF_FICR_Type;
extern NRF_POWER_Type *NRF_POWER;
extern NRF_FICR_Type *NRF_FICR;
#define LOG_MODULE_REGISTER(...) extern int nothing_
#define LOG_LEVEL_INF 3
#define LOG_ERR(...) (void)0
#define LOG_WRN(...) (void)0
#define LOG_INF(...) (void)0
