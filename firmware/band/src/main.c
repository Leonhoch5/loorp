/* loorp band, main loop. From LOOPØ by Het Bhavsar (Apache-2.0), changed for loorp's parts: no ECG, two side lights, a plain motor,
 * the cell's level from its voltage, light front end and charging in their own thread. */
#include "app.h"
#include <math.h>
#include <zephyr/app_version.h>
#include <zephyr/device.h>
#include <zephyr/drivers/flash.h>
#include <zephyr/drivers/watchdog.h>
#include <zephyr/bluetooth/bluetooth.h>
#include <zephyr/logging/log.h>
#include <zephyr/sys/reboot.h>
#include <soc.h>
LOG_MODULE_REGISTER(loorp, LOG_LEVEL_INF);
#define DEV(a) DEVICE_DT_GET(DT_ALIAS(a))
static const struct device *const nor = DEV(log_flash), *const wdt = DEV(watchdog0);
static int f_read(uint32_t a, void *b, size_t n) {
    return flash_read(nor, a, b, n);
}
static int f_write(uint32_t a, const void *b, size_t n) {
    return flash_write(nor, a, b, n);
}
static int f_erase(uint32_t a) {
    return flash_erase(nor, a, 4096);
}
static const lp0_flash_t flash = {f_read, f_write, f_erase, 2u << 20, 4096}; /* 70 days of minutes. The raw log has the rest of the chip */
static lp0_ppg_t ppg;
static lp0_motion_t motion;
static move_t move;
static uint8_t doing; /* the latest guess of 5 s as MOVE_..., for the live view. 0 = none yet */
static lp0_minute_t minute; /* average pulse for the log */
static lp0_clean_t clean;
static lp0_hrv_t hrv;
static lp0_sleep_t rest;
static lp0_spo2_t oxygen;
static lp0_log_t logbook;
static lp0_safety_t safety;
static lp0_worn_t worn;
static bool afe_ok;
static lp0_dev_t band;
static lp0_raw_t *raw; /* NULL = no raw log */
static K_MUTEX_DEFINE(lock);
static uint32_t t0; /* unix time at boot */
static uint32_t clock_s(void) { /* 64 bits: the short counter starts again after 49.7 days */
    return t0 + (uint32_t)(k_uptime_get() / 1000);
}
/* LOOPØ has four lights, loorp a green and a red one in its side. The mode decides the colour, the pattern stays the same */
static uint8_t bar_app[4], bar_mode;
static uint32_t bar_t0, bar_app_until, bar_show_until, bar_ready_until, bar_low_at;
static bool bar_app_on, bar_show_on, bar_ready_on;
static void bar_put(const uint8_t v[4], uint8_t mode, uint8_t pct, uint32_t ms) {
    bool any = v[0] > 25 || v[1] > 25 || v[2] > 25 || v[3] > 25, low = mode == LP0_BAR_LOW || (pct && pct < 20);
    if (mode == LP0_BAR_BATTERY) /* one blink for every quarter */
        any = ms % 500 < 200 && ms / 500 < (pct + 24u) / 25u;
    out_side(any && !low, any && low);
}
static bool running(bool *on, uint32_t until, uint32_t now) {
    return *on = *on && (int32_t)(now - until) < 0;
}
static void bar_tick(uint32_t now, uint8_t pct) {
    static bool was_charging;
    uint8_t v[4] = {0}, m = LP0_BAR_OFF;
    if (was_charging && !safety.charging) { /* off the charger: all four, then the battery */
        bar_ready_on = bar_show_on = true;
        bar_ready_until = now + 2000;
        bar_show_until = now + 5000;
    }
    was_charging = safety.charging;
    if (running(&bar_app_on, bar_app_until, now)) {
        bar_put(bar_app, LP0_BAR_OFF, 100, 0);
        return;
    }
    if (ble_pairing()) {
        m = LP0_BAR_PAIR;
    } else if (safety.charging) {
        m = LP0_BAR_CHARGING;
    } else if (running(&bar_ready_on, bar_ready_until, now)) {
        m = LP0_BAR_READY;
    } else if (running(&bar_show_on, bar_show_until, now)) {
        m = LP0_BAR_BATTERY;
    } else if (pct && pct < 10) { /* 0 means the gauge has not answered */
        m = LP0_BAR_LOW;
        if (now - bar_low_at > 60000) {
            bar_low_at = bar_t0 = now;
        }
    }
    if (m != bar_mode) {
        bar_mode = m;
        bar_t0 = now;
    }
    lp0_bar(m, pct, now - bar_t0, v);
    bar_put(v, m, pct, now - bar_t0);
}
static int do_light(lp0_dev_t *d, const uint8_t level[4], uint16_t ms) {
    for (int i = 0; i < 4; i++) {
        bar_app[i] = level[i] * 100 / 255;
    }
    bar_app_on = true;
    bar_app_until = d->now_ms + MIN(ms, 5000);
    return 0;
}
static int do_battery(lp0_dev_t *d) {
    bar_show_on = true;
    bar_show_until = d->now_ms + 3000;
    return 0;
}
static int do_haptic(lp0_dev_t *d, uint8_t effect) {
    ARG_UNUSED(d);
    return out_buzz(effect);
}
/* The pulse light and its supply, on or resting. After a fault it stays off until the next start of the band. */
static void light_set(bool on, uint32_t now) {
    if (on == safety.led_on || safety.fault || !afe_ok) {
        return;
    }
    if (on) {
        lp0_ppg_init(&ppg);
        clean = (lp0_clean_t){0};
        safety.led_since = safety.last_frame = now;
    }
    int e = afe_light(on);
    if (e) {
        LOG_ERR("light %d: %d", on, e); /* no samples will come: the safety tick reports the fault */
    }
    safety.led_on = on;
}
static int do_spo2(lp0_dev_t *d, bool on) {
    if (on) {
        light_set(true, d->now_ms);
    }
    return afe_spo2(on);
}
static int do_temp(lp0_dev_t *d, int16_t c100) {
    ARG_UNUSED(d);
    int e = afe_temp_set(c100);
    if (!e)
        power_checked();
    return e;
}
static void do_time(lp0_dev_t *d, uint32_t u, int16_t tz) {
    ARG_UNUSED(d);
    ARG_UNUSED(tz);
    t0 = u - (uint32_t)(k_uptime_get() / 1000);
    keep.clock_ok = 1;
    if (raw) {
        lp0_raw_clock(raw, clock_s(), k_uptime_get_32());
    }
}
/* loorp: number and state of this band, for the app and for the first tests on the bench */
static int do_diag(lp0_dev_t *d, uint8_t *o) {
    const uint32_t id[2] = {NRF_FICR->DEVICEID[0], NRF_FICR->DEVICEID[1]};
    int16_t skin = INT16_MIN, cell = afe_cell_temp();
    afe_temp(&skin);
    uint16_t v[5] = {afe_cell_mv(), afe_head_mv(), (uint16_t)skin, (uint16_t)cell, (uint16_t)(hrv.noise > 0 ? lroundf(MIN(hrv.noise, 1.0f) * 1000) : 1000) /* 1000 = not known */};
    o[0] = 2; /* version of this layout. 2: byte 27 is CH_WHY_... of charge.h, byte 16 the contacts */
    memcpy(o + 1, id, 8);
    memcpy(o + 9, &keep.cause, 4);
    o[13] = (uint8_t)MIN(keep.restarts, 255u);
    memcpy(o + 14, v, 10);
    o[24] = afe_level();
    o[25] = (uint8_t)((imu_alive() ? 1 : 0) | (afe_ok && !d->safety->fault ? 2 : 0) | (d->log ? 4 : 0) | (raw && raw->state != LP0_RAW_DEAD ? 8 : 0) |
                      (cell != INT16_MIN ? 16 : 0) | (afe_temp_true() ? 32 : 0) | (power_heat() ? 64 : 0));
    o[26] = (uint8_t)hrv.good_pct;
    o[27] = power_why();
    o[28] = imu_alive() ? doing : 0;
    return LP0_DIAG_SIZE;
}
/* On the charger, four double taps within 10 s make the band forget its phone. Somebody has to have the band and its head for that */
static bool forget_tap(uint32_t now) {
    static uint32_t at[4];
    static uint8_t n;
    if (!safety.charging) {
        n = 0;
        return false;
    }
    if (n && now - at[0] > 10000) { /* start again with the ones that still count */
        uint8_t k = 0;
        for (uint8_t i = 0; i < n; i++) {
            if (now - at[i] <= 10000) {
                at[k++] = at[i];
            }
        }
        n = k;
    }
    at[n++] = now;
    if (n < 4) {
        return false;
    }
    n = 0;
    return true;
}
int main(void) {
    bool kept = keep_open();
    int e = power_init() | out_init();
    if (e) {
        LOG_ERR("power pins %d", e);
    }
    /* a hang longer than 4 s resets the chip. Its pins let go: LEDs, motor and fast charging stop */
    struct wdt_timeout_cfg w = {.window = {0, 4000}, .flags = WDT_FLAG_RESET_SOC};
    int ch = device_is_ready(wdt) ? wdt_install_timeout(wdt, &w) : -1;
    if (ch >= 0) {
        wdt_setup(wdt, 0);
    }
    lp0_ppg_init(&ppg);
    lp0_sleep_reset(&rest);
    imu_init();
    bool log_ok = device_is_ready(nor) && lp0_log_open(&logbook, &flash) == 0;
    raw = raw_init();
    afe_ok = afe_init() == 0;
    band = (lp0_dev_t){.send = ble_send,
                       .haptic = do_haptic,
                       .light = do_light,
                       .battery = do_battery,
                       .spo2 = do_spo2,
                       .temp_set = do_temp,
                       .diag = do_diag,
                       .set_time = do_time,
                       .room = ble_room,
                       .log = log_ok ? &logbook : NULL,
                       .raw = raw,
                       .safety = &safety};
    band.info.fw_major = APP_VERSION_MAJOR; /* the file VERSION, also signed into the update */
    band.info.fw_minor = APP_VERSION_MINOR;
    if (kept && keep.clock_ok) { /* a restart, not a new cell: go on where it was. About 1 s is lost each time */
        t0 = keep.unix_s + 1;
        band.alarm_at = keep.alarm_at;
        band.alarm_effect = keep.alarm_effect;
    }
    update_init(&band);
    e = ble_init(&band, &lock);
    LOG_INF("radio %d, log %d, raw log %d, front end %d%s", e, log_ok, raw != NULL, afe_ok,
            afe_simulated() ? " (simulated signals)" : "");
    if (afe_ok) {
        safety.led_on = true;
        safety.led_since = safety.last_frame = k_uptime_get_32();
    }
    uint32_t tick = 0, steps0 = 0;
    bool charging_was = false, oxygen_was = false;
    lp0_vitals_t v = {0};
    lp0_charge_t charge = {0};
    uint32_t temp_at = 0; /* last answer of the temperature sensor */
    bool temp_ok = false, minute_due = false;
    uint32_t fault_at = 0, rest_since = 0, conf_sum = 0;
    uint8_t tries = 0;
    for (int64_t next = k_uptime_get();; next += 1000 / LP0_PPG_HZ) {
        k_sleep(K_TIMEOUT_ABS_MS(next));
        k_mutex_lock(&lock, K_FOREVER);
        uint32_t now = k_uptime_get_32();
        band.now_ms = now;
        ble_tick();
        tick++;
        bool led_was = safety.led_on;
        lp0_safety_tick(&safety, now, power_charging());
        power_worn(ppg.conf > 0.45f && safety.led_on); /* a pulse: never charge on a wrist */
        if (led_was && !safety.led_on) {
            afe_light(false);
            LOG_ERR("front end stopped, LEDs off");
            fault_at = now;
        }
        if (safety.fault && tries < 5 && now - fault_at > 300000) { /* the band has no button: try again by itself, five times */
            tries++;
            safety.fault = false;
            light_set(true, now);
        }
        temp_ok = temp_ok && now - temp_at < 30000; /* three answers missed */
        if (!temp_ok) {
            v.temp_c100 = 0; /* not known: no old figure left standing, and slow charging */
        }
        band.unix_s = clock_s();
        if (tick % LP0_PPG_HZ == 0) {
            keep.unix_s = band.unix_s;
            keep.alarm_at = band.alarm_at;
            keep.alarm_effect = band.alarm_effect;
            keep_save();
        }
        if (raw) {
            lp0_raw_clock(raw, band.unix_s, now);
        }
        lp0_alarm_tick(&band);
        if (imu_double_tap()) {
            if (forget_tap(now)) {
                static const uint8_t all[4] = {255, 255, 255, 255};
                LOG_INF("paired phone forgotten: %d", ble_forget());
                do_light(&band, all, 2000);
                do_haptic(&band, 1);
            } else if (lp0_double_tap(&band)) {
                bar_show_on = true;
                bar_show_until = now + 5000;
            }
        }
        bool stuck = lp0_charge_stuck(&charge, now, safety.charging && !power_full(), v.battery_pct);
        bar_tick(now, v.battery_pct);
        static float g[3]; /* the last known one, if the sensor misses a turn */
        if (imu_take(g)) {
            lp0_motion_push(&motion, g[0], g[1], g[2]);
            int guess;
            if (move_push(&move, g[0], g[1], g[2], &guess)) {
                doing = (uint8_t)(guess + 1);
            }
            lp0_sleep_push(&rest, g, ppg.conf > 0.45f && safety.led_on);
            if (raw && !safety.charging && safety.led_on) { /* nothing worth keeping while it lies on a table */
                lp0_raw_acc(raw, now, g[0], g[1], g[2]);
            }
            if (band.stream & LP0_STREAM_MOTION) {
                int16_t q[3];
                for (int i = 0; i < 3; i++) {
                    q[i] = (int16_t)CLAMP(lroundf(g[i] * 4096), INT16_MIN, INT16_MAX);
                }
                lp0_motion_event_t m = {.uptime_ms = now, .x = q[0], .y = q[1], .z = q[2]};
                uint8_t b[LP0_MOTION_EVENT_SIZE];
                lp0_motion_event_pack(&m, b);
                lp0_event(&band, LP0_EVT_MOTION, b, sizeof b);
            }
        }
        light_set(lp0_worn_tick(&worn, now, g, safety.led_on && ppg.conf > 0.45f,
                                safety.charging || band.spo2_on || (band.stream & ~LP0_STREAM_MOTION)), now);
        if (safety.charging) {
            lp0_sleep_reset(&rest);
        }
        if (safety.charging || !safety.led_on) { /* no old number left standing */
            lp0_hrv_restart(&hrv);
            v.rmssd_ms = 0;
        }
        bool moving = motion.activity > LP0_MOVING || !imu_alive(); /* without the motion sensor nobody knows: count it as moving */
        float green = 0;
        bool fresh = false;
        int got = safety.led_on ? afe_ppg(&green) : -EIO;
        if (got < 0 && got != -EAGAIN) {
            lp0_hrv_restart(&hrv); /* samples were lost */
        }
        if (got >= 0) {
            safety.last_frame = now;
            fresh = lp0_ppg_push(&ppg, lp0_clean_push(&clean, green, g));
            /* beat times come from the light as measured: the motion filter would shift them */
            if (!safety.charging && lp0_hrv_push(&hrv, green, got == 0 && !moving && !clean.on, ppg.conf > 0.45f ? ppg.hr : 0)) {
                v.rmssd_ms = (uint16_t)lroundf(hrv.rmssd);
                if (band.stream & LP0_STREAM_VITALS) {
                    lp0_hrv_event_t q = {.time = band.unix_s,
                                   .hr_x10 = (uint16_t)(hrv.hr * 10),
                                   .rmssd_x10 = (uint16_t)(hrv.rmssd * 10),
                                   .sdnn_x10 = (uint16_t)(hrv.sdnn * 10),
                                   .pnn50 = (uint8_t)hrv.pnn50,
                                   .beats = hrv.beats,
                                   .good_pct = hrv.good_pct};
                    uint8_t b[LP0_HRV_EVENT_SIZE];
                    lp0_hrv_event_pack(&q, b);
                    lp0_event(&band, LP0_EVT_HRV, b, sizeof b);
                }
            }
            if (raw && !safety.charging && got == 0) {
                lp0_raw_ppg(raw, now, (uint32_t)green);
            }
            if (band.stream & LP0_STREAM_PPG) {
                uint32_t q[2] = {now, (uint32_t)green};
                lp0_event(&band, LP0_EVT_PPG, (uint8_t *)q, 8);
            }
        }
        float tri[3] = {green};
        bool all3 = got == 0 && band.spo2_on && afe_red_ir(tri + 1) == 0;
        if (all3 && raw && !safety.charging) { /* kept as measured: a study needs these, not our estimate */
            lp0_raw_red_ir(raw, now, (uint32_t)tri[1], (uint32_t)tri[2]);
        }
        lp0_spo2_tick(&band, &oxygen, all3 ? tri : NULL, !moving && !clean.on, ppg.conf);
        if (tick % (10 * LP0_PPG_HZ) == 1) {
            int16_t c;
            if (afe_temp(&c) == 0) {
                v.temp_c100 = c;
                temp_at = now;
                temp_ok = true;
            }
            v.battery_pct = power_percent();
            power_keep();
            /* 30 minutes on a table: cell and skin side have the temperature of the room, so the sensor on the cell could calibrate the diode, once. On the board of
             * prototype 3.1 that sensor only lives on the charging head, so this never happens there and the owner calibrates by hand, in the app */
            if (safety.charging || ppg.conf > 0.45f || now - worn.moved < 60000)
                rest_since = now;
            if (!afe_temp_true() && now - rest_since > 1800000 && afe_cell_temp() != INT16_MIN)
                afe_temp_set(afe_cell_temp());
            if (power_low()) { /* save the cell: everything off until the head is on. A start costs less than staying awake */
                LOG_WRN("cell empty");
                if (raw) {
                    lp0_raw_flush(raw);
                }
                afe_light(false);
                out_side(false, false);
                bt_disable();
                while (!power_charging()) {
                    k_sleep(K_SECONDS(2));
                    keep.unix_s = clock_s(); /* this can take days, and the clock must be right afterwards */
                    keep_save();
                    if (ch >= 0) {
                        wdt_feed(wdt, ch);
                    }
                }
                sys_reboot(SYS_REBOOT_COLD);
            }
        }
        if (!safety.led_on) { /* resting or broken: the phone and the log still need the time, battery and flags */
            ppg.conf = 0;
            fresh = tick % LP0_PPG_HZ == 0;
        }
        if (fresh) {
            v.time = band.unix_s;
            v.hr_x10 = ppg.conf > 0.45f ? (uint16_t)(ppg.hr * 10) : 0;
            lp0_minute_push(&minute, v.hr_x10);
            v.steps = motion.steps;
            v.confidence = (uint8_t)(ppg.conf * 100);
            conf_sum += v.hr_x10 ? v.confidence : 0;
            v.flags = (safety.charging ? LP0_FLAG_CHARGING : 0) | (v.hr_x10 ? LP0_FLAG_WORN : 0) |
                      (moving ? LP0_FLAG_MOVING : 0) | (afe_simulated() ? LP0_FLAG_SIMULATED : 0) |
                      (safety.fault || !afe_ok || (!imu_alive() && now > 5000) ? LP0_FLAG_SENSOR_FAULT : 0) | (stuck ? LP0_FLAG_NOT_CHARGING : 0) |
                      (rest.asleep && !safety.charging ? LP0_FLAG_ASLEEP : 0) | (keep.clock_ok ? 0 : LP0_FLAG_NO_CLOCK);
            band.info.flags = v.flags;
            band.info.battery_pct = v.battery_pct;
            band.info.uptime_s = (uint32_t)(k_uptime_get() / 1000);
            if (band.stream & LP0_STREAM_VITALS) {
                uint8_t b[LP0_VITALS_SIZE];
                lp0_vitals_pack(&v, b);
                lp0_event(&band, LP0_EVT_VITALS, b, sizeof b);
            }
            ble_standard(v.hr_x10 / 10, v.battery_pct);
        }
        minute_due = log_ok && (minute_due || tick % (60 * LP0_PPG_HZ) == 0);
        if (minute_due) {
            minute_due = false;
            uint16_t hr = lp0_minute_take(&minute);
            lp0_log_record_t r = {.time = v.time,
                                  .hr_x10 = hr,
                                  .rmssd_ms = v.rmssd_ms,
                                  .temp_c100 = v.temp_c100,
                                  .steps = move_minute(&move, motion.steps - steps0, imu_alive()), /* with the kind of movement in the upper bits */
                                  .confidence = (uint8_t)MIN(conf_sum / 60, 100u), /* seconds without a pulse count as 0 */
                                  .flags = (uint8_t)((v.flags & ~LP0_FLAG_WORN) | (hr ? LP0_FLAG_WORN : 0))};
            steps0 = motion.steps;
            conf_sum = 0;
            if (lp0_log_add(&logbook, &r)) {
                LOG_WRN("log write failed");
            }
        }
        static bool flush_due; /* put on the head: save what is left */
        flush_due = safety.charging && (flush_due || !charging_was);
        if (raw) {
            flush_due = flush_due || (oxygen_was && !band.spo2_on);
            if (flush_due) {
                lp0_raw_flush(raw);
                flush_due = false;
            }
            lp0_raw_tick(raw);
            lp0_raw_pump(&band, 4);
        }
        oxygen_was = band.spo2_on;
        charging_was = safety.charging;
        if (log_ok) {
            lp0_log_tick(&logbook);
        }
        lp0_log_pump(&band, 8); /* as many as ble_room lets through: a day of minutes in about 7 s */
        update_tick(now, ble_paired());
        if (ch >= 0 && (int32_t)(now - afe_alive_at()) < 3000) { /* the light thread also keeps the charger alive. Signed: it can have run after `now` was read */
            wdt_feed(wdt, ch);
        }
        k_mutex_unlock(&lock);
    }
    return 0;
}
