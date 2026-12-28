/* From LOOPØ (Het Bhavsar, Apache-2.0). Changed for loorp: beat variability rewritten to fit in 1 KB, no outside library. */
#include "lp0_health.h"
#include <math.h>

/* ------------------------------------------------------- motion cancelling */
float lp0_clean_push(lp0_clean_t *c, float light, const float g[3]) {
    float in[4] = {light, g[0], g[1], g[2]};
    if (!c->primed) {
        memcpy(c->dc, in, sizeof in);
        c->primed = true;
    }
    for (int k = 0; k < 4; k++) {
        c->dc[k] += 0.06f * (in[k] - c->dc[k]);
        float v = in[k] - c->dc[k];
        c->lp1[k] += 0.62f * (v - c->lp1[k]);
        c->lp2[k] += 0.62f * (c->lp1[k] - c->lp2[k]);
    }
    float now = 0;
    for (int a = 0; a < 3; a++) {
        memmove(c->x[a] + 1, c->x[a], (LP0_CLEAN_TAPS - 1) * sizeof(float));
        c->x[a][0] = c->lp2[a + 1];
        now += fabsf(c->lp2[a + 1]);
    }
    c->level += 0.02f * (now - c->level); /* follows over about 2 s */
    if (c->level < LP0_CLEAN_G) {
        if (c->on)
            memset(c->w, 0, sizeof c->w); /* start fresh next time: the band may have shifted */
        c->on = false;
        return light;
    }
    if (!c->on)
        c->base = c->dc[0];
    c->on = true;
    float y = 0, p = 1e-4f;
    for (int a = 0; a < 3; a++)
        for (int i = 0; i < LP0_CLEAN_TAPS; i++) {
            y += c->w[a][i] * c->x[a][i];
            p += c->x[a][i] * c->x[a][i];
        }
    float e = c->lp2[0] - y;
    for (int a = 0; a < 3; a++)
        for (int i = 0; i < LP0_CLEAN_TAPS; i++)
            c->w[a][i] += 0.02f * e * c->x[a][i] / p;
    /* The filtered light less the motion, on a level that stands still: dc follows the motion a little and would bring it back */
    return c->base + e;
}

/* ------------------------------------------------------------- variability */
/* loorp: LOOPØ's version of this block needed 44 KB of memory. This one runs along with the samples and needs 1.2 KB.
 * The filter is LOOPØ's own band pass, 0.5 to 4 Hz run forwards and backwards, written as one symmetric row of weights (no phase
 * shift: beats keep their time). Until 0.2.1 it was a short Gaussian less a plain 1 s mean. That mean let part of every beat through
 * and moved the tops: 1.5 ms too little at rest, 6 ms and more from 100 beats a minute on */
#define NB LP0_HRV_BUF
static const float BAND[NB / 2 + 1] = {0.29394f, 0.22283f, 0.07746f, -0.03236f, -0.07093f, -0.06396f, -0.04470f, -0.03108f, -0.02606f, -0.02585f,
                                         -0.02638f, -0.02574f, -0.02383f, -0.02128f, -0.01864f, -0.01617f, -0.01391f, -0.01181f, -0.00982f, -0.00795f,
                                         -0.00620f, -0.00461f, -0.00317f, -0.00190f, -0.00078f, 0.00018f, 0.00099f, 0.00167f, 0.00222f, 0.00265f,
                                         0.00297f, 0.00318f, 0.00326f, 0.00323f, 0.00310f, 0.00289f, 0.00263f, 0.00232f, 0.00200f, 0.00168f,
                                         0.00136f, 0.00108f, 0.00082f, 0.00060f, 0.00042f, 0.00028f, 0.00017f, 0.00010f, 0.00005f, 0.00002f,
                                         0.00000f};
/* the same, smoothed by a Gaussian of 80 ms, for a resting pulse: noise moves the tops less */
static const float CALM[NB / 2 + 1] = {0.14647f, 0.12945f, 0.08634f, 0.03552f, -0.00566f, -0.02932f, -0.03733f, -0.03632f, -0.03240f, -0.02883f,
                                         -0.02636f, -0.02454f, -0.02279f, -0.02083f, -0.01865f, -0.01640f, -0.01417f, -0.01205f, -0.01006f, -0.00820f,
                                         -0.00647f, -0.00490f, -0.00347f, -0.00219f, -0.00107f, -0.00009f, 0.00074f, 0.00143f, 0.00200f, 0.00244f,
                                         0.00276f, 0.00297f, 0.00307f, 0.00306f, 0.00297f, 0.00280f, 0.00257f, 0.00230f, 0.00201f, 0.00172f,
                                         0.00143f, 0.00113f, 0.00084f, 0.00057f, 0.00036f, 0.00021f, 0.00011f, 0.00005f, 0.00002f, 0.00001f,
                                         0.00000f};
#define CALM_SLOPE 0.01325f
#define CALM_TOP 0.44f
#define BAND_SLOPE 0.06868f /* what white noise of 1 does to the slope of the filtered light, squared */
#define BAND_TOP 0.58f      /* height of a filtered top against the whole pulse, mean of 6 made-up shapes, 0.36 to 0.72. Only for showing the noise */
static float at(const lp0_hrv_t *h, int back) { /* the sample `back` steps ago */
    return h->x[(h->head + NB - 1 - back) % NB];
}
void lp0_hrv_restart(lp0_hrv_t *h) {
    memset(h->x, 0, sizeof h->x);
    h->n = h->head = h->rr_n = h->rate_n = h->moves = 0;
    h->rate_sum = h->amp = h->y1 = h->y2 = 0;
    h->wild = h->tops = h->blunt = 0;
    h->wild_n = h->tops_n = h->hold = h->rate_hold = 0;
    h->have_last = h->have_peak = false;
}
static void beat(lp0_hrv_t *h, float t) { /* t in samples, exact to a part of one */
    h->tops += h->peak_y;
    h->blunt += h->peak_b;
    h->tops_n++;
    if (h->have_last && h->rr_n < LP0_HRV_BEATS) {
        float rr = (t - h->last_t) * 1000.0f / LP0_PPG_HZ;
        h->rr[h->rr_n] = (uint16_t)(rr > 5000 ? 5000 : rr + 0.5f);
        h->ok[h->rr_n++] = !h->rough;
    }
    h->rough = !h->have_last; /* the first top of a minute can be the second hump of a beat: its interval does not count */
    h->last_t = t;
    h->have_last = true;
}
static void hrv_minute(lp0_hrv_t *h) {
    h->hr = h->rmssd = h->sdnn = h->pnn50 = 0;
    h->noise = 1; /* not known */
    h->beats = h->good_pct = 0;
    int n = h->rr_n, good = 0;
    float rate = h->rate_n ? h->rate_sum / (float)h->rate_n : 0;
    if (n < 12 || rate <= 0)
        return;
    float mid = 60000.0f / rate, sum = 0;
    for (int i = 0; i < n; i++) { /* an interval that stands out against its four neighbours is a missed or a false beat */
        float near = 0;
        int m = 0;
        for (int k = i - 2; k <= i + 2; k++)
            if (k != i && k >= 0 && k < n && h->rr[k] > 0.6f * mid && h->rr[k] < 1.6f * mid)
                near += h->rr[k], m++;
        near = m ? near / m : mid;
        h->ok[i] = h->ok[i] && h->rr[i] >= 300 && h->rr[i] <= 2000 && fabsf(h->rr[i] - near) < 0.25f * near;
        good += h->ok[i];
        sum += h->ok[i] ? h->rr[i] : 0;
    }
    h->beats = (uint8_t)good;
    h->good_pct = (uint8_t)(100 * good / n);
    if (good < 12 || h->good_pct < LP0_HRV_GOOD_PCT)
        return;
    float mean = sum / good, hr = 60000.0f / mean, var = 0, dd = 0, b2 = 0;
    int pairs = 0, over = 0;
    for (int i = 0; i < n; i++) {
        if (!h->ok[i])
            continue;
        var += (h->rr[i] - mean) * (h->rr[i] - mean);
        if (i && h->ok[i - 1]) {
            float d = (float)h->rr[i] - h->rr[i - 1];
            dd += d * d;
            over += fabsf(d) > 50;
            pairs++;
        }
    }
    /* the rate from the whole wave (lp0_ppg) must agree, or beats were skipped */
    if (hr > LP0_HRV_MAX_BPM || pairs < 8 || fabsf(hr - rate) > 0.05f * rate)
        return;
    h->hr = hr;
    /* loorp: a noisy light signal moves every beat a little and always makes the variability look larger. How much follows from the
     * noise and from how sharp the tops are: a top moves by (noise in the slope) / (bend of the top). One move changes three intervals,
     * which adds 6 times its square to the square of RMSSD. No pulse shape is assumed. Slow noise and breathing are not seen by this.
     * Where the noise would be most of the reading there is no honest number, and 0 means "not known" */
    float top = h->tops_n ? h->tops / (float)h->tops_n : 0;
    if (h->wild_n > LP0_HRV_N / 4 && top > 0) {
        float s2 = h->wild / (float)h->wild_n / 12870.0f, ms = 1000.0f / LP0_PPG_HZ;
        h->noise = sqrtf(s2) / top * (h->calm ? CALM_TOP : BAND_TOP);
        b2 = 6 * (h->calm ? CALM_SLOPE : BAND_SLOPE) * s2 * h->blunt / (float)h->tops_n * ms * ms;
    }
    float ms2 = dd / pairs - b2;
    if (h->noise > LP0_HRV_NOISE_MAX || ms2 < 0.8f * b2)
        return;
    h->rmssd = sqrtf(ms2);
    h->sdnn = sqrtf(var / good > 0.5f * b2 ? var / good - 0.5f * b2 : 0);
    h->pnn50 = 100.0f * over / pairs;
}
bool lp0_hrv_push(lp0_hrv_t *h, float light, bool still, float rate) {
    if (!still)
        h->rate_hold = LP0_PPG_WIN;
    else if (h->rate_hold)
        h->rate_hold--;
    if (rate > 0 && !h->rate_hold) {
        h->rate_sum += rate;
        h->rate_n++;
        h->rate = rate;
    }
    if (!h->n)
        for (int i = 0; i < NB; i++)
            h->x[i] = light;
    h->x[h->head] = light;
    h->head = (h->head + 1) % NB;
    h->n++;
    if (!still)
        h->hold = NB + 2 * LP0_PPG_HZ; /* until the filter has forgotten it, and two beats that began in it */
    if (h->hold) {
        h->hold--;
        h->rough = true;
    } else if (h->n > 9) { /* what a pulse cannot do from one sample to the next is noise. White noise s gives 12870 s^2 here. The
                               * fourth difference used before took a fast, sharp pulse for noise */
        float d = at(h, 0) - 8 * at(h, 1) + 28 * at(h, 2) - 56 * at(h, 3) + 70 * at(h, 4) - 56 * at(h, 5) + 28 * at(h, 6) - 8 * at(h, 7) + at(h, 8);
        h->wild += d * d;
        h->wild_n++;
    }
    const int c = NB / 2; /* the filter looks at the sample in the middle of its memory */
    if (h->n == 1)
        h->calm = h->rate > 0 && h->rate < 85;
    const float *B = h->calm ? CALM : BAND;
    float y = -B[0] * at(h, c); /* more blood = less light */
    for (int i = 1; i <= c; i++)
        y -= B[i] * (at(h, c - i) + at(h, c + i));
    float t = (float)(h->n - 1 - c);
    if (h->n > NB) {
        h->amp *= 0.995f;
        if (h->y1 > h->y2 && h->y1 >= y) { /* a top one sample ago */
            float d = h->y2 - 2 * h->y1 + y, off = fabsf(d) > 1e-9f ? 0.5f * (h->y2 - y) / d : 0;
            off = off > 1 ? 1 : off < -1 ? -1 : off;
            float when = t - 1 + off, gap = h->rate > 0 ? 0.6f * 60.0f / h->rate * LP0_PPG_HZ : 9;
            if (h->have_peak && when - h->peak_t < gap) { /* two tops in one beat: the higher one is it */
                if (h->y1 > h->peak_y)
                    h->peak_y = h->y1, h->peak_t = when, h->peak_b = 1 / (d * d + 1e-9f);
            } else {
                if (h->have_peak && h->peak_y > 0.4f * h->amp)
                    beat(h, h->peak_t);
                h->have_peak = h->y1 > 0.4f * h->amp;
                h->peak_y = h->y1;
                h->peak_t = when;
                h->peak_b = 1 / (d * d + 1e-9f);
            }
            if (h->y1 > h->amp && !h->hold) /* a movement is no measure for the pulse */
                h->amp += 0.3f * (h->y1 - h->amp);
        }
    }
    h->y2 = h->y1;
    h->y1 = y;
    if (h->n < LP0_HRV_N)
        return false;
    hrv_minute(h);
    lp0_hrv_restart(h);
    return true;
}

/* ------------------------------------------------------------------- sleep */
void lp0_sleep_reset(lp0_sleep_t *s) {
    memset(s, 0, sizeof *s);
    s->pulse_ago = LP0_SLEEP_PULSE_S * LP0_PPG_HZ;
}
bool lp0_sleep_push(lp0_sleep_t *s, const float g[3], bool worn_pulse) {
    const uint32_t gone = LP0_SLEEP_PULSE_S * LP0_PPG_HZ;
    s->pulse_ago = worn_pulse ? 0 : s->pulse_ago < gone ? s->pulse_ago + 1 : gone;
    for (int a = 0; a < 3; a++)
        s->sum[a] += g[a];
    float e = sqrtf(g[0] * g[0] + g[1] * g[1] + g[2] * g[2]) - 1.0f; /* not Ambiq's: theirs fails below 1 g */
    s->enmo_sum += e > 0 ? e : 0;
    if (++s->n < LP0_SLEEP_EPOCH)
        return false;
    float x = s->sum[0] / s->n, y = s->sum[1] / s->n, z = s->sum[2] / s->n;
    float deg = atan2f(z, sqrtf(x * x + y * y)) * 57.29578f;
    bool turned = !s->have || fabsf(deg - s->angle) > LP0_SLEEP_DEG;
    s->still = turned ? 0 : s->still < 1000000 ? s->still + 1 : s->still;
    s->angle = deg;
    s->enmo = s->enmo_sum / s->n;
    s->have = true;
    s->n = 0;
    s->enmo_sum = 0;
    memset(s->sum, 0, sizeof s->sum);
    if (s->pulse_ago >= gone)
        s->still = 0;
    s->asleep = s->still >= LP0_SLEEP_EPOCHS;
    return true;
}

/* ----------------------------------------------------------- blood oxygen */
void lp0_spo2_begin(lp0_spo2_t *s) {
    memset(s, 0, sizeof *s);
}
static void spo2_part(lp0_spo2_t *s) {
    int n = LP0_SPO2_PART;
    double g = s->mean[0] / n, r = s->mean[1] / n, i = s->mean[2] / n;
    if (s->moved)
        s->moves++;
    else if (s->conf > LP0_SPO2_CLEAR * (float)n && g > 0 && r > 0 && i > 0 && s->gg > 0 && s->rr > 0 && s->ii > 0 && s->gr > LP0_SPO2_MATCH * sqrt(s->gg * s->rr) &&
             s->gi > LP0_SPO2_MATCH * sqrt(s->gg * s->ii)) {
        s->r[s->good] = (float)((s->gr / r) / (s->gi / i));
        s->pi[s->good++] = (float)(100 * 2.83 * sqrt(s->ii / n) / i); /* peak to peak of a sine with this energy */
    }
    s->gg = s->rr = s->ii = s->gr = s->gi = 0;
    memset(s->mean, 0, sizeof s->mean);
    s->moved = false;
    s->conf = 0;
    s->part++;
}
static float middle(float *v, int n) { /* sorts */
    for (int i = 1; i < n; i++)
        for (int k = i; k && v[k] < v[k - 1]; k--) {
            float t = v[k];
            v[k] = v[k - 1];
            v[k - 1] = t;
        }
    return n % 2 ? v[n / 2] : 0.5f * (v[n / 2] + v[n / 2 - 1]);
}
int lp0_spo2_push(lp0_spo2_t *s, float green, float red, float ir, bool still, float conf) {
    float in[3] = {green, red, ir};
    if (!s->primed) {
        memcpy(s->dc, in, sizeof in);
        s->primed = true;
    }
    for (int k = 0; k < 3; k++) { /* the same filters for all three, so they stay in step and shrink alike */
        s->dc[k] += 0.06f * (in[k] - s->dc[k]);
        s->lp1[k] += 0.62f * (in[k] - s->dc[k] - s->lp1[k]);
        s->lp2[k] += 0.62f * (s->lp1[k] - s->lp2[k]);
    }
    if (++s->n <= LP0_SPO2_SETTLE)
        return 0;
    double g = s->lp2[0], r = s->lp2[1], i = s->lp2[2];
    s->gg += g * g, s->rr += r * r, s->ii += i * i, s->gr += g * r, s->gi += g * i;
    for (int k = 0; k < 3; k++)
        s->mean[k] += in[k];
    s->moved |= !still;
    s->conf += conf;
    if ((s->n - LP0_SPO2_SETTLE) % LP0_SPO2_PART)
        return 0;
    spo2_part(s);
    if (s->part < LP0_SPO2_PARTS)
        return 0;
    if (s->good < LP0_SPO2_NEED)
        return s->moves > LP0_SPO2_PARTS - LP0_SPO2_NEED ? LP0_SPO2_MOVED : LP0_SPO2_WEAK;
    s->ratio = middle(s->r, s->good);
    s->perfusion = middle(s->pi, s->good);
    float o = 110 - 25 * s->ratio;
    if (s->r[s->good - 1] - s->r[0] > LP0_SPO2_SPREAD || o < 70 || o > 104) /* outside this the line means nothing */
        return LP0_SPO2_WEAK;
    s->spo2 = o > 100 ? 100 : o;
    return LP0_SPO2_DONE;
}
static void spo2_say(lp0_dev_t *d, const lp0_spo2_t *s, uint8_t state) {
    int all = LP0_SPO2_SETTLE + LP0_SPO2_PARTS * LP0_SPO2_PART;
    bool ok = state == LP0_SPO2_DONE;
    lp0_spo2_event_t q = {.time = d->unix_s,
                          .spo2_x10 = (uint16_t)(ok ? lroundf(s->spo2 * 10) : 0),
                          .ratio_x1000 = (uint16_t)(ok ? lroundf(s->ratio * 1000) : 0),
                          .perfusion_x1000 = (uint16_t)(ok ? fminf(s->perfusion * 1000, 65535) : 0),
                          .state = state,
                          .progress_pct = (uint8_t)(100 * s->n / all)};
    uint8_t b[LP0_SPO2_EVENT_SIZE];
    lp0_spo2_event_pack(&q, b);
    lp0_event(d, LP0_EVT_SPO2, b, sizeof b);
}
void lp0_spo2_tick(lp0_dev_t *d, lp0_spo2_t *s, const float v[3], bool still, float conf) {
    if (!d->spo2_on) {
        s->run = false;
        return;
    }
    if (!s->run) {
        lp0_spo2_begin(s);
        s->run = true;
        s->t0 = s->sec = d->now_ms;
    }
    int end = 0;
    if (d->safety->charging)
        end = LP0_SPO2_CHARGER;
    else if (v)
        end = lp0_spo2_push(s, v[0], v[1], v[2], still, conf);
    if (!end && d->now_ms - s->t0 > 45000) /* light that is out of range, or a front end that stopped */
        end = LP0_SPO2_WEAK;
    if (end) {
        d->spo2_on = s->run = false;
        d->spo2(d, false);
        spo2_say(d, s, (uint8_t)end);
    } else if (d->now_ms - s->sec >= 1000) {
        s->sec += 1000;
        spo2_say(d, s, LP0_SPO2_MEASURING);
    }
}
