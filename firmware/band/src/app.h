/* loorp band: what the files of the app offer each other. Shape of these calls from LOOPØ (Apache-2.0) */
#pragma once
#include "lp0_core.h"
#include "lp0_health.h"
#include "lp0_raw.h"
#include "loorp_move.h"
#include <zephyr/kernel.h>
/* pulse light, skin temperature, cell and contact voltage: one thread, 25 times a second */
int afe_init(void);
int afe_light(bool on);
int afe_ppg(float *green); /* 0 = new sample, 1 = the light was being adjusted: old value, right time; -EAGAIN = none, other = samples lost */
uint32_t afe_alive_at(void); /* when the light thread last ran, ms */
uint8_t afe_level(void);     /* green light, 1 to 7 */
int afe_spo2(bool on);
int afe_red_ir(float v[2]);
bool afe_simulated(void);
int afe_temp(int16_t *c100);       /* skin side, last reading. -EAGAIN = none yet */
int afe_temp_set(int16_t c100);    /* the band is at this temperature right now: keep the difference */
bool afe_temp_true(void);          /* the skin side is calibrated */
int16_t afe_cell_temp(void);       /* on the cell, degrees x 100. INT16_MIN = not known: the sensor only lives while the band is on its head */
uint16_t afe_cell_mv(void);
uint16_t afe_head_mv(void);
/* motion */
int imu_init(void);
bool imu_take(float g[3]);
bool imu_alive(void);
bool imu_double_tap(void);
/* charging */
int power_init(void);
void power_sense(uint16_t vin_mv, uint16_t ts_mv, int16_t bead_c100, int16_t skin_c100); /* from the light thread, exactly 25 times a second */
void power_worn(bool on);     /* a pulse is seen: never charge on a wrist */
bool power_charging(void);
bool power_full(void);
bool power_heat(void);       /* charging stopped because of the temperature */
uint8_t power_why(void);     /* why the last charge was refused, CH_WHY_... in charge.h */
void power_keep(void);        /* main loop, every 10 s */
void power_checked(void);     /* the owner has looked at the band: a stored fault may be released */
uint8_t power_percent(void); /* call about every 10 s */
bool power_low(void);        /* cell nearly empty: stop measuring */
/* motor and the two side lights */
int out_init(void);
int out_buzz(uint8_t effect);
void out_side(bool green, bool red);
/* what must survive a restart: clock and alarm */
typedef struct {
    uint32_t magic, unix_s, alarm_at, restarts, cause;
    uint8_t alarm_effect, clock_ok;
    uint16_t crc;
} keep_t;
extern keep_t keep;
bool keep_open(void); /* true = its content is good */
void keep_save(void);
/* raw signals */
lp0_raw_t *raw_init(void);
/* firmware update over the radio */
void update_init(lp0_dev_t *dev);
void update_tick(uint32_t now_ms, bool phone);
/* radio */
int ble_init(lp0_dev_t *dev, struct k_mutex *lock);
void ble_tick(void);
bool ble_forget(void);
bool ble_room(lp0_dev_t *d);
void ble_send(lp0_dev_t *d, const uint8_t *frame, size_t n);
bool ble_pairing(void);
bool ble_paired(void);
void ble_standard(uint16_t bpm, uint8_t battery);
