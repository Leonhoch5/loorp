/* Clock and alarm in memory that a restart does not clear: watchdog, firmware update or an empty cell that comes back in time.
 * When the cell was really gone the content is rubbish, and the checksum says so. */
#include "app.h"
#include <hal/nrf_power.h>
#include <zephyr/linker/section_tags.h>
#define MAGIC 0x6C6F7270u
__noinit keep_t keep;
bool keep_open(void) {
    uint32_t cause = NRF_POWER->RESETREAS;
    NRF_POWER->RESETREAS = cause; /* writing the ones clears them */
    bool ok = keep.magic == MAGIC && keep.crc == lp0_crc16((const uint8_t *)&keep, offsetof(keep_t, crc));
    if (!ok)
        keep = (keep_t){.magic = MAGIC};
    keep.restarts += ok;
    keep.cause = cause;
    keep_save();
    return ok;
}
void keep_save(void) { keep.crc = lp0_crc16((const uint8_t *)&keep, offsetof(keep_t, crc)); }
