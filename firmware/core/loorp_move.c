#include "loorp_move.h"
#include "loorp_move_trees.h"
#include <math.h>
#include <string.h>
#define G 4096.0f
/* Highest peak of the autocorrelation between two shifts, 0 .. 1. v: rows of `w` numbers, already without their mean */
static float periodic(const float *v, int n, int w, int lo, int hi, int *at) {
    float e = 0, r[56], best = 0;
    for (int i = 0; i < n * w; i++)
        e += v[i] * v[i];
    *at = 0;
    if (e < 1e-9f)
        return 0;
    for (int k = lo - 1; k <= hi + 1; k++) {
        float s = 0;
        for (int i = 0; i < (n - k) * w; i++)
            s += v[i] * v[i + k * w];
        r[k - lo + 1] = s / e * (float)n / (float)(n - k);
    }
    for (int i = 1; i <= hi - lo + 1; i++)
        if (r[i] >= r[i - 1] && r[i] >= r[i + 1] && r[i] > best) {
            best = r[i];
            *at = lo - 1 + i;
        }
    return best > 1 ? 1 : best;
}
static float angle(const float a[3], const float b[3]) {
    float la = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) + 1e-6f, lb = sqrtf(b[0] * b[0] + b[1] * b[1] + b[2] * b[2]) + 1e-6f;
    float c = (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / (la * lb);
    return acosf(c > 1 ? 1 : c < -1 ? -1 : c) * 57.29578f;
}
void move_features(move_t *m, float f[MOVE_FEATURES]) {
    static float d[MOVE_N][3], q[MOVE_N], s[MOVE_SLOW][3]; /* one band, one thread: not on the stack */
    float g[3] = {0}, var = 0, mean = 0, mv = 0, peak = 0, rough = 0, in = 0;
    int l1, l2, l3;
    for (int i = 0; i < MOVE_N; i++)
        for (int k = 0; k < 3; k++)
            g[k] += m->a[i][k] / G / MOVE_N;
    for (int i = 0; i < MOVE_N; i++) {
        float t = 0;
        for (int k = 0; k < 3; k++) {
            float v = m->a[i][k] / G;
            d[i][k] = v - g[k];
            var += d[i][k] * d[i][k];
            t += v * v;
        }
        q[i] = sqrtf(t);
        mean += q[i] / MOVE_N;
    }
    for (int i = 0; i < MOVE_N; i++) {
        q[i] -= mean;
        mv += q[i] * q[i];
        peak = fabsf(q[i]) > peak ? fabsf(q[i]) : peak;
        if (i > 1)
            for (int k = 0; k < 3; k++)
                rough += (d[i][k] - d[i - 2][k]) * (d[i][k] - d[i - 2][k]);
    }
    f[0] = sqrtf(var / MOVE_N);
    f[1] = sqrtf(mv / MOVE_N);
    f[2] = sqrtf(rough / (MOVE_N - 2)) / (f[0] > 1e-3f ? f[0] : 1e-3f);
    f[3] = periodic(q, MOVE_N, 1, 6, 20, &l1);
    f[4] = (float)l1;
    f[5] = periodic(&d[0][0], MOVE_N, 3, 15, 50, &l2);
    f[6] = (float)l2;
    /* repetitions: 1.2 to 5 s, seen over 10 s */
    float c[3] = {0};
    int n = m->slows;
    for (int i = 0; i < n; i++)
        for (int k = 0; k < 3; k++)
            c[k] += m->slow[i][k] / (float)n;
    for (int i = 0; i < n; i++)
        for (int k = 0; k < 3; k++)
            s[i][k] = m->slow[i][k] - c[k];
    f[7] = periodic(&s[0][0], n, 3, 6, n - 8 < 25 ? n - 8 : 25, &l3);
    for (int i = 0; i < 5; i++) { /* how far does the arm turn? */
        float p[3] = {0};
        for (int j = 0; j < 25; j++)
            for (int k = 0; k < 3; k++)
                p[k] += m->a[i * 25 + j][k];
        in += angle(p, g) / 5;
    }
    f[8] = in;
    f[9] = m->have_last ? angle(m->last, g) : 0;
    memcpy(m->last, g, sizeof g);
    m->have_last = true;
    f[10] = peak;
    f[11] = f[3] > f[5] ? f[3] : f[5];
    f[12] = f[1] / (f[0] > 1e-3f ? f[0] : 1e-3f);
}
int move_guess(const float f[MOVE_FEATURES]) {
    int sum[MOVE_KINDS] = {0}, best = 0;
    for (int t = 0; t < MOVE_TREES; t++) {
        int i = move_root[t];
        while (move_node[i].f >= 0)
            i = f[move_node[i].f] <= move_node[i].at ? i + 1 : move_node[i].no;
        for (int k = 0; k < MOVE_KINDS; k++)
            sum[k] += move_leaf[move_node[i].no][k];
    }
    for (int k = 1; k < MOVE_KINDS; k++)
        if (sum[k] > sum[best])
            best = k;
    return best;
}
bool move_push(move_t *m, float x, float y, float z, int *kind) {
    const float v[3] = {x, y, z};
    for (int k = 0; k < 3; k++) {
        float c = v[k] > 4 ? 4 : v[k] < -4 ? -4 : v[k];
        m->a[m->n][k] = (int16_t)lroundf(c * (G - 1)); /* 4 g fits */
    }
    if (++m->n < MOVE_N)
        return false;
    m->n = 0;
    if (m->slows == MOVE_SLOW) {
        memmove(m->slow[0], m->slow[MOVE_SLOW / 2], sizeof m->slow / 2);
        m->slows = MOVE_SLOW / 2;
    }
    for (int i = 0; i < MOVE_N; i += 5, m->slows++)
        for (int k = 0; k < 3; k++) {
            m->slow[m->slows][k] = 0;
            for (int j = 0; j < 5; j++)
                m->slow[m->slows][k] += m->a[i + j][k] / G / 5;
        }
    float f[MOVE_FEATURES];
    move_features(m, f);
    *kind = move_guess(f);
    m->votes[*kind]++;
    m->dyn += f[0];
    return true;
}
uint16_t move_minute(move_t *m, uint32_t steps, bool alive) {
    const uint8_t *v = m->votes;
    int n = 0, kind = MOVE_UNKNOWN, strength = 0;
    for (int k = 0; k < MOVE_KINDS; k++)
        n += v[k];
    if (n >= 8 && alive) { /* the shares were chosen on the recordings, tests/move */
        kind = v[3] * 10 >= n * 4                       ? MOVE_RUN
               : (v[2] + v[3]) * 2 >= n && v[2] >= v[4] ? MOVE_WALK
               : v[4] * 2 >= n                          ? MOVE_CYCLE
               : v[5] * 4 >= n                          ? MOVE_LIFT /* a set and the pause after it */
               : v[0] * 10 >= n * 6                     ? MOVE_STILL
                                                        : MOVE_OTHER;
        float d = m->dyn / (float)n; /* 0.01 g -> 0, 2.6 g and more -> 15: every step is 1.45 times the one before */
        strength = d <= 0.01f ? 0 : (int)(logf(d / 0.01f) / 0.3716f + 0.5f);
        strength = strength > 15 ? 15 : strength;
    }
    memset(m->votes, 0, sizeof m->votes);
    m->dyn = 0;
    return (uint16_t)((steps > 511 ? 511 : steps) | (uint32_t)kind << 9 | (uint32_t)strength << 12);
}
