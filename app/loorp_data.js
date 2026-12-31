// loorp: everything that is calculated or decided, without a page or a database, so that it can be tested (node app/test.mjs).
// Times are unix seconds. A minute is {i, t, hr, hrv, temp, steps, mv, str, conf, flags, tq}; hr in beats, hrv in ms, temp in degrees, 0 or null = not known.
// mv: kind of movement as the band saw it (MOVE), str: how strong, 0 to 15. Both from firmware 0.3 on.
export const F = { CHARGING: 1, WORN: 2, MOVING: 4, SIMULATED: 8, FAULT: 16, NOT_CHARGING: 32, ASLEEP: 64, NO_CLOCK: 128 };
export const REAL_TIME = 1700000000;
/** Kinds of movement: MOVE_... in firmware/core/loorp_move.h. They sit in the upper bits of the steps when the app asks with command 66. */
export const MOVE = { UNKNOWN: 0, STILL: 1, OTHER: 2, WALK: 3, RUN: 4, CYCLE: 5, LIFT: 6 };
/** The step counter also counts handlebars, dumbbells and tooth brushing. Those minutes give no steps. */
export const stepsOf = (m) => (m.mv === MOVE.CYCLE || m.mv === MOVE.LIFT || (m.mv === MOVE.OTHER && m.steps > 60) ? 0 : m.steps);
const med = (v) => { const s = [...v].sort((a, b) => a - b), n = s.length; return n ? (n % 2 ? s[n >> 1] : (s[n / 2 - 1] + s[n / 2]) / 2) : null; };
export const median = med;

/** Records from the band to minutes. Minutes from before the band knew the time get one when the count goes on without a break (tq 'repaired'), otherwise t is null. */
export function toMinutes(records) {
  const out = records.map((r) => {
    const known = !(r.flags & F.NO_CLOCK) && r.time > REAL_TIME;
    return { i: r.index, t: known ? r.time : null, up: known ? null : r.time, hr: r.hr_x10 ? r.hr_x10 / 10 : 0, hrv: r.rmssd_ms, temp: r.temp_c100 ? r.temp_c100 / 100 : null, steps: r.steps & 511, mv: (r.steps >> 9) & 7, str: r.steps >> 12, conf: r.confidence, flags: r.flags & 127, tq: known ? 'ok' : 'unknown' };
  });
  for (let k = out.length - 2; k >= 0; k--) {
    const a = out[k], b = out[k + 1];
    if (a.t !== null || b.t === null || b.i !== a.i + 1) continue;
    if (b.up !== null && !(b.up - a.up >= 50 && b.up - a.up <= 70)) continue; // the band has started again in between
    a.t = b.t - 60; a.tq = 'repaired';
  }
  return out.map(({ up, ...m }) => m);
}

/** Two bands on one person, or a clock that was set back: the same time only counts once. In v sorted by t. The clearer minute stays. */
export function oncePerMinute(v) {
  const out = []; for (const m of v) { const a = out.at(-1); if (!a || m.t - a.t >= 45) out.push(m); else if (m.b !== a.b ? m.conf > a.conf : m.i > a.i) out[out.length - 1] = m; } return out;
}
/** What one minute is worth: clear, weak, moving (no clear pulse because of movement), off, charging. */
export function kind(m) {
  if (m.flags & F.CHARGING) return 'charging';
  if (m.hr && m.conf >= 60) return 'clear';
  if (m.hr) return 'weak';
  return m.flags & F.MOVING ? 'moving' : 'off';
}
export const usable = (m) => m.hr > 0 && m.conf >= 45 && !(m.flags & (F.CHARGING | F.SIMULATED));

/** Every sleep in the minutes (sorted by t). Rule of the band: the arm did not turn for 5 minutes. The 5 minutes before belong to it, pauses under an hour too. */
export function sleeps(min) {
  const keep = new Set();
  min.forEach((m, i) => { if (m.flags & F.ASLEEP) for (let k = i; k >= 0 && m.t - min[k].t <= 330; k--) keep.add(k); });
  const out = [];
  for (const i of [...keep].sort((a, b) => a - b)) { const m = min[i], s = out.at(-1); if (!s || m.t - s.at(-1).t > 3600) out.push([m]); else s.push(m); }
  return out;
}
/** One night from its minutes, or null. asleep: minutes counted as sleep. seen: share of the time in bed that was recorded at all. */
export function night(list) {
  if (!list || list.length < 60) return null;
  const start = list[0].t, end = list.at(-1).t + 60, inBed = Math.round((end - start) / 60), good = list.filter(usable), hrv = good.filter((m) => m.hrv > 0).map((m) => m.hrv), low = [];
  for (let k = 4; k < list.length; k++) { const q = list.slice(k - 4, k + 1); if (q.every(usable) && q[4].t - q[0].t < 330) low.push(q.reduce((a, m) => a + m.hr, 0) / 5); }
  const temps = list.filter((m) => m.temp !== null).map((m) => m.temp), pulse = good.length / list.length;
  const n = { start, end, inBed, asleep: list.length, pulse, hrvMinutes: hrv.length, hrv: null, rest: null, temp: null };
  if (hrv.length >= 30) n.hrv = med(hrv);             // half an hour of clean minutes, or no number
  if (good.length >= 60 && low.length) n.rest = Math.round(Math.min(...low) * 10) / 10;
  if (temps.length >= 60) n.temp = med(temps);
  n.quality = list.length >= 180 && pulse >= 0.8 && hrv.length >= 90 ? 'good' : list.length >= 180 && pulse >= 0.5 && hrv.length >= 30 ? 'fair' : 'poor';
  return n;
}
/** Local midnight of a day, `add` days away. */
export function midnight(t, add = 0) { const d = new Date(t * 1000); return Math.floor(new Date(d.getFullYear(), d.getMonth(), d.getDate() + add) / 1000); }
export function dayKey(t) { const d = new Date(t * 1000); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; }

export const maxPulse = (p, year) => p.maxHr || (p.birthYear ? Math.round(208 - 0.7 * (year - p.birthYear)) : null); // Tanaka 2001: an average, single people are 10 beats off and more
/** Minutes in five zones (50, 60, 70, 80, 90 % of the highest pulse) and their weighted sum, weights 1 to 5 (Edwards 1993). Unknown minutes are counted, not guessed. */
export function load(min, max) {
  const zones = [0, 0, 0, 0, 0]; let unknown = 0;
  for (const m of min) {
    if (m.flags & F.CHARGING) continue;
    if (!usable(m)) { if (m.flags & F.MOVING) unknown++; continue; }
    if (max && m.hr >= 0.5 * max) zones[Math.min(4, Math.floor((m.hr / max - 0.5) * 10 + 1e-9))]++;
  }
  return { zones, points: max ? zones.reduce((a, n, i) => a + n * (i + 1), 0) : null, unknown };
}
/** One calendar day. `all` must reach back to 18:00 of the day before. The night belongs to the day of waking up. */
export function day(all, t0, person) {
  const t1 = midnight(t0, 1), own = all.filter((m) => m.t >= t0 && m.t < t1), count = { clear: 0, weak: 0, moving: 0, off: 0, charging: 0 };
  for (const m of own) count[kind(m)]++;
  const list = sleeps(all.filter((m) => m.t >= t0 - 6 * 3600 && m.t < t1)).filter((s) => s.at(-1).t >= t0 && s.at(-1).t < t0 + 15 * 3600), n = night(list.reduce((a, b) => (b.length > (a?.length ?? 0) ? b : a), null));
  return { day: dayKey(t0), t0, night: n, count, recorded: own.length, repaired: own.filter((m) => m.tq === 'repaired').length, steps: own.reduce((a, m) => a + stepsOf(m), 0), simulated: own.some((m) => m.flags & F.SIMULATED),
    load: load(own, maxPulse(person, new Date(t0 * 1000).getFullYear())) };
}

/** The person's own range from earlier nights: middle and usual spread. Nights of poor quality do not count. */
export function range(nights, key, floor, log = false) {
  const v = nights.filter((n) => n && n.quality !== 'poor' && n[key] !== null && n[key] > 0).map((n) => (log ? Math.log(n[key]) : n[key]));
  if (v.length < 7) return { n: v.length, ready: false };
  const m = med(v), s = Math.max(floor, 1.4826 * med(v.map((x) => Math.abs(x - m)))), back = log ? Math.exp : (x) => x;
  return { n: v.length, ready: true, firm: v.length >= 14, m, s, log, mid: back(m), lo: back(m - s), hi: back(m + s), z: (x) => ((log ? Math.log(x) : x) - m) / s };
}
/** Today against the 28 days before: a direction, the reasons for it, and a score from 1 to 99. Weights and steps are our own choice, nobody has validated them. */
export function recovery(today, before, need) {
  const past = before.map((d) => d.night), hrv = range(past, 'hrv', 0.1, true), rest = range(past, 'rest', 1.5), temp = range(past, 'temp', 0.3), n = today?.night, r = { hrv, rest, temp, parts: [], state: 'unknown', why: '' };
  if (!n) { r.why = 'No sleep of an hour or more was recorded for this day.'; return r; }
  if (n.quality === 'poor') { r.why = 'The night was recorded too badly to judge it: too few minutes with a clear pulse.'; return r; }
  const left = 7 - Math.min(hrv.n, rest.n);
  if (left > 0) { r.why = `loorp first has to learn what is usual for you: ${left} more good ${left === 1 ? 'night' : 'nights'}.`; return r; }
  let sum = 0, z = 0, w = 0; const cap = (v) => Math.max(-2.5, Math.min(2.5, v)), mix = (v, k) => { z += cap(v) * k; w += k; }; const add = (name, value, points, text) => { sum += points; r.parts.push({ name, value, points, text }); };
  if (n.hrv) { const z = hrv.z(n.hrv); mix(z, 0.5); add('Variability', n.hrv, z <= -2 ? -2 : z <= -1 ? -1 : z >= 1 ? 1 : 0, z <= -1 ? 'lower than usual for you' : z >= 1 ? 'higher than usual for you' : 'in your usual range'); }
  if (n.rest) { const z = rest.z(n.rest); mix(-z, 0.3); add('Resting pulse', n.rest, z >= 2 ? -2 : z >= 1 ? -1 : z <= -1 ? 1 : 0, z >= 1 ? 'higher than usual for you' : z <= -1 ? 'lower than usual for you' : 'in your usual range'); }
  const short = need - n.asleep; mix(short > 0 ? -short / 60 : Math.min(1, -short / 60), 0.2); add('Sleep', n.asleep, short > 120 ? -2 : short > 45 ? -1 : 0, short > 45 ? `about ${Math.round(short / 15) * 15} minutes less than you needed` : 'close to what you needed, or more');
  if (temp.ready && n.temp && temp.z(n.temp) >= 2.5) add('Skin temperature', n.temp, -1, 'warmer than usual. A warm room or a tight band can do that too');
  if (r.parts.length < 2) { r.why = 'Too few of the values could be measured.'; return r; }
  if (r.parts.some((p) => p.name === 'Skin temperature')) z -= 0.4;
  r.score = Math.max(1, Math.min(99, Math.round(100 * bell((0.75 * z) / w + 0.25)))); // an ordinary night gives 60
  r.state = sum <= -2 ? 'lower' : sum >= 1 ? 'higher' : 'usual';
  r.sure = n.quality === 'good' && hrv.firm && rest.firm ? 'good' : 'fair';
  return r;
}

const bell = (x) => { const t = 1 / (1 + 0.2316419 * Math.abs(x)), d = 0.3989423 * Math.exp((-x * x) / 2), p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274)))); return x > 0 ? 1 - p : p; }; // share of a normal curve below x
export const level = (score) => (score === null || score === undefined ? 'unknown' : score >= 67 ? 'high' : score >= 34 ? 'middle' : 'low');

// ---- effort: how much the heart had to do, from the pulse between rest and highest (Banister's training impulse, 1991), squeezed into 0 to 100.
/** Usual resting pulse from the nights. 60 when nothing is known yet. */
export function restPulse(days) { const v = days.map((d) => d.night?.rest).filter(Boolean).slice(-28); return v.length ? { hr: med(v), known: true } : { hr: 60, known: false }; }
export const reserve = (hr, rest, max) => Math.min(1, Math.max(0, (hr - rest) / (max - rest)));
const cost = (x) => x * 0.64 * Math.exp(1.92 * x) * Math.min(1, Math.max(0, (x - 0.2) / 0.2)); // for one minute. Below 20 % of the reserve nothing, from 40 % on all of it: sitting at a desk is no training
export const toEffort = (points) => Math.round(100 * (1 - Math.exp(-points / 120))); // a steady hour of running is about 60, two hard hours about 90
/** The minutes of a stretch with a pulse for each. Gaps of up to 5 minutes between two clear ones are filled with a straight line and marked. */
export function filled(min, start, end) {
  const n = Math.max(0, Math.round((end - start) / 60)), at = Array(n).fill(null); for (const m of min) { const k = Math.floor((m.t - start) / 60 + 0.5); if (k >= 0 && k < n && usable(m)) at[k] = { t: start + k * 60, hr: m.hr, real: true }; }
  let last = -1; for (let k = 0; k < n; k++) { if (!at[k]) continue; if (last >= 0 && k - last > 1 && k - last <= 6) for (let q = last + 1; q < k; q++) at[q] = { t: start + q * 60, hr: at[last].hr + ((at[k].hr - at[last].hr) * (q - last)) / (k - last), real: false }; last = k; }
  return at;
}
/** Pulse, zones and effort of one stretch. */
export function measure(min, start, end, rest, max) {
  const at = filled(min, start, end), v = at.filter(Boolean), real = v.filter((m) => m.real), zones = [0, 0, 0, 0, 0]; let points = 0;
  if (max) for (const m of v) { points += cost(reserve(m.hr, rest, max)); if (m.hr >= 0.5 * max) zones[Math.min(4, Math.floor((m.hr / max - 0.5) * 10 + 1e-9))]++; }
  return { minutes: at.length, seen: at.length ? real.length / at.length : 0, avg: v.length ? Math.round(v.reduce((a, m) => a + m.hr, 0) / v.length) : null, top: real.length ? Math.round(Math.max(...real.map((m) => m.hr))) : null, zones, points, effort: max && v.length >= at.length * 0.3 ? toEffort(points) : null, curve: at,
    steps: min.filter((m) => m.t >= start - 30 && m.t < end - 30).reduce((a, m) => a + stepsOf(m), 0) };
}

// ---- workouts, found without a button. The band says what the arm did in every minute, the pulse says how hard it was.
const LEAST = { run: 8, cycle: 10, sport: 12, walk: 15, strength: 15 }; // minutes
const SPORT_OF = { [MOVE.RUN]: 'run', [MOVE.WALK]: 'walk', [MOVE.CYCLE]: 'cycle', [MOVE.LIFT]: 'strength' };
/** min: sorted, at most a few days. Gives [{start, end, type, sure, ...measure()}]. type: run, walk, cycle, strength, or sport when the pulse was high and the movement fits nothing. */
export function workoutsIn(min, rest, max) {
  if (!min.length) return [];
  const t0 = min[0].t, n = Math.round((min.at(-1).t - t0) / 60) + 1, own = Array(n).fill(null), hard = Array(n).fill(null), clear = Array(n).fill(0);
  for (const m of min) {
    if (m.flags & (F.CHARGING | F.ASLEEP)) continue;
    const k = Math.round((m.t - t0) / 60), x = max && usable(m) ? reserve(m.hr, rest, max) : null; hard[k] = x; clear[k] = +usable(m); let a = SPORT_OF[m.mv ?? 0] ?? null;
    if (a === 'cycle' && x !== null && x < 0.2) a = null; // a car on a bad road shakes too
    if (a === 'walk' && m.steps < 50) a = null;
    if (!a && x !== null && x >= 0.4) a = 'sport';
    own[k] = a;
  }
  // The strongest kind within 4 minutes on either side. A set of repetitions counts more, because the pause after it belongs to it. A high pulse alone speaks only where no kind does.
  const NEED = { strength: 2.5, walk: 5, sport: 4 }, label = own.map((_, k) => { const w = {}; for (let q = Math.max(0, k - 4); q <= Math.min(n - 1, k + 4); q++) if (own[q]) w[own[q]] = (w[own[q]] ?? 0) + (own[q] === 'strength' ? 2.5 : 1); if (w.sport && w.run) w.sport += w.run; const top = Object.entries(w).filter(([t, v]) => v >= (NEED[t] ?? 4)).sort((a, b) => (a[0] === 'sport') - (b[0] === 'sport') || b[1] - a[1])[0]; return top?.[0] ?? null; });
  let runs = []; for (let k = 0; k < n; k++) { const r = runs.at(-1); if (r && r.type === label[k]) r.b = k + 1; else runs.push({ type: label[k], a: k, b: k + 1 }); }
  const join = () => { const o = []; for (const r of runs) { const l = o.at(-1); if (l && l.type === r.type) l.b = r.b; else o.push({ ...r }); } runs = o; };
  for (let k = 1; k + 1 < runs.length; k++) if (runs[k].b - runs[k].a <= (runs[k].type ? 7 : 5) && runs[k - 1].type && runs[k - 1].type === runs[k + 1].type) runs[k].type = runs[k - 1].type; // a red light, a drink
  join();
  // In a game or at the gym also half time or some minutes of running, up to 15 minutes together, as long as the pulse, where it is known, stays up.
  for (let k = 0; k < runs.length; k++) for (let q = k + 2; q < runs.length && ['sport', 'strength'].includes(runs[k].type) && runs[q].a - runs[k].b <= 15; q++) if (runs[q].type === runs[k].type) { const x = hard.slice(runs[k].b, runs[q].a).filter((v) => v !== null); if (x.length && x.reduce((u, v) => u + v, 0) / x.length < 0.25) break; runs[k].b = runs[q].b; runs.splice(k + 1, q - k); q = k + 1; }
  join();
  // Lifting and a high pulse without a known kind next to each other are one visit to the gym, or one game with a few swings that look like lifting.
  const real = runs.filter((r) => r.type); runs = [];
  for (const r of real) { const l = runs.at(-1), two = l && [l.type, r.type].every((q) => q === 'sport' || q === 'strength') && r.a - l.b <= 5; if (!two) { runs.push({ ...r }); continue; } l.b = r.b; const lifts = own.slice(l.a, l.b).filter((q) => q === 'strength').length; l.type = lifts >= 0.12 * (l.b - l.a) ? 'strength' : 'sport'; }
  const out = [];
  for (const r of runs) {
    const its = (q) => q === r.type || (r.type === 'strength' && q === 'sport') || (r.type === 'sport' && (q === 'strength' || q === 'run')); let { a, b } = r; while (a < b && !its(own[a])) a++; while (b > a && !its(own[b - 1])) b--; if (b - a < LEAST[r.type]) continue;
    { const told = r.type === 'sport' ? own.slice(a, b).filter((q, k) => q || clear[a + k]).length : b - a; if (r.type !== 'strength' && own.slice(a, b).filter(its).length < 0.6 * told) continue; } // walking about the house is not a walk
    const x = hard.slice(a, b).filter((q) => q !== null), mean = x.length ? x.reduce((p, q) => p + q, 0) / x.length : null, seen = clear.slice(a, b).reduce((p, q) => p + q, 0) / (b - a);
    if (r.type === 'cycle' && mean !== null && seen >= 0.3 && mean < 0.25) continue; if (r.type === 'sport' && (seen < 0.4 || mean < 0.4)) continue; if (r.type === 'strength' && mean !== null && seen >= 0.3 && mean < 0.12) continue;
    const hit = own.slice(a, b).filter((q) => q === r.type).length / (b - a), fit = (r.type === 'strength' ? Math.min(1, hit / 0.35) : hit) * (0.6 + 0.4 * Math.min(1, seen / 0.7)), start = t0 + a * 60, end = t0 + b * 60;
    out.push({ id: `auto-${start}`, start, end, type: r.type, sure: r.type === 'sport' ? 'low' : fit >= 0.75 ? 'high' : fit >= 0.5 ? 'middle' : 'low', from: 'band', ...measure(min, start, end, rest, max) });
  }
  return out;
}
/** How hard it felt, as a share of the pulse reserve: the middle of the classes of the American College of Sports Medicine (light 30 to 39 %, moderate 40 to 59, vigorous 60 to 89, near maximal from 90). */
export const FEEL = { easy: 0.35, moderate: 0.5, hard: 0.75, max: 0.92 };
/** Effort of a workout that the band has not seen, swimming above all. From an average pulse that a watch or the wearer gives, else from how hard it felt. Rough: one level for the whole time. */
export function guessed(a, { pulse = null, feel = null, by = null, minutes = a.minutes }, rest, max) { const x = max && pulse > rest ? reserve(pulse, rest, max) : (FEEL[feel] ?? null); if (a.effort !== null || !max || x === null) return a; const points = Math.min(a.minutes, minutes) * cost(x); return Object.assign(a, { points, effort: toEffort(points), by: by ?? (pulse > rest ? 'pulse' : 'feel'), feel, avg: a.avg ?? (pulse > rest ? Math.round(pulse) : null) }); }
export const overlap = (a, b) => Math.max(0, Math.min(a.end, b.end) - Math.max(a.start, b.start)) / Math.min(a.end - a.start, b.end - b.start);
const APPLE = { Running: 'run', Walking: 'walk', Hiking: 'hike', Cycling: 'cycle', 'Traditional Strength Training': 'strength', 'Functional Strength Training': 'strength', Swimming: 'swim', Soccer: 'football', Basketball: 'basketball', Tennis: 'tennis', Rowing: 'row', Yoga: 'yoga', 'Mixed Cardio': 'sport', 'High Intensity Interval Training': 'hiit' };
export const appleType = (t) => APPLE[t] ?? 'sport';
// ---- Strava: sport names of its API to ours. A name that says nothing ('Workout') stays open.
const STRAVA_TYPE = [[/Run$/, 'run'], [/Walk$/, 'walk'], [/^(Hike|Snowshoe)$/, 'hike'], [/Ride$|^Velomobile$|^Handcycle$/, 'cycle'], [/^WeightTraining$/, 'strength'], [/^Swim$/, 'swim'], [/^Soccer$/, 'football'], [/^Basketball$/, 'basketball'], [/^Tennis$/, 'tennis'], [/^(Rowing|VirtualRow)$/, 'row'], [/^Yoga$/, 'yoga'], [/^(HighIntensityIntervalTraining|Crossfit)$/, 'hiit'], [/^RockClimbing$/, 'climb'], [/^Dance$/, 'dance']];
export const stravaType = (sport) => STRAVA_TYPE.find(([q]) => q.test(sport))?.[1] ?? 'sport';
/** When Strava has no pulse and the band saw nothing either: a middling effort, an easy one for what usually is easy. An assumption, always shown as one. */
export const assumed = (type) => (['walk', 'yoga', 'sport'].includes(type) ? 'easy' : 'moderate');
/** Strava's workouts take the place of what the band found in the same time: start, end and type come from there. The pulse stays the band's, where it saw one. What the band found beside them stays. */
function withStrava(out, strava, mine, min, rest, max) {
  const cut = (q, w) => (overlap(q, w) <= 0 ? [q] : [[q.start, Math.min(q.end, w.start)], [Math.max(q.start, w.end), q.end]].filter(([a, b]) => b - a >= 60 * (LEAST[q.type] ?? 15)).map(([start, end]) => ({ ...q, id: `auto-${start}`, start, end, ...measure(min, start, end, rest, max) })));
  for (const w of [...strava].sort((a, b) => !!b.pulse - !!a.pulse || a.start - b.start)) {
    if (w.end - w.start < 60 || out.some((q) => q.strava && overlap(q, w) >= 0.5)) continue; const own = out.find((q) => q.from === 'you' && overlap(q, w) >= 0.5); if (own) { own.strava = w; continue; } // two devices, one workout
    const e = mine.find((q) => overlap(q, w) >= 0.5); if (e?.state === 'removed') continue; const hit = out.filter((q) => q.from !== 'you' && !q.strava && overlap(q, w) >= 0.5), told = stravaType(w.sport), best = hit.find((q) => q.type !== 'sport'); if (hit.length && w.end - w.start < 300) continue; // started and stopped by mistake
    const a = { id: `strava-${w.id}`, start: w.start, end: w.end, type: told === 'sport' && best ? best.type : told, sure: told === 'sport' && best ? best.sure : 'high', from: 'strava', strava: w, apple: hit.find((q) => q.apple)?.apple, ...measure(min, w.start, w.end, rest, max) }; if (e) Object.assign(a, { found: a.type, type: e.type, sure: 'yours', edit: e.id });
    out = out.flatMap((q) => (q.from === 'you' || q.strava ? [q] : q.from === 'apple' ? (hit.includes(q) ? [] : [q]) : cut(q, w))); out.push(a);
  }
  for (const a of out) { const w = a.strava; if (a.effort !== null || !w?.curve) continue; const o = measure(w.curve.map((hr, k) => ({ t: w.start + 60 * k, hr: hr ?? 0, conf: 100, flags: 0, steps: 0 })), a.start, a.end, rest, max); if (o.effort !== null) Object.assign(a, o, { steps: a.steps, by: 'strava' }); }
  return out;
}
/** What the band found, corrected by the wearer, together with workouts from Apple Health and from Strava. edits: {id, start, end, type, state: 'changed' | 'removed' | 'manual'}. The wearer always wins. */
export function merged(auto, edits, apple, min, rest, max, strava = []) {
  let out = []; const mine = edits.filter((e) => e.state !== 'manual' && e.state !== 'extra'), extra = edits.filter((e) => e.state === 'extra');
  for (const a of auto) { const e = mine.find((q) => overlap(a, q) >= 0.5); if (e?.state === 'removed') continue; out.push(e ? { ...a, type: e.type, sure: 'yours', edit: e.id, found: a.type } : { ...a }); }
  for (const w of apple) { const a = out.find((q) => overlap(q, w) >= 0.5); if (a) { if (a.sure !== 'yours') { a.type = appleType(w.type); a.sure = 'high'; } a.apple = w; } else if (!mine.some((q) => q.state === 'removed' && overlap(q, w) >= 0.5)) out.push({ id: `apple-${w.id}`, start: w.start, end: w.end, type: appleType(w.type), sure: 'high', from: 'apple', apple: w, ...measure(min, w.start, w.end, rest, max), ...((e) => e && { found: appleType(w.type), type: e.type, sure: 'yours', edit: e.id })(mine.find((q) => overlap(q, w) >= 0.5)) }); }
  for (const e of edits) if (e.state === 'manual') out.push({ id: e.id, start: e.start, end: e.end, type: e.type, sure: 'yours', from: 'you', edit: e.id, ...measure(min, e.start, e.end, rest, max) });
  if (strava.length) out = withStrava(out, strava, mine, min, rest, max);
  for (const a of out) {
    const x = extra.find((q) => overlap(a, q) >= 0.5), w = a.apple, s = a.strava, own = edits.find((e) => e.state === 'manual' && e.id === a.id), said = x?.feel ?? own?.feel ?? null;
    a.km = x?.km ?? ((w?.distance ? w.distance * ({ km: 1, mi: 1.609344, m: 0.001 }[w.unit] ?? NaN) || null : null) ?? (s?.meters ? s.meters / 1000 : null)); a.watts = x?.watts ?? w?.watts ?? (s?.measured ? s.watts : null) ?? null; a.extra = x?.id ?? null; a.typed = !!x?.km;
    guessed(a, { pulse: x?.pulse ?? own?.pulse ?? w?.pulse ?? null }, rest, max); if (s) { guessed(a, { pulse: s.pulse, by: 'average', minutes: s.moving ? s.moving / 60 : undefined }, rest, max); if (a.by === 'average') a.top ??= s.top; } guessed(a, { feel: said }, rest, max); if (s) guessed(a, { feel: assumed(a.type), by: 'assumed' }, rest, max);
  }
  return out.sort((a, b) => a.start - b.start);
}
/** Effort of a whole day: every clear minute awake, and the filled gaps inside workouts. */
export function dayEffort(min, acts, rest, max, before = []) { // before: workouts that began the day before, their minutes count there
  if (!max) return { score: null, points: 0, inside: 0, curve: [] };
  let points = 0, inside = 0; const curve = [], held = (t) => [...acts, ...before].some((a) => t >= a.start - 30 && t < a.end - 30), add = [];
  for (const m of min) if (usable(m) && !(m.flags & F.ASLEEP) && !held(m.t)) add.push([m.t, cost(reserve(m.hr, rest, max)), 0]);
  for (const a of acts) if (a.by && a.by !== 'strava') for (let k = 0; k < a.minutes; k++) add.push([a.start + 60 * k, a.points / a.minutes, 1]); else for (const m of a.curve ?? []) if (m) add.push([m.t, cost(reserve(m.hr, rest, max)), 1]);
  for (const [t, c, k] of add.sort((a, b) => a[0] - b[0])) { points += c; inside += k * c; if (!curve.length || t - curve.at(-1)[0] >= 600) curve.push([t, 100 * (1 - Math.exp(-points / 120))]); }
  if (add.length) curve.push([add.at(-1)[0], 100 * (1 - Math.exp(-points / 120))]);
  return { score: toEffort(points), points, inside: points ? inside / points : 0, curve };
}
/** How much effort fits today. Our own steps, not validated. */
export const room = (score) => ({ low: [0, 35], middle: [35, 60], high: [55, 85], unknown: null })[level(score)];
/** Sleep needed tonight: the own goal, a third of what was missing on average in the last 7 nights, and up to half an hour after a hard day. */
export function sleepNeed(goal, nights, effort) { const v = nights.slice(-7).filter(Boolean).map((n) => Math.max(0, goal - n.asleep)), debt = v.length ? v.reduce((a, b) => a + b, 0) / v.length : 0, extra = Math.min(45, Math.round(debt / 3)), hard = effort > 60 ? Math.round(((effort - 60) / 40) * 30) : 0; return { need: goal + extra + hard, goal, extra, hard, debt: Math.round(debt) }; }
export const sleepScore = (night, need) => (night ? Math.min(100, Math.round((100 * night.asleep) / need)) : null);
/** How far bedtimes lie apart in the last 7 nights, in minutes. */
export function rhythm(nights) { const v = nights.slice(-7).filter(Boolean).map((n) => { const d = new Date(n.start * 1000); return ((d.getHours() * 60 + d.getMinutes() + 720) % 1440); }); if (v.length < 4) return null; const m = med(v); return Math.round(med(v.map((x) => Math.abs(x - m))) * 1.4826); }
/** Two groups of numbers: how far their means lie apart, and whether chance would easily do that too. Says nothing below 5 in each. */
export function compare(has, not) { const mean = (v) => v.reduce((a, b) => a + b, 0) / v.length, noise = (v) => v.reduce((a, x) => a + (x - mean(v)) ** 2, 0) / (v.length - 1) / v.length, enough = has.length >= 5 && not.length >= 5, by = enough ? mean(has) - mean(not) : 0; return { n: has.length, others: not.length, by: enough ? by : null, a: has.length ? mean(has) : null, b: not.length ? mean(not) : null, sigma: enough ? Math.abs(by) / Math.max(1e-9, Math.sqrt(noise(has) + noise(not))) : 0 }; }
/** Journal: recovery on the mornings after a tag against the mornings after days without it. rows: [{tags, next}] */
export function effects(rows, tags) { return tags.map((t) => { const known = rows.filter((r) => r.next !== null), c = compare(known.filter((r) => r.tags.includes(t)).map((r) => r.next), known.filter((r) => !r.tags.includes(t)).map((r) => r.next)); return { tag: t, n: c.n, others: c.others, by: c.by === null ? null : Math.round(c.by), clear: c.by !== null && Math.abs(c.by) >= 3 && c.sigma > 2.5 }; }); }
/** What goes with a productive day: the wearer's own rating (1 to 5) on the third of the days with the most of something, against the third with the least. rows: [{rate, recovery, sleep, asleep, before}] */
export function productive(rows) {
  const v = rows.filter((r) => r.rate), thirds = (key, name) => { const k = v.filter((r) => r[key] !== null && r[key] !== undefined).sort((a, b) => a[key] - b[key]), n = Math.floor(k.length / 3), low = k.slice(0, n), high = n ? k.slice(-n) : [], apart = n && high[0][key] > low.at(-1)[key], c = compare(high.map((r) => r.rate), low.map((r) => r.rate)); return { key, name, from: n ? high[0][key] : null, to: n ? low.at(-1)[key] : null, ...c, clear: !!apart && c.by !== null && Math.abs(c.by) >= 0.3 && c.sigma > 2.5 }; };
  return { n: v.length, mean: v.length ? v.reduce((a, r) => a + r.rate, 0) / v.length : null, parts: [thirds('recovery', 'Recovery'), thirds('sleep', 'Sleep score'), thirds('asleep', 'Hours asleep'), thirds('before', 'Effort the day before')] };
}

// ---- sleep score: length, rhythm, calm. Own weights, not validated.
/** night: night(), need: minutes, spread: rhythm() or null. */
export function sleepIndex(night, need, spread) {
  if (!night) return null; const c = (x) => Math.min(1, Math.max(0, x)), share = night.asleep / need, calm = night.asleep / Math.max(1, night.inBed), parts = [{ key: 'long', name: 'Long enough', weight: 60, score: c((share - 0.4) / 0.6), value: Math.round(100 * Math.min(1, share)) }, { key: 'steady', name: 'Same time as usual', weight: 20, score: spread === null ? null : c((90 - spread) / 75), value: spread }, { key: 'calm', name: 'Without waking', weight: 20, score: c((calm - 0.7) / 0.25), value: Math.round(100 * calm) }];
  const known = parts.filter((p) => p.score !== null), w = known.reduce((a, p) => a + p.weight, 0); return { score: Math.round((100 * known.reduce((a, p) => a + p.weight * p.score, 0)) / w), parts, share: Math.round(100 * share), word: '' };
}

// ---- VO2max. Three ways, all of them estimates: nobody breathes into a mask here.
/** From the pulse alone: highest over resting pulse (Uth and others 2004: 15.3 for men, 2005: 14.5 for women). Made for well-trained people. */
export const vo2rest = (rest, max, sex) => (rest && max ? ({ m: 15.3, f: 14.5 }[sex] ?? 14.9) * (max / rest) : null);
/** What a steady piece of a workout cost, set against how hard the heart worked for it. Oxygen: equations of the American College of Sports Medicine for flat ground. Share of the pulse reserve = share of the oxygen reserve (Swain and Leutholtz 1997). */
export function vo2of(a, rest, max, kg) {
  if (!max || !a.curve) return null; const no = (why) => ({ v: null, why }), run = a.type === 'run', bike = a.type === 'cycle'; if (!run && !bike) return null; if (run && !a.km) return no('distance'); if (bike && !a.watts) return no('watts'); if (bike && !kg) return no('weight');
  const at = a.curve.slice(4).filter(Boolean), real = at.filter((m) => m.real).length; if (a.minutes < 14 || real < 0.5 * (a.minutes - 4)) return no('pulse'); const hr = at.reduce((q, m) => q + m.hr, 0) / at.length, x = (hr - rest) / (max - rest); if (x < 0.45) return no('easy'); if (x > 1) return no('hard');
  const s = a.strava; if (s?.moving && s.moving < 0.9 * (s.end - s.start)) return no('stops'); if (run && s?.climb && s.climb > 15 * a.km) return no('hills'); // 15 m up per km would shift the result by up to 7 %, as much as the range already allows
  const speed = run ? (a.km * 1000) / a.minutes : 0; if (run && speed < 100) return no('slow'); const v = (run ? 0.2 * speed : (10.8 * a.watts) / kg + 3.5) / x + 3.5; return v < 15 || v > 90 ? no('odd') : { v, x, hr, speed };
}
/** The best estimates up to now. days: with rest, max and acts. Newest last. */
export function fitness(days, person) {
  const sure = person.maxHr ? 2 : 10, list = days.flatMap((d) => d.acts.map((a) => ({ a, t: a.start, day: d.t0, kind: a.type === 'cycle' ? 'bike' : 'run', o: vo2of(a, d.rest.hr, d.max, person.kg) }))).filter((q) => q.o?.v), last = days.at(-1), one1 = (kind) => { const v = list.filter((q) => q.kind === kind && last.t0 - q.day <= 60 * 86400).slice(-5); if (!v.length) return null; const m = med(v.map((q) => q.o.v)), e = Math.hypot(0.07, sure / (last.max - last.rest.hr)); return { v: m, lo: m * (1 - e), hi: m * (1 + e), n: v.length }; };
  const p = last?.rest.known && last.max ? vo2rest(last.rest.hr, last.max, person.sex) : null, pulse = p ? { v: p, lo: p * 0.85, hi: p * 1.15, n: 1 } : null, run = one1('run'), bike = one1('bike'); return { run, bike, pulse, best: run ? 'run' : bike ? 'bike' : pulse ? 'pulse' : null, list };
}
// 5th to 95th percentile of measured VO2max on a treadmill, healthy adults in the USA (Kaminsky and others 2015, FRIEND registry, table 3)
const FRIEND = { p: [5, 10, 25, 50, 75, 90, 95], m: [[29, 32.1, 40.1, 48, 55.2, 61.8, 66.3], [27.2, 30.2, 35.9, 42.4, 49.2, 56.5, 59.8], [24.2, 26.8, 31.9, 37.8, 45, 52.1, 55.6], [20.9, 22.8, 27.1, 32.6, 39.7, 45.6, 50.7], [17.4, 19.8, 23.7, 28.2, 34.5, 40.3, 43], [16.3, 17.1, 20.4, 24.4, 30.4, 36.6, 39.7]], f: [[21.7, 23.9, 30.5, 37.6, 44.7, 51.3, 56], [19, 20.9, 25.3, 30.2, 36.1, 41.4, 45.8], [17, 18.8, 22.1, 26.7, 32.4, 38.4, 41.7], [16, 17.3, 19.9, 23.4, 27.6, 32, 35.9], [13.4, 14.6, 17.2, 20, 23.8, 27, 29.4], [13.1, 13.6, 15.6, 18.3, 20.8, 23.1, 24.1]] };
/** Better than how many per cent of people of the same age and sex. Null when it cannot be said. */
export function rankOf(v, age, sex) { const t = FRIEND[sex]?.[Math.floor(age / 10) - 2]; if (!v || !t || age < 20 || age > 79) return null; if (v <= t[0]) return 5; if (v >= t[6]) return 95; let k = 0; while (v > t[k + 1]) k++; return Math.round(FRIEND.p[k] + ((FRIEND.p[k + 1] - FRIEND.p[k]) * (v - t[k])) / (t[k + 1] - t[k])); }

// ---- is the training paying off? The last 7 days against the last 28, and what the body answers. Own steps, not validated, no forecast of injuries.
export function training(days) {
  const v = days.slice(-28), worn = v.filter((d) => d.recorded > 300 && d.effort.score !== null), mean = (q) => (q.length ? q.reduce((a, b) => a + b, 0) / q.length : null), load = (q) => mean(q.filter((d) => d.recorded > 300).map((d) => d.effort.points)); if (worn.length < 14) return { state: 'unknown', n: worn.length };
  const week = load(v.slice(-7)) ?? 0, month = load(v) ?? 0, ratio = month ? week / month : 0, rec = mean(v.slice(-7).map((d) => d.rec.score).filter((q) => q !== undefined && q !== null)), nights = (q, key) => { const n = q.map((d) => d.night).filter((x) => x && x.quality !== 'poor' && x[key]).map((x) => x[key]); return n.length >= 5 ? med(n) : null; }, now = days.slice(-14), old = days.slice(-42, -14), rest = [nights(old, 'rest'), nights(now, 'rest')], hrv = [nights(old, 'hrv'), nights(now, 'hrv')], dr = rest[0] && rest[1] ? rest[1] - rest[0] : 0, dh = hrv[0] && hrv[1] ? hrv[1] / hrv[0] - 1 : 0, up = dr <= -1 || dh >= 0.05, down = dr >= 1.5 || dh <= -0.07, body = up && down ? 'mixed' : up ? 'better' : down ? 'worse' : 'same';
  const state = month < 8 ? 'quiet' : ratio > 1.5 ? 'jump' : ratio > 1.1 && rec !== null && rec < 40 ? 'strain' : ratio < 0.5 ? 'pause' : ratio < 0.8 ? (rec !== null && rec >= 50 ? 'recover' : 'less') : body === 'worse' ? 'nopay' : body === 'mixed' ? 'mixed' : body === 'better' || ratio >= 1 ? 'productive' : 'level'; return { state, week, month, ratio, rec, dr, dh, body, n: worn.length };
}

// ---- learning sports: football, tennis or rowing look different for everybody, so the wearer's own corrections are the teacher.
/** What a workout looked like: shares of movement, strength, steps, pulse. Null without movement data. */
export function lookOf(a, min, rest, max) { const m = min.filter((q) => q.t >= a.start - 30 && q.t < a.end - 30 && q.mv); if (m.length < 8) return null; const n = m.length, kind = [1, 2, 3, 4, 5, 6].map((k) => m.filter((q) => q.mv === k).length / n), str = m.map((q) => (q.str ?? 0) / 15), sm = str.reduce((x, y) => x + y, 0) / n, sd = Math.sqrt(str.reduce((x, y) => x + (y - sm) ** 2, 0) / n), x = max ? m.filter(usable).map((q) => reserve(q.hr, rest, max)) : [], xm = x.length > 4 ? x.reduce((p, q) => p + q, 0) / x.length : null, xs = xm === null ? null : Math.sqrt(x.reduce((p, q) => p + (q - xm) ** 2, 0) / x.length); return { kind, str: sm, sd, steps: m.reduce((p, q) => p + q.steps, 0) / n / 180, x: xm, xs }; }
const far = (a, b) => Math.sqrt(a.kind.reduce((s, q, k) => s + (q - b.kind[k]) ** 2, 0) + 2.5 * (a.str - b.str) ** 2 + 2 * (a.sd - b.sd) ** 2 + (a.steps - b.steps) ** 2 + (a.x === null || b.x === null ? 0 : (a.x - b.x) ** 2 + 2 * (a.xs - b.xs) ** 2));
/** known: [{type, look}] named by the wearer. Gives {type, n} or null. A type counts from its second example on, and must be clearly nearer than every other one. */
export function guessType(look, known) { if (!look) return null; const by = {}; for (const k of known) if (k.look) (by[k.type] ??= []).push(far(look, k.look)); const v = Object.entries(by).map(([type, d]) => { d.sort((a, b) => a - b); return { type, n: d.length, d: d.length > 1 ? (d[0] + d[1]) / 2 : d[0] }; }).sort((a, b) => a.d - b.d); const [a, b] = v; return a && a.n >= 2 && a.d < 0.22 && (!b || a.d < 0.7 * b.d) ? { type: a.type, n: a.n } : null; }

// ---- training plan. Own rules, not tested on people: three weeks a little more, then an easier one. At most two hard sessions a week, never on neighbouring days when there is another way. The rest is easy.
const dateOf = (key) => { const [y, m, d] = key.split('-').map(Number); return new Date(y, m - 1, d, 12); };
export const addDays = (key, n) => { const d = dateOf(key); d.setDate(d.getDate() + n); return dayKey(d / 1000); };
export const weekday = (key) => (dateOf(key).getDay() + 6) % 7; // Monday is 0
export const monday = (key) => addDays(key, -weekday(key));
const weeks = (a, b) => Math.round((dateOf(monday(b)) - dateOf(monday(a))) / 604800000), five = (x, lo = 20, hi = 1e9) => Math.min(hi, Math.max(lo, Math.round(x / 5) * 5)), clip = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
export const ENDURE = ['run', 'cycle', 'swim'], EASY = [0.45, 0.65];
const MOST = (c) => ({ run: { long: ((km) => (km <= 6 ? 70 : km <= 12 ? 95 : km <= 25 ? 135 : 170))(c.race?.sport === 'run' ? c.race.km : 12), easy: 75, hard: 75 }, cycle: { long: 240, easy: 120, hard: 100 }, swim: { long: 75, easy: 60, hard: 60 } });
/** What a hard session is made of. x: share of the pulse reserve in the hard parts. */
function parts(type, min, k) {
  const n = (work, pause, lo, hi) => clip(Math.floor((min - 20) / (work + pause)), lo, hi); if (type === 'run') return k % 2 ? { reps: n(10, 3, 1, 3), work: 10, pause: 3, x: 0.8 } : { reps: n(4, 3, 2, 6), work: 4, pause: 3, x: 0.9 };
  if (type === 'cycle') return k % 2 ? { reps: n(5, 3, 2, 6), work: 5, pause: 3, x: 0.9 } : { reps: n(8, 3, 1, 4), work: 8, pause: 3, x: 0.85 }; return k % 2 ? { reps: clip(Math.floor((min - 12) / 4.9), 2, 8), meters: 200, work: 4.4, pause: 0.5, x: 0.8 } : { reps: clip(Math.floor((min - 12) / 2.7), 4, 16), meters: 100, work: 2.2, pause: 0.5, x: 0.85 };
}
/** Effort a session should give, on the scale of the band. Null for strength and for the event: that cannot be said before. */
export const planned = (s) => { if (!s.min || !ENDURE.includes(s.type) || s.kind === 'race') return null; const hard = s.reps ? s.reps * s.work : s.kind === 'hard' ? 0.4 * s.min : 0; return toEffort(hard * cost(s.x ?? 0.85) + Math.max(0, s.min - hard) * cost(s.kind === 'steady' ? 0.7 : 0.55)); };
/** One week. c: {goal: 'fit' | 'race', race: {name, date, sport, km}, days: [weekdays], n: {run, cycle, swim, strength}, minutes: of endurance a week at the start, start: a Monday}. Null outside the plan. */
export function planWeek(c, mon) {
  if (c.goal === 'own') { const last = c.list.at(-1)?.date, end = addDays(mon, 6); return !last || mon > last || weeks(c.start, mon) < 0 ? null : { w: weeks(c.start, mon), own: true, rest: false, left: weeks(mon, last), list: c.list.filter((s) => s.date >= mon && s.date <= end) }; } // a plan from somewhere else: as it was written
  const w = weeks(c.start, mon), left = c.goal === 'race' ? weeks(mon, c.race.date) : 99; if (w < 0 || left < 0) return null; const rest = w % 4 === 3, light = rest || left < 2, grow = left === 0 ? 0.5 : left === 1 ? 0.7 : Math.min(1.5, 1.1 ** Math.floor(w / 4)) * [1, 1.07, 1.14, 0.7][w % 4], n = { run: 0, cycle: 0, swim: 0, strength: 0, ...c.n }, all = ENDURE.reduce((a, k) => a + n[k], 0), main = c.goal === 'race' && n[c.race.sport] ? c.race.sport : ENDURE.reduce((a, k) => (n[k] > n[a] ? k : a), 'run');
  const list = ENDURE.flatMap((type) => Array.from({ length: n[type] }, () => ({ type, kind: 'easy' }))), free = (type) => list.find((s) => s.type === type && s.kind === 'easy'), set = (s, kind) => { if (s) s.kind = kind; return !!s; }; if (all >= 2 && left > 0) set(free(main), 'long');
  let hard = all >= 4 ? 2 : all >= 2 || (all === 1 && w % 2) ? 1 : 0; if (c.minutes < 120 && w < 3) hard = 0; if (light) hard = all < 2 ? 0 : Math.min(1, hard); const other = ENDURE.filter((k) => k !== main).sort((a, b) => n[b] - n[a]);
  if (hard && !set(free(main), 'hard')) set(free(other[0]) ?? free(other[1]), 'hard'); if (hard > 1 && !set(free(other[0]) ?? free(other[1]), 'hard') && n[main] >= 4) set(free(main), 'hard');
  const share = (s) => ({ run: 1, cycle: 1.3, swim: 0.8 })[s.type] * (s.kind === 'long' ? 1.6 : 1), sum = list.reduce((a, s) => a + share(s), 0), most = MOST(c); for (const [k, s] of list.entries()) { s.min = five((c.minutes * grow * share(s)) / sum, s.kind === 'hard' ? 30 : 20, most[s.type][s.kind]); if (s.kind === 'hard') Object.assign(s, parts(s.type, s.min, w + k)); }
  for (let k = 0; k < (left === 0 ? Math.min(1, n.strength) : n.strength); k++) list.push({ type: 'strength', kind: 'strength', min: light ? 30 : 45 });
  if (left === 0) list.splice(Math.max(1, c.days.filter((d) => d < weekday(c.race.date) - 1).length)); // week of the event: one session a day
  // days: the long one at the weekend, hard ones far from it and from each other, the rest where there is room
  const end = left === 0 ? weekday(c.race.date) : 9, open = c.days.filter((d) => d < end - 1), at = Array.from({ length: 7 }, () => []), gap = (a, b) => { const q = Math.abs(a - b); return Math.min(q, 7 - q); }, tough = () => at.flatMap((v, d) => (v.some((s) => ['hard', 'long'].includes(s.kind)) ? [d] : [])), put = (s, cost1) => { let best = null; for (const d of open) { const v = cost1(d) + (at[d].length > 1 ? 50 : 0); if (best === null || v < best[0]) best = [v, d]; } if (best) at[best[1]].push(s); };
  for (const s of list.filter((q) => q.kind === 'long')) put(s, (d) => (d >= 5 ? 6 - d : 9 - d)); for (const s of list.filter((q) => q.kind === 'hard')) put(s, (d) => { const g = Math.min(4, ...tough().map((q) => gap(q, d))); return [30, 12, 2, 0, 0][g] + d / 10; });
  for (const s of list.filter((q) => q.kind === 'easy')) put(s, (d) => 5 * at[d].length + (at[d].some((q) => q.type === s.type) ? 20 : 0) + (at[d].some((q) => q.kind === 'long') ? 3 : 0) + ((at[d - 1] ?? []).some((q) => q.type === s.type) || (at[d + 1] ?? []).some((q) => q.type === s.type) ? 1 : 0));
  for (const s of list.filter((q) => q.kind === 'strength')) put(s, (d) => 2 * at[d].length + (at[d].some((q) => q.type === 'strength') ? 20 : 0) + (at[d].some((q) => q.kind === 'long') ? 6 : 0) + ((at[(d + 1) % 7]).some((q) => ['hard', 'long'].includes(q.kind)) ? 3 : 0) + ([at[d - 1], at[d + 1]].some((v) => v?.some((q) => q.type === 'strength')) ? 4 : 0));
  if (left === 0) at[end].push({ type: c.race.sport, kind: 'race', min: null, km: c.race.km, name: c.race.name });
  const near = (s, date) => { const q = c.goal === 'race' && s.kind !== 'race' ? Math.round((dateOf(c.race.date) - dateOf(date)) / 86400000) : 9; return q > 3 ? s : q < 2 || s.type === 'strength' ? null : { type: s.type, kind: 'easy', min: Math.min(30, s.min) }; }; // the last three days before the event: only short and easy, the day before nothing
  return { w, rest, left, list: at.flatMap((v, d) => { const date = addDays(mon, d); return v.map((s, k) => { const q = near(s, date); return q && { ...q, date, id: `${date}-${s.type}-${k}` }; }).filter(Boolean); }) };
}
/** All sessions from one day to another, with what the wearer changed. edits: {id: {off} | {to: date} | {as: true}}. */
export function planOf(c, a, b) { const out = [], e = c.edits ?? {}; for (let m = addDays(monday(a), -7); m <= addDays(monday(b), 7); m = addDays(m, 7)) for (const s of planWeek(c, m)?.list ?? []) { const q = e[s.id], o = { ...s, date: q?.to ?? s.date, moved: !!q?.to, off: !!q?.off, as: !!q?.as }; if (o.date >= a && o.date <= b && (o.moved || !c.from || s.date >= c.from)) out.push(o); } return out.sort((x, y) => (x.date < y.date ? -1 : x.date > y.date ? 1 : 0)); }
/** The session of today, fitted to how recovered the wearer is. Studies that steer by variability do the same: a low morning makes a hard day easy, a second one a day off. Never makes it harder. */
export function adapted(s, { level: now, before = null, ill = false }) {
  if (s.kind === 'race' || s.as || s.off) return { ...s, why: null }; const drop = (why) => ({ ...s, kind: 'rest', min: 0, km: undefined, title: undefined, how: undefined, reps: undefined, was: s, why }); if (ill) return drop('ill'); if (now !== 'low') return { ...s, why: null }; if (before === 'low') return drop('low2');
  if (['walk', 'yoga'].includes(s.type)) return { ...s, why: null }; const less = { ...s, title: undefined, how: undefined, reps: undefined, was: s, why: 'low' };
  return s.type === 'strength' ? { ...less, min: 30, light: true } : { ...less, kind: 'easy', min: s.min ? five(0.7 * s.min, 15) : null, km: s.km ? Math.round(7 * s.km) / 10 : undefined };
}
const SAME = { run: ['run'], cycle: ['cycle'], swim: ['swim'], strength: ['strength', 'hiit'] };
/** Which workout belongs to which session of the same day: the sport decides, each workout counts once. Gives a list as long as list, with null for not done. */
export function doneBy(list, acts) { const used = new Set(); return list.map((s) => { const a = acts.find((q) => !used.has(q) && (SAME[s.type] ?? [s.type]).includes(q.type)); if (a) used.add(a); return a ?? null; }); }
/** What a plan can start from: the last 4 weeks. */
export function usual(days) { const v = days.slice(-28).flatMap((d) => d.acts), n = (k) => Math.min(6, Math.round(v.filter((a) => SAME[k].includes(a.type)).length / 4)), m = v.filter((a) => ENDURE.includes(a.type)).reduce((q, a) => q + a.minutes, 0) / 4; return { run: n('run'), cycle: n('cycle'), swim: n('swim'), strength: n('strength'), minutes: Math.round(m / 10) * 10 }; }
/** What Claude may know of it: everything that is still to come, at most eight weeks of a plan without an end. */
export const planOut = (c, today) => ({ goal: c.goal, name: c.name ?? null, event: ((e) => e && { name: e.name, date: e.date, sport: e.sport ?? null, km: e.km ?? null })(eventOf(c)), sessions: planOf(c, today, addDays(today, c.goal === 'fit' ? 55 : 400)).filter((s) => !s.off).slice(0, 400).map((s) => ({ date: s.date, type: s.type, kind: s.kind, minutes: s.min ?? null, km: s.km ?? null, title: s.title ?? null, how: s.how ?? null, effort: planned(s) })) });
export const eventOf = (c) => (c.goal === 'race' ? c.race : (c.event ?? null));

// ---- a plan from somewhere else: from Claude, a file, or a table
export const PLAN_SPORTS = ['run', 'cycle', 'swim', 'strength', 'walk', 'hike', 'row', 'yoga', 'hiit', 'football', 'basketball', 'tennis', 'climb', 'dance', 'sport'], PLAN_KINDS = ['easy', 'steady', 'long', 'hard', 'race'];
const WORDS = [[/strength|gym|weight|kraft/i, 'strength'], [/swim|schwimm|kraul/i, 'swim'], [/cycl|\bbik|\bride|\brad/i, 'cycle'], [/walk|spazier/i, 'walk'], [/hik|wander/i, 'hike'], [/\brow|ruder/i, 'row'], [/yoga|mobil|stretch|dehn/i, 'yoga'], [/hiit|crossfit/i, 'hiit'], [/football|soccer|fu(ß|ss)ball/i, 'football'], [/basketball/i, 'basketball'], [/tennis/i, 'tennis'], [/climb|boulder|kletter/i, 'climb'], [/danc|tanz/i, 'dance'], [/run|jog|lauf/i, 'run']];
const HOW_HARD = [[/\brace\b(?!\s*-?pace)|wettkampf/i, 'race'], [/hard|interval|threshold|tempo|\bkey\b|\btest\b|vo2|sprint|schwelle|hart/i, 'hard'], [/\blong|\blang/i, 'long'], [/steady|moderate|mittel|zügig/i, 'steady'], [/easy|recover|locker|regener|ruhig|leicht/i, 'easy']], find1 = (list, v) => list.find(([q]) => q.test(v))?.[1];
const plain = (v, n) => (typeof v === 'string' ? v.replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, ' ').trim().slice(0, n) : ''), number = (v) => { const q = typeof v === 'number' ? v : parseFloat(String(v ?? '').replace(',', '.')); return Number.isFinite(q) && q > 0 ? q : null; };
const theDate = (v) => { let q = String(v ?? '').trim(), m; if ((m = q.match(/^(\d{1,2})\.(\d{1,2})\.(\d{4})$/))) q = `${m[3]}-${m[2].padStart(2, '0')}-${m[1].padStart(2, '0')}`; return /^\d{4}-\d\d-\d\d$/.test(q) && addDays(q, 0) === q ? q : null; };
const theKm = (v) => { const q = number(v); return q === null ? null : /\d\s*m\b/i.test(String(v)) ? q / 1000 : q; }, theMin = (v) => { const q = number(v); return q === null ? null : /\d\s*(h|std)/i.test(String(v)) ? q * 60 : q; };
function rows(text) { // a table with a line of names, separated by comma, semicolon or tab
  const lines = text.split(/\r?\n/).filter((l) => l.trim()), sep = ['\t', ';', ','].find((c) => lines[0]?.includes(c)); if (!sep || lines.length < 2) return []; const cells = (l) => { const o = ['']; let q = false; for (const c of l) { if (c === '"') q = !q; else if (c === sep && !q) o.push(''); else o[o.length - 1] += c; } return o.map((v) => v.trim()); };
  const NAMES = [[/date|datum/i, 'date'], [/sport|type|\bart\b|diszipl/i, 'sport'], [/kind|intens|effort/i, 'kind'], [/min|dur|dauer|zeit/i, 'minutes'], [/km|dist/i, 'km'], [/tit(le|el)|name|session|workout|einheit/i, 'title'], [/how|detail|desc|note|notiz|beschreib/i, 'how']], head = cells(lines[0]).map((v) => find1(NAMES, v)); return head.includes('date') ? lines.slice(1).map((l) => Object.fromEntries(cells(l).map((v, k) => [head[k] ?? `x${k}`, v]))) : [];
}
/** v: text (JSON, also inside an answer of Claude, or a table) or an object. Takes loorp's own form and that of the older project baseline. Gives {name, event, list, out, past} or null. out: lines that could not be read. */
export function readPlan(v, today) {
  let o = v; if (typeof v === 'string') { const a = v.indexOf('{'), b = v.lastIndexOf('}'); o = null; if (a >= 0 && b > a) try { o = JSON.parse(v.slice(a, b + 1)); } catch { /* then perhaps a table */ } o ??= { sessions: rows(v.replace(/^\ufeff/, '')) }; }
  if (!o || typeof o !== 'object') return null; const all = (Array.isArray(o.sessions) ? o.sessions : Array.isArray(o.weeks) ? o.weeks.flatMap((w) => w?.sessions ?? []) : []).filter((s) => s && typeof s === 'object').slice(0, 1000), list = [], seen = {}; let out = 0, past = 0;
  for (const s of all) {
    const date = theDate(s.date), said = [s.sport, s.type, s.title].filter((q) => typeof q === 'string').join(' '), hard = [s.kind, s.intensity, s.title].filter((q) => typeof q === 'string').join(' '); if (/\brest\b|ruhetag/i.test(`${s.sport} ${s.kind} ${s.intensity}`)) continue; const type = PLAN_SPORTS.includes(s.sport ?? s.type) ? (s.sport ?? s.type) : (find1(WORDS, said) ?? (said ? 'sport' : null)); if (!date || !type || date > addDays(today, 400)) { out++; continue; } if (date < today) { past++; continue; }
    const min = theMin(s.minutes ?? s.min ?? s.durationMin), km = theKm(s.km ?? s.distance), kind = PLAN_KINDS.includes(s.kind) ? s.kind : (find1(HOW_HARD, hard) ?? 'steady'), key = `${date}-${type}`, n = (seen[key] = (seen[key] ?? -1) + 1); if (n > 3 || list.length >= 400) { out++; continue; }
    list.push({ id: `own-${key}-${n}`, date, type, kind: type === 'strength' && kind !== 'race' ? 'strength' : kind, min: min ? clip(Math.round(min), 5, 720) : null, km: km ? Math.min(500, Math.round(km * 100) / 100) : null, title: plain(s.title, 80) || null, how: plain(s.how ?? s.details, 500) || null, x: undefined });
  }
  if (!list.length) return null; list.sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0)); const e = o.event ?? (o.meta?.raceDate ? { name: o.meta.raceName, date: o.meta.raceDate } : null), when = theDate(e?.date); return { name: plain(o.name ?? o.meta?.name, 80) || 'Training plan', event: when && when >= today ? { name: plain(e.name, 40) || 'the event', date: when } : null, list, out, past };
}
/** What the wearer should know before taking over a plan. u: usual(). Gives [[code, number]]. */
export function planCheck(list, u) {
  const by = new Map(); for (const s of list) { const m = monday(s.date), w = by.get(m) ?? { min: 0, hard: 0, days: new Set() }; if (s.type !== 'strength') w.min += s.min ?? 0; if (['hard', 'race'].includes(s.kind)) w.hard++; w.days.add(s.date); by.set(m, w); } const v = [...by].sort((a, b) => (a[0] < b[0] ? -1 : 1)).map(([, w]) => w), full = v.slice(0, 2).reduce((a, w) => Math.max(a, w.min), 0), out = [];
  if (u.minutes && full > 1.3 * u.minutes) out.push(['more', Math.round(full)]); let jump = 0; for (let k = 2; k < v.length; k++) { const before = Math.max(v[k - 1].min, v[k - 2].min); if (before && v[k].min > 1.3 * before && v[k].min - before > 45) jump = Math.max(jump, Math.round(100 * (v[k].min / before - 1))); } if (jump) out.push(['jump', jump]); if (v.some((w) => w.hard > 3)) out.push(['hard', Math.max(...v.map((w) => w.hard))]); const seven = v.filter((w) => w.days.size > 6).length; if (seven) out.push(['rest', seven]); return out;
}

// ---- for other apps
const iso = (t) => { const d = new Date(t * 1000), o = -d.getTimezoneOffset(), z = (n) => String(Math.floor(Math.abs(n))).padStart(2, '0'); return `${dayKey(t)}T${z(d.getHours())}:${z(d.getMinutes())}:${z(d.getSeconds())}${o < 0 ? '-' : '+'}${z(o / 60)}:${z(o % 60)}`; };
/** Up to where minutes can be handed on: not into a sleep that may still go on, so that every night comes in one piece. */
export function until(min) { if (!min.length) return null; const last = min.at(-1).t + 60, s = sleeps(min).at(-1); return s && last - s.at(-1).t < 3660 ? s[0].t : last; }
/** Minutes from `from` to `to` in the shape Apple Health knows: pulse every 5 minutes, every minute in a workout; sleep as stretches; one resting pulse a night; variability every 15 minutes of sleep. Only clear minutes. */
export function healthPiece(min, from, to, acts = []) {
  const v = min.filter((m) => m.t >= from && m.t < to), mean = (q, k) => Math.round(q.reduce((a, m) => a + m[k], 0) / q.length), group = (list, sec, least, k) => { const o = new Map(); for (const m of list) { const g = Math.floor(m.t / sec(m)) * sec(m); if (!o.has(g)) o.set(g, []); o.get(g).push(m); } return [...o].filter(([, q]) => q.length >= least(q[0])).map(([, q]) => ({ v: mean(q, k), t: iso(q[0].t) })); }, busy = (m) => acts.some((a) => m.t >= a.start - 30 && m.t < a.end);
  const heart = group(v.filter(usable), (m) => (busy(m) ? 60 : 300), (m) => (busy(m) ? 1 : 2), 'hr'), sleep = [], rest = [], hrv = [];
  for (const s of sleeps(v)) { const n = night(s); if (!n) continue; let a = s[0].t; s.forEach((m, k) => { const next = s[k + 1]; if (next && next.t - m.t <= 330) return; if (m.t + 60 - a >= 300) sleep.push({ s: iso(a), e: iso(m.t + 60) }); if (next) a = next.t; }); if (n.rest && s.length >= 180) rest.push({ v: Math.round(n.rest), t: iso(n.end - 60) }); hrv.push(...group(s.filter((m) => usable(m) && m.hrv > 0), () => 900, () => 5, 'hrv')); }
  return { from: iso(from), to: iso(to), heart, sleep, rest, hrv };
}
const xml = (s) => String(s).replace(/[<>&"]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' })[c]);
/** One workout as a TCX file, for Strava, Garmin Connect and others. No place, because the band has none. The format insists on calories: 0 stands for not known. */
export function tcx(a) {
  const z = (t) => new Date(t * 1000).toISOString().replace('.000', ''), beat = (tag, v) => (v ? `<${tag}><Value>${Math.round(v)}</Value></${tag}>` : '');
  return `<?xml version="1.0" encoding="UTF-8"?>\n<TrainingCenterDatabase xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"><Activities><Activity Sport="${{ run: 'Running', cycle: 'Biking' }[a.type] ?? 'Other'}"><Id>${z(a.start)}</Id><Lap StartTime="${z(a.start)}"><TotalTimeSeconds>${a.end - a.start}</TotalTimeSeconds><DistanceMeters>${a.km ? Math.round(a.km * 1000) : 0}</DistanceMeters><Calories>0</Calories>${beat('AverageHeartRateBpm', a.avg)}${beat('MaximumHeartRateBpm', a.top)}<Intensity>Active</Intensity><TriggerMethod>Manual</TriggerMethod><Track>${a.curve.map((m, k) => `<Trackpoint><Time>${z(a.start + 60 * k)}</Time>${m?.real ? beat('HeartRateBpm', m.hr) : ''}</Trackpoint>`).join('')}</Track><Notes>${xml(`loorp, ${a.type}`)}</Notes></Lap></Activity></Activities></TrainingCenterDatabase>\n`;
}
/** One row per day, from what forClaude gives. */
export function daysCsv(o) { const k = ['date', 'recovery', 'effort', 'sleep_score', 'asleep_min', 'fell_asleep', 'woke_up', 'hrv_ms', 'resting_pulse', 'skin_c', 'steps'], q = (v) => (v === null || v === undefined ? '' : /[",\n]/.test(v) ? `"${String(v).replace(/"/g, '""')}"` : v); return `${[...k, 'journal', 'workouts'].join()}\n${o.days.map((d) => [...k.map((c) => d[c]), d.tags?.join('; '), d.workouts.map((w) => `${w.type} ${w.start} ${w.minutes} min`).join('; ')].map(q).join()).join('\n')}\n`; }

// ---- for Claude: one value per day, no single minutes, no free notes
const r1 = (v) => (v === null || v === undefined || !Number.isFinite(v) ? null : Math.round(v * 10) / 10), hhmm = (t) => { const d = new Date(t * 1000); return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`; };
export const CAVEATS = ['Made by loorp, a self-built wrist band. It is no medical device and none of its scores has been tested on people.', 'recovery (1 to 99) and sleep_score (0 to 100) are own formulas. An ordinary night gives a recovery of about 60.', 'effort (0 to 100) comes from the pulse, so strength training counts too little. The band cannot be worn for swimming: there it comes from how hard it felt.', 'vo2max is an estimate from pulse with speed or power, not a measurement.', 'Workout types with sure "low" are not known. asleep counts lying still, so quiet time awake is in it. There are no sleep stages.', 'Compare values only with the same person. Do not draw medical conclusions from them.'];
export function forClaude({ person, days, journal = [], battery: b = null, watch = null, strava = false, plan = null, now: t }) {
  if (days.some((d) => d.acts.some((a) => a.strava))) throw new Error('Values from Strava do not go to Claude.'); // the page works out the days again without them
  const f = fitness(days, person), tr = training(days), vo = (q) => q && { value: r1(q.v), low: r1(q.lo), high: r1(q.hi), from_workouts: q.n }, show = days.slice(-90).filter((d) => d.recorded || d.acts.length || journal.some((j) => j.d === dayKey(d.t0))), last = days.at(-1);
  return { format: 'loorp-claude-1', made_at: new Date(t * 1000).toISOString(), person: person.name, made_up_data: !!person.demo, about: { age: person.birthYear ? new Date(t * 1000).getFullYear() - person.birthYear : null, sex: { m: 'male', f: 'female' }[person.sex] ?? null, weight_kg: person.kg ?? null, highest_pulse: last?.max ?? null, highest_pulse_is: person.maxHr ? 'entered' : 'estimated from age', sleep_goal_min: person.sleepGoal }, notes: strava ? [...CAVEATS, 'Strava is connected to the app. What comes from there is left out here, because its rules do not allow passing it on. So workouts can be missing, and effort can be lower than on the screen.'] : CAVEATS,
    fitness: { best_from: f.best, running: vo(f.run), bike: vo(f.bike), pulse_only: f.pulse && { value: r1(f.pulse.v), low: r1(f.pulse.lo), high: r1(f.pulse.hi) }, apple_watch: watch && { value: watch.v, date: dayKey(watch.t) } }, training: { state: tr.state, last_7_days_against_28: tr.ratio === undefined ? null : r1(tr.ratio), resting_pulse_change: r1(tr.dr), hrv_change_percent: tr.dh === undefined ? null : Math.round(100 * tr.dh) }, plan: plan && planOut(plan, dayKey(t)), battery: b && { percent: b.now, days_left: b.left.map(r1), measured: b.from !== 'calculated' },
    days: show.map((d) => { const n = d.night, j = journal.find((x) => x.d === dayKey(d.t0)); return { date: dayKey(d.t0), recovery: d.rec.score ?? null, effort: d.recorded ? d.effort.score : null, sleep_score: d.sleep, asleep_min: n?.asleep ?? null, needed_min: n ? d.need.need : null, fell_asleep: n ? hhmm(n.start) : null, woke_up: n ? hhmm(n.end) : null, hrv_ms: r1(n?.hrv), resting_pulse: r1(n?.rest), skin_c: r1(n?.temp), night_recording: n?.quality ?? null, steps: d.recorded ? d.steps : null, tags: j ? j.tags : null, productive_1_to_5: j?.rate ?? null, workouts: d.acts.map((a) => ({ type: a.type, sure: { yours: 'named by the wearer', learned: 'learned from the wearer' }[a.sure] ?? a.sure, start: hhmm(a.start), end: hhmm(a.end), minutes: a.minutes, effort: a.effort, effort_from: a.effort === null ? null : { feel: 'how hard it felt', pulse: 'average pulse, not from the band' }[a.by] ?? 'pulse from the band', average_pulse: a.avg, highest_pulse: a.top, km: r1(a.km), watts: a.watts ?? null, vo2max: r1(vo2of(a, d.rest.hr, d.max, person.kg)?.v) })) }; }) };
}
/** The same as text to paste or share, the last n days. */
export function claudeText(o, n = 30, ask = 'Please look at my values with me: what stands out, what goes together, and what could I try next? Ask me if something is missing.') {
  const c = (v) => (v === null || v === undefined ? '' : String(v)), row = (v) => `| ${v.map(c).join(' | ')} |`, days = o.days.slice(-n), ft = o.fitness[{ run: 'running', bike: 'bike', pulse: 'pulse_only' }[o.fitness.best_from]];
  return [ask, '', `Here are my last ${days.length} days from loorp, a self-built wrist band${o.made_up_data ? ' (made-up sample data)' : ''}.`, '', `Age ${c(o.about.age) || 'not given'}, ${o.about.sex ?? 'sex not given'}, highest pulse ${c(o.about.highest_pulse) || 'not known'} (${o.about.highest_pulse_is}). VO2max ${ft ? `${ft.value} (${ft.low} to ${ft.high})` : 'not known'}. Training: ${o.training.state}.`, ...(o.plan?.sessions.length ? ['', `Training plan${o.plan.event ? ` for ${o.plan.event.name || 'an event'}${o.plan.event.km ? `, ${o.plan.event.km} km` : ''}, on ${o.plan.event.date}` : ''}, next two weeks: ${o.plan.sessions.filter((q) => q.date <= addDays(o.plan.sessions[0].date, 13)).map((q) => `${q.date} ${q.kind === q.type ? q.type : `${q.kind} ${q.type}`}${q.minutes ? ` ${q.minutes} min` : ''}`).join(', ') || 'nothing'}.`] : []), '', 'Good to know:', ...o.notes.map((q) => `- ${q}`), '', row(['date', 'recovery', 'effort', 'sleep score', 'asleep min', 'needed min', 'asleep from', 'to', 'HRV ms', 'resting pulse', 'steps', 'productive 1-5', 'journal', 'workouts']), row(Array(14).fill('---')), ...days.map((d) => row([d.date, d.recovery, d.effort, d.sleep_score, d.asleep_min, d.needed_min, d.fell_asleep, d.woke_up, d.hrv_ms, d.resting_pulse, d.steps, d.productive_1_to_5, d.tags?.join(', ').replace(/\|/g, '/'), d.workouts.map((w) => `${w.type} ${w.minutes} min effort ${c(w.effort) || '?'}${w.km ? ` ${w.km} km` : ''}${w.watts ? ` ${w.watts} W` : ''}`).join('; ')]))].join('\n');
}

// ---- battery of the band
/** Calculated, not measured: days from full to empty and hours from empty to full (docs/reports/battery.md, sim/thermal.txt: 3.5 to 4.6 h, 7.3 h on a weak USB socket). The band switches itself off at 3.35 V, that is about 2 %. */
export const CELL = { days: [8, 17], hours: [3.5, 7], off: 2 };
/** Stretches on the charger, from the stored minutes. min: sorted. */
export function charges(min) { const o = []; for (const m of min) { if (!(m.flags & F.CHARGING) || m.t === null) continue; const a = o.at(-1); if (a && m.t - a.end <= 600) a.end = m.t + 60; else o.push({ start: m.t, end: m.t + 60 }); } return o.filter((c) => c.end - c.start >= 180); }
/**
 * How full, how fast it empties, how long it lasts. list: readings [{t, pct, chg}] sorted, ch: charges(), t: now.
 * from: 'this' = measured since the last charge, 'before' = measured on earlier charges, 'calculated' = nothing measured yet.
 * The percentage comes from the voltage of the cell, so single per cents mean little: a measurement needs half a day and 4 %.
 */
export function battery(list, ch, t) {
  const r = list.filter((q) => q.pct > 0 && q.t <= t + 60); if (!r.length) return null; const last = r.at(-1), runs = [];
  for (const q of r) { const a = runs.at(-1)?.at(-1); if (!a || q.chg || a.chg || q.pct > a.pct + 3 || ch.some((c) => c.start < q.t && c.end > a.t)) runs.push([]); runs.at(-1).push(q); }
  const speed = (v) => { const d = (v.at(-1).t - v[0].t) / 86400, drop = v[0].pct - v.at(-1).pct; return !v[0].chg && d >= 0.5 && drop >= 4 ? { use: drop / d, drop, d } : null; }, cur = speed(runs.at(-1)), old = runs.slice(0, -1).map(speed).filter((q) => q && q.d >= 1).slice(-4);
  let use, lo, hi, from; if (cur && (cur.drop >= 15 || !old.length)) { const e = Math.min(0.6, Math.hypot(3 / cur.drop, 0.15)); use = cur.use; lo = use * (1 - e); hi = use * (1 + e); from = 'this'; } else if (old.length) { use = med(old.map((q) => q.use)); lo = Math.min(use * 0.8, ...old.map((q) => q.use)); hi = Math.max(use * 1.2, ...old.map((q) => q.use)); from = 'before'; } else { [lo, hi] = [100 / CELL.days[1], 100 / CELL.days[0]]; use = (lo + hi) / 2; from = 'calculated'; }
  const age = (t - last.t) / 86400, room1 = Math.max(0, last.pct - CELL.off), left = [hi, lo].map((u) => Math.max(0, room1 / u - age)), stale = ch.some((c) => c.end > last.t + 300 && !last.chg) || (last.chg && age > 1 / 96), o = { pct: last.pct, at: last.t, mv: last.mv ?? 0, charging: !!last.chg, stuck: !!last.stuck, stale, use, from, left, empty: last.t + (room1 / use) * 86400, whole: [(100 - CELL.off) / hi, (100 - CELL.off) / lo], now: last.chg || stale ? last.pct : Math.max(CELL.off, Math.round(last.pct - use * age)), full: null, last: ch.at(-1) ?? null };
  if (last.chg) { let k = r.length - 1; while (k > 0 && r[k - 1].chg && !ch.some((c) => c.end > r[k - 1].t && c.end < r[k].t)) k--; const h = (last.t - r[k].t) / 3600, gain = last.pct - r[k].pct, miss = 100 - last.pct; o.full = h >= 0.15 && gain >= 4 ? { hours: [(miss * h) / gain, (1.5 * miss * h) / gain], from: 'this' } : { hours: CELL.hours.map((q) => (q * miss) / 100), from: 'calculated' }; } // it fills more slowly at the end
  return o;
}
/** Does the battery need the wearer? null, or {kind: 'now' | 'night' | 'soon'}. h: hour of the day. */
export function batteryCall(b, h) { if (!b || b.charging || b.stale) return null; if (b.now <= 10) return 'now'; const night = (h >= 17 ? 24 - h : -h) + 9; if ((h >= 17 || h < 3) && b.left[0] * 24 < night) return 'night'; return b.now <= 25 || b.left[0] < 1.5 ? 'soon' : null; }

// ---- live view
/**
 * The green light, 25 readings a second, as a wave to look at. Less light comes back when the blood arrives, so the wave is turned over. Slow drift (below 0.5 Hz) and fine noise (above 5 Hz) are taken out,
 * and the size follows the strongest beat of the last seconds. Only for the picture and the flash of a beat: pulse and variability come from the band.
 */
export class Wave {
  out = []; beats = []; #x = null; #hp = 0; #lp = 0; #env = 0; #t = null; #seen = 0;
  /** ms: clock of the band. Returns the time of a beat, or null. hr: pulse from the band, 0 if not known. */
  push(ms, light, hr = 0) {
    const v = -light, gap = this.#t === null ? 0 : ms - this.#t; if (this.#x === null || gap > 400 || gap < 0) { this.#x = v; this.#hp = this.#lp = 0; this.#env = 0; this.#seen = 0; if (gap < 0) { this.out = []; this.beats = []; } else if (gap) this.out.push([ms - 1, null]); }
    this.#t = ms; const step = v - this.#x; this.#x = v; if (this.#env && this.#seen > 50 && Math.abs(step) > 6 * this.#env) this.#hp = 0; else this.#hp = 0.888 * (this.#hp + step); // a sudden step is the band changing its light, not blood
    this.#lp += 0.557 * (this.#hp - this.#lp); const m = Math.abs(this.#lp); this.#env = m > this.#env ? this.#env + (this.#env ? 0.3 : 1) * (m - this.#env) : this.#env * 0.99; this.#seen++;
    const o = this.out; o.push([ms, this.#env ? Math.max(-1.3, Math.min(1.3, this.#lp / this.#env)) : 0, this.#lp]); while (o.length > 260) o.shift();
    const n = o.length; if (n < 4 || this.#seen < 25) return null; const [a, b, c] = [o[n - 3], o[n - 2], o[n - 1]]; if (a[1] === null || b[1] === null || !(b[2] > a[2] && b[2] >= c[2] && b[1] > (hr ? 0.1 : 0.35))) return null;
    const last = this.beats.at(-1), wait = hr ? Math.max(200, 0.58 * (60000 / hr)) : 330; if (last && b[0] - last < wait) return null; let low = 0; for (let k = n - 3; k > 0 && o[k][1] !== null && (!last || o[k][0] > last) && b[0] - o[k][0] < 1500; k--) low = Math.min(low, o[k][1]); if (b[1] - low < 0.6) return null; // a beat stands out from the valley before it
    const t = b[0] + ((0.5 * (a[2] - c[2])) / (a[2] - 2 * b[2] + c[2])) * (c[0] - b[0]); this.beats.push(t); while (this.beats.length > 60) this.beats.shift(); return t;
  }
  /** The wave at one moment, between the readings too. Null where nothing was read. */
  at(ms) { const o = this.out; let a = 0, b = o.length - 1; if (b < 1 || ms < o[0][0] || ms > o[b][0]) return null; while (b - a > 1) { const m = (a + b) >> 1; if (o[m][0] <= ms) a = m; else b = m; } const p = o[a], q = o[b]; return p[1] === null || q[1] === null || q[0] - p[0] > 400 ? null : p[1] + ((q[1] - p[1]) * (ms - p[0])) / (q[0] - p[0] || 1); }
  /** Times between the last beats in ms, without gaps and missed beats. */
  between(n = 30) { const b = this.beats, o = []; for (let k = Math.max(1, b.length - n); k < b.length; k++) { const d = b[k] - b[k - 1]; if (d > 270 && d < 1700) o.push(d); } const m = o.length ? med(o) : 0; return o.filter((d) => Math.abs(d - m) < 0.35 * m); }
}
/** Zone 1 to 5 from half of the highest pulse on, 0 below. */
export const zoneOf = (hr, max) => (!max || !hr ? 0 : hr < 0.5 * max ? 0 : Math.min(5, Math.floor((hr / max - 0.5) * 10 + 1e-9) + 1));
/** What happened since the live view was opened. One reading a second; missing seconds count as nothing, not as rest. */
export class Session {
  constructor(t, rest, max) { Object.assign(this, { start: t, rest, max, last: null, points: 0, sum: 0, n: 0, top: 0, zones: [0, 0, 0, 0, 0], steps: 0, trail: [], walked: [] }); }
  add(t, hr, steps) {
    const d = this.last === null ? 0 : Math.min(3, Math.max(0, t - this.last)), w = this.walked.at(-1); this.last = t; if (w && steps >= w[1]) this.steps += steps - w[1]; this.walked.push([t, steps]); while (this.walked.length > 1 && t - this.walked[0][0] > 15) this.walked.shift();
    if (!this.trail.length || t > this.trail.at(-1)[0]) this.trail.push([t, hr || null]); while (this.trail.length > 1 && t - this.trail[0][0] > 600) this.trail.shift(); if (!hr || !d) return;
    this.sum += hr * d; this.n += d; this.top = Math.max(this.top, hr); const z = zoneOf(hr, this.max); if (z) this.zones[z - 1] += d; if (this.max) this.points += (cost(reserve(hr, this.rest, this.max)) * d) / 60;
  }
  get avg() { return this.n ? this.sum / this.n : null; } get effort() { return this.max ? toEffort(this.points) : null; }
  /** Steps a minute over the last 15 seconds, or null while there are too few to tell. */
  get cadence() { const a = this.walked[0], b = this.walked.at(-1); if (!a || b[0] - a[0] < 8 || b[1] < a[1]) return null; const c = ((b[1] - a[1]) * 60) / (b[0] - a[0]); return c < 40 ? null : Math.round(c); }
}

/** Whose minutes are these? Decides before anything is saved. band: what is stored about it, or undefined. log: {first, next} on the band. */
export function ownership(band, active, log) {
  if (!band) return { action: log.next > log.first ? 'ask-new' : 'take', from: log.next };
  const erased = log.next < band.next; // another memory chip, or a new start of the count
  return { action: band.owner === active ? 'sync' : 'ask-other', owner: band.owner, from: erased ? log.first : Math.max(band.next, log.first), run: band.run + (erased ? 1 : 0), lost: erased ? 0 : Math.max(0, log.first - band.next), fresh: log.next - (erased ? log.first : Math.max(band.next, log.first)) };
}

// ---- workouts from Apple Health: export.zip or export.xml. They stay apart from the band's own minutes.
const attr = (s, k) => s.match(new RegExp(`\\b${k}="([^"]*)"`))?.[1], when = (s) => { const m = s?.match(/^(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d) ([+-]\d\d)(\d\d)$/); return m ? Date.parse(`${m[1]}T${m[2]}${m[3]}:${m[4]}`) / 1000 : NaN; };
export function workoutFrom(xml) {
  const head = xml.slice(0, xml.indexOf('>') + 1), start = when(attr(head, 'startDate')), end = when(attr(head, 'endDate')); if (!(end > start)) return null;
  const stat = (id) => { const m = xml.match(new RegExp(`<WorkoutStatistics[^>]*HKQuantityTypeIdentifier${id}"[^>]*>`)); return m ? m[0] : ''; }, dist = xml.match(/<WorkoutStatistics[^>]*HKQuantityTypeIdentifierDistance\w+"[^>]*>/)?.[0] ?? '';
  return { id: `${start}-${end}-${attr(head, 'workoutActivityType')}`, type: (attr(head, 'workoutActivityType') ?? 'Other').replace('HKWorkoutActivityType', '').replace(/([a-z])([A-Z])/g, '$1 $2'), start, end, source: (attr(head, 'sourceName') ?? '').replace(/&amp;/g, '&'),
    pulse: +attr(stat('HeartRate'), 'average') || null, distance: +attr(dist, 'sum') || null, unit: attr(dist, 'unit') ?? null, watts: Math.round(+attr(stat('CyclingPower'), 'average')) || null, energy: +attr(stat('ActiveEnergyBurned'), 'sum') || null, energyUnit: attr(stat('ActiveEnergyBurned'), 'unit') ?? null };
}
export async function readWorkouts(stream, onWorkout, onVo2 = () => {}) { // an export can be gigabytes: never hold more than one workout
  const rd = stream.pipeThrough(new TextDecoderStream()).getReader(); let buf = '', n = 0;
  for (;;) {
    const { value, done } = await rd.read(); if (value) buf += value;
    for (;;) {
      const a = buf.search(/<Workout\s|<Record type="HKQuantityTypeIdentifierVO2Max"/); if (a < 0) { buf = buf.slice(-60); break; }
      const g = buf.indexOf('>', a); if (g < 0) { buf = buf.slice(a); break; }
      let z = g + 1; if (buf[a + 1] === 'R') { const x = buf.slice(a, z), t = when(attr(x, 'startDate')), v = +attr(x, 'value'); if (t && v > 10 && v < 100) onVo2({ t, v }); buf = buf.slice(z); continue; } if (buf[g - 1] !== '/') { const c = buf.indexOf('</Workout>', g); if (c < 0) { buf = buf.slice(a); break; } z = c + 10; }
      const w = workoutFrom(buf.slice(a, z)); if (w) { n++; onWorkout(w); } buf = buf.slice(z);
    }
    if (done) return n;
  }
}
export async function openHealthFile(file) {
  const head = new Uint8Array(await file.slice(0, 4).arrayBuffer()); if (!(head[0] === 0x50 && head[1] === 0x4b)) return file.stream();
  const size = Math.min(file.size, 70000), tail = new DataView(await file.slice(file.size - size).arrayBuffer()); let e = tail.byteLength - 22; while (e >= 0 && tail.getUint32(e, true) !== 0x06054b50) e--;
  if (e < 0) throw new Error('This ZIP file is damaged.');
  const count = tail.getUint16(e + 10, true), dir = new DataView(await file.slice(tail.getUint32(e + 16, true), tail.getUint32(e + 16, true) + tail.getUint32(e + 12, true)).arrayBuffer());
  for (let i = 0, p = 0; i < count; i++) {
    const nl = dir.getUint16(p + 28, true), name = new TextDecoder().decode(new Uint8Array(dir.buffer, p + 46, nl)), at = dir.getUint32(p + 42, true), packed = dir.getUint32(p + 20, true), how = dir.getUint16(p + 10, true);
    if (/(^|\/)(export|Export)\.xml$/.test(name) || (/\.xml$/.test(name) && !/cda/i.test(name) && count < 4)) {
      const l = new DataView(await file.slice(at, at + 30).arrayBuffer()), from = at + 30 + l.getUint16(26, true) + l.getUint16(28, true), part = file.slice(from, from + packed).stream();
      return how === 8 ? part.pipeThrough(new DecompressionStream('deflate-raw')) : part;
    }
    p += 46 + nl + dir.getUint16(p + 30, true) + dir.getUint16(p + 32, true);
  }
  throw new Error('No export.xml in this file.');
}
/** How well the band saw a workout: share of its minutes with a usable pulse. */
export function during(min, w) { const v = min.filter((m) => m.t >= w.start - 30 && m.t < w.end), g = v.filter(usable), all = Math.max(1, Math.round((w.end - w.start) / 60)); return { seen: Math.min(1, g.length / all), pulse: g.length / all >= 0.5 ? Math.round(g.reduce((a, m) => a + m.hr, 0) / g.length) : null }; }
export function csv(min) { return ['time,pulse,rmssd_ms,skin_c,steps,movement,strength,confidence,quality,asleep,charging,moving,time_source\n', ...min.map((m) => `${m.t ? new Date(m.t * 1000).toISOString() : ''},${m.hr || ''},${m.hrv || ''},${m.temp ?? ''},${m.steps},${['', 'still', 'other', 'walking', 'running', 'cycling', 'lifting'][m.mv ?? 0]},${m.str ?? ''},${m.conf},${kind(m)},${m.flags & F.ASLEEP ? 1 : 0},${m.flags & F.CHARGING ? 1 : 0},${m.flags & F.MOVING ? 1 : 0},${m.tq}\n`)]; }
/** Why the band refuses to be charged: CH_WHY_... in firmware/band/src/charge.h. */
export const WHY = ['', 'the cell is too warm. It goes on by itself when it is cool', 'the cell is too cold', 'the skin side is too warm. It goes on by itself when it is cool', 'a temperature sensor on the cell does not answer', 'the two sensors on the cell do not agree. One may have come off', 'the safety circuit has switched off', 'the USB voltage is too high. Use another charger', 'the contacts are dirty or wet. Clean and dry them', 'it took longer than 6 hours', 'the voltage of the cell is not right', 'the charging switch in the band is broken. Do not charge it any more', 'it is on a wrist. Take it off first', 'the charger did not start. Take the band off the head and put it back'];
/** These wait until the owner has looked at the band and says so. */
export const LOCKED = [5, 6, 10];
/** Answer of command 65. */
export function readDiag(b) {
  if (b.length < 27 || (b[0] !== 1 && b[0] !== 2)) return null; const v = new DataView(b.buffer, b.byteOffset, b.byteLength), t = (o) => { const x = v.getInt16(o, true); return x === -32768 ? null : x / 100; }, f = b[25];
  return { id: [...b.slice(1, 9)].reverse().map((x) => x.toString(16).padStart(2, '0')).join(''), cause: v.getUint32(9, true), restarts: b[13], cell_mv: v.getUint16(14, true), rect_mv: v.getUint16(16, true), skin: t(18), cell: t(20), noise: v.getUint16(22, true) / 1000, light: b[24], beats: b[26],
    motion: !!(f & 1), front: !!(f & 2), log: !!(f & 4), raw: !!(f & 8), thermistor: !!(f & 16), calibrated: !!(f & 32), heat: !!(f & 64), why: b.length > 27 && b[0] === 2 ? b[27] : 0, doing: b.length > 28 ? b[28] : 0 }; // doing: MOVE, the last 5 seconds
}
