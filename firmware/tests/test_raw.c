/* the raw log on a made-up W25Q128: fill it more than once round, restart at random, read everything back */
#include "../core/lp0_raw.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define SZ (LP0_RAW_BLOCKS * LP0_RAW_PAGES * LP0_RAW_BYTES)
static uint8_t *chip; static int erases[LP0_RAW_BLOCKS], bad;
static int rd(void *c, uint32_t p, uint16_t o, void *b, size_t n) { (void)c; if ((size_t)p * LP0_RAW_BYTES + o + n > SZ) { bad++; return -1; } memcpy(b, chip + (size_t)p * LP0_RAW_BYTES + o, n); return 0; }
static int pg(void *c, uint32_t p, const void *b, size_t n) { (void)c; const uint8_t *s = b; for (size_t i = 0; i < n; i++) { uint8_t *d = chip + (size_t)p * LP0_RAW_BYTES + i; if (*d != 0xFF) bad++; *d &= s[i]; } return 0; }
static int er(void *c, uint32_t b) { (void)c; memset(chip + (size_t)b * LP0_RAW_PAGES * LP0_RAW_BYTES, 0xFF, LP0_RAW_PAGES * LP0_RAW_BYTES); erases[b]++; return 0; }
static int no(void *c, uint32_t b) { (void)c; (void)b; return 0; }
int main(void) {
    static lp0_raw_t r; static const lp0_nand_t f = {0, rd, pg, er, no, no}; chip = malloc(SZ); memset(chip, 0xFF, SZ); lp0_raw_open(&r, &f); srand(4);
    uint32_t now = 0; int restarts = 0; const uint32_t H = 30;
    for (uint32_t i = 0; i < H * 3600 * 25; i++) { now += 40; lp0_raw_tick(&r); lp0_raw_clock(&r, 1800000000u + now / 1000, now); lp0_raw_ppg(&r, now, i); lp0_raw_acc(&r, now, .1f, .2f, .97f);
        if (rand() % 700000 == 0) { restarts++; lp0_raw_open(&r, &f); for (int k = 0; k < 200; k++) lp0_raw_tick(&r); } }
    lp0_raw_flush(&r); uint32_t a = lp0_raw_first(&r), n = 0, miss = 0; uint8_t b[LP0_RAW_BYTES]; uint32_t t_first = 0, t_last = 0, prev = 0;
    for (uint32_t s = a; s < r.next; s++) { int l = lp0_raw_length(&r, s); if (l < 0 || lp0_raw_get(&r, s, 0, b, (size_t)l)) { miss++; continue; } uint32_t t; memcpy(&t, b + 8, 4); if (!n) t_first = t; if (n && t < prev) bad++; prev = t_last = t; n++; }
    int mx = 0; for (int i = 0; i < LP0_RAW_BLOCKS; i++) mx = erases[i] > mx ? erases[i] : mx;
    printf("raw log: %u pages back, %u missing, %d restarts, holds %.1f hours, a block is erased %d times in %u h, faults %d\n", n, miss, restarts, (t_last - t_first) / 3600.0, mx, H, bad);
    return bad || miss > 1 || n < 3000; }
