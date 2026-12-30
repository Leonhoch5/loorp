/* The movement recogniser on made-up signals, the storing, and what goes to the phone. Real recordings: tests/move */
#include "../core/loorp_move.h"
#include "../core/lp0_core.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
static int bad;
#define OK(c, t) (printf("%s %s\n", (c) ? "ok " : "BAD", t), bad += !(c))
static float noise(void) {
    static uint32_t s = 7;
    s = s * 1664525u + 1013904223u;
    return (float)(s >> 16) / 32768.0f - 1;
}
/* one minute: f steps a second, a: up and down in g, s: swing of the arm at half the pace, n: noise in g */
static uint16_t minute(move_t *m, float f, float a, float s, float n, float turn, bool alive) {
    int k;
    for (int i = 0; i < 1500; i++) {
        float t = (float)i / 25, w = 6.2832f * f * t, b = turn * sinf(6.2832f * t / 2.8f);
        move_push(m, sinf(b) + s * sinf(w / 2) + n * noise(), 0.3f * s * cosf(w / 2) + n * noise(), cosf(b) + 0.8f * turn * sinf(6.2832f * t / 2.8f) + a * sinf(w) + 0.3f * a * sinf(2 * w) + n * noise(), &k);
    }
    return move_minute(m, 120, alive);
}
static uint8_t flash_mem[8192];
static int rd(uint32_t a, void *b, size_t n) { return memcpy(b, flash_mem + a, n), 0; }
static int wr(uint32_t a, const void *b, size_t n) { return memcpy(flash_mem + a, b, n), 0; }
static int er(uint32_t a) { return memset(flash_mem + a, 255, 4096), 0; }
static uint16_t seen;
static uint8_t status;
static void out(lp0_dev_t *d, const uint8_t *f, size_t n) {
    (void)d, (void)n;
    if (f[0] == LP0_EVT_LOG_RECORD)
        seen = (uint16_t)(f[3 + 14] | f[3 + 15] << 8);
    if (f[0] == (LP0_CMD_LOG_MOVE | LP0_REPLY))
        status = f[3];
}
int main(void) {
    static move_t m;
    uint16_t v = minute(&m, 0, 0, 0, 0.004f, 0, true);
    OK((v >> 9 & 7) == MOVE_STILL && v >> 12 <= 2, "arm on the table: still, no strength");
    v = minute(&m, 1.85f, 0.25f, 0.22f, 0.02f, 0, true);
    OK((v >> 9 & 7) == MOVE_WALK, "1.85 steps a second: walking");
    v = minute(&m, 2.7f, 1.6f, 1.0f, 0.1f, 0, true);
    OK((v >> 9 & 7) == MOVE_RUN && v >> 12 >= 12, "2.7 steps a second, hard: running, strong");
    v = minute(&m, 0, 0, 0, 0.01f, 0.25f, true);
    OK((v >> 9 & 7) == MOVE_LIFT, "a push and a turn every 2.8 s: repetitions");
    v = minute(&m, 2.7f, 1.6f, 1.0f, 0.1f, 0, false);
    OK((v >> 9 & 7) == MOVE_UNKNOWN && v >> 12 == 0, "motion sensor dead: unknown, not guessed");
    OK(MOVE_STEPS(v) == 120 && MOVE_STEPS(move_minute(&m, 9999, true)) == 511, "steps stay readable, more than 511 are cut");
    OK((move_minute(&m, 0, true) >> 9 & 7) == MOVE_UNKNOWN, "an empty minute is unknown");
    /* what the phone gets */
    static const lp0_flash_t f = {rd, wr, er, 8192, 4096};
    static lp0_log_t l;
    static lp0_dev_t d;
    memset(flash_mem, 255, sizeof flash_mem);
    lp0_log_open(&l, &f);
    lp0_log_record_t r = {.time = 1800000000, .hr_x10 = 1500, .steps = (uint16_t)(160 | MOVE_RUN << 9 | 13 << 12)};
    lp0_log_add(&l, &r);
    d.send = out;
    d.log = &l;
    uint8_t q[16], p[8] = {0, 0, 0, 0, 1, 0, 0, 0}, one = 1, two = 2;
    lp0_receive(&d, q, lp0_frame(q, LP0_CMD_LOG_READ, 1, p, 8));
    while (lp0_log_pump(&d, 4)) {}
    OK(seen == 160, "an app that does not ask gets plain steps");
    lp0_receive(&d, q, lp0_frame(q, LP0_CMD_LOG_MOVE, 2, &one, 1));
    OK(status == LP0_ST_OK, "command 66 is known");
    lp0_receive(&d, q, lp0_frame(q, LP0_CMD_LOG_READ, 3, p, 8));
    while (lp0_log_pump(&d, 4)) {}
    OK(seen == r.steps, "after command 66 the kind comes along");
    lp0_receive(&d, q, lp0_frame(q, LP0_CMD_LOG_MOVE, 4, &two, 1));
    OK(status == LP0_ST_BAD_ARGUMENT, "a wrong argument is refused");
    puts(bad ? "test_move: BAD" : "test_move: all good");
    return bad != 0;
}
