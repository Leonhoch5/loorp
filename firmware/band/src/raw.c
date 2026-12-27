/* The raw log lives on the last 14 MB of the flash chip, in pages of 4 KB */
#include "app.h"
#include <zephyr/device.h>
#include <zephyr/drivers/flash.h>
#define BASE (2u << 20)
static const struct device *const nor = DEVICE_DT_GET(DT_ALIAS(log_flash));
static int n_read(void *c, uint32_t p, uint16_t col, void *b, size_t n) {
    ARG_UNUSED(c);
    return flash_read(nor, BASE + p * LP0_RAW_BYTES + col, b, n);
}
static int n_program(void *c, uint32_t p, const void *b, size_t n) {
    ARG_UNUSED(c);
    return flash_write(nor, BASE + p * LP0_RAW_BYTES, b, n);
}
static int n_erase(void *c, uint32_t b) {
    ARG_UNUSED(c);
    return flash_erase(nor, BASE + b * LP0_RAW_PAGES * LP0_RAW_BYTES, LP0_RAW_PAGES * LP0_RAW_BYTES);
}
static int n_bad(void *c, uint32_t b) {
    ARG_UNUSED(c);
    ARG_UNUSED(b);
    return 0; /* NOR flash has no bad blocks from the factory */
}
static const lp0_nand_t chip = {NULL, n_read, n_program, n_erase, n_bad, n_bad};
static lp0_raw_t raw;
lp0_raw_t *raw_init(void) {
    if (!device_is_ready(nor))
        return NULL;
    lp0_raw_open(&raw, &chip);
    return &raw;
}
