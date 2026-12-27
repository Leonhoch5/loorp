/* loorp band: what the files of the app offer each other. Shape of these calls from LOOPØ (Apache-2.0) */
#pragma once
#include "lp0_core.h"
#include "lp0_health.h"
#include "lp0_raw.h"
#include <zephyr/kernel.h>
/* pulse light, skin temperature, cell and pack voltage: one thread, 25 times a second */
int afe_init(void);
int afe_light(bool on);
int afe_ppg(float *green); /* 0 = new sample, -EAGAIN = none, other = fault */
int afe_spo2(bool on);
int afe_red_ir(float v[2]);
bool afe_simulated(void);
int afe_temp(int16_t *c100);       /* skin side, last reading. -EAGAIN = none yet */
int afe_temp_set(int16_t c100);    /* the band is at this temperature right now: keep the difference */
uint16_t afe_cell_mv(void);
uint16_t afe_rect_mv(void);
/* motion */
int imu_init(void);
bool imu_take(float g[3]);
bool imu_double_tap(void);
/* charging, talk with the pack */
int power_init(void);
void power_talk(uint16_t rect_mv, uint16_t prog_mv, int16_t temp_c100); /* from the light thread, exactly 25 times a second */
bool power_charging(void);
bool power_full(void);
uint8_t power_percent(void); /* call about every 10 s */
bool power_low(void);        /* cell nearly empty: stop measuring */
/* motor and the two side lights */
int out_init(void);
int out_buzz(uint8_t effect);
void out_side(bool green, bool red);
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
