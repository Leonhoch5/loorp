/* MMA8452Q on I2C: 50 readings a second, the newest one fetched every 40 ms. The bus has no resistors of its own: the processor's
 * built-in pull-ups do for 10 mm of track at 250 kHz. Register numbers from NXP's datasheet, revision 8.1. */
#include "app.h"
#include <zephyr/drivers/i2c.h>
#include <zephyr/logging/log.h>
LOG_MODULE_REGISTER(imu, LOG_LEVEL_INF);
#define ADDR 0x1C /* pin SA0 on ground */
static const struct device *const bus = DEVICE_DT_GET(DT_NODELABEL(i2c0));
static bool ok;
static uint32_t last_at, tried_at; /* last fresh reading; last attempt to start the chip */
static uint8_t errors;
int imu_init(void) {
    uint8_t id = 0;
    tried_at = k_uptime_get_32();
    k_msleep(10);
    if (!device_is_ready(bus) || i2c_reg_read_byte(bus, ADDR, 0x0D, &id) || id != 0x2A) {
        LOG_ERR("motion sensor not answering, id %02x", id);
        return -ENODEV;
    }
    i2c_reg_write_byte(bus, ADDR, 0x2B, 0x40); /* restart. The chip may drop the last bit of this one, so no check */
    k_msleep(10);
    static const uint8_t set[][2] = {
        {0x0E, 0x01}, /* 4 g */
        {0x21, 0x60}, /* double tap across the band, kept until read */
        {0x25, 20},   /* 1.25 g. Tune on a real band */
        {0x26, 12},   /* a tap is shorter than 60 ms */
        {0x27, 8},    /* then 80 ms of rest */
        {0x28, 40},   /* the second within 400 ms */
        {0x2A, 0x25}, /* 50 Hz, low noise, go */
    };
    tried_at = k_uptime_get_32();
    errors = 0;
    int e = 0;
    for (size_t i = 0; i < ARRAY_SIZE(set); i++)
        e |= i2c_reg_write_byte(bus, ADDR, set[i][0], set[i][1]);
    ok = !e;
    return e;
}
/* true while the chip delivers. Without it nobody knows whether the arm is still */
bool imu_alive(void) { return ok && k_uptime_get_32() - last_at < 500; }
bool imu_take(float g[3]) {
    uint8_t b[7];
    uint32_t now = k_uptime_get_32();
    if (!ok) {
        if (now - tried_at > 30000) /* a bad contact can come back */
            imu_init();
        return false;
    }
    if (i2c_burst_read(bus, ADDR, 0x00, b, sizeof b)) {
        if (++errors >= 5) {
            ok = false; /* do not wait for a dead bus 25 times a second */
            i2c_recover_bus(bus);
            LOG_ERR("motion sensor lost");
        }
        return false;
    }
    errors = 0;
    if (!(b[0] & 0x08)) /* nothing new */
        return false;
    for (int a = 0; a < 3; a++)
        g[a] = (int16_t)(b[1 + a * 2] << 8 | b[2 + a * 2]) / 8192.0f; /* 1/512 g in the upper 12 of 16 bits */
    last_at = now;
    return true;
}
bool imu_double_tap(void) { /* the chip keeps a tap until it is read, so 5 times a second is enough */
    static uint8_t turn;
    uint8_t v;
    return ok && ++turn % 5 == 0 && !i2c_reg_read_byte(bus, ADDR, 0x22, &v) && (v & 0x88) == 0x88; /* a tap, and a double one */
}
