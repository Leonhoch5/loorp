// loorp: everything that is calculated or decided, without a page or a database, so that it can be tested (node app/test.mjs).
// Times are unix seconds. A minute is {i, t, hr, hrv, temp, steps, conf, flags, tq}; hr in beats, hrv in ms, temp in degrees, 0 or null = not known.
export const F = { CHARGING: 1, WORN: 2, MOVING: 4, SIMULATED: 8, FAULT: 16, NOT_CHARGING: 32, ASLEEP: 64, NO_CLOCK: 128 };
export const REAL_TIME = 1700000000;
const med = (v) => { const s = [...v].sort((a, b) => a - b), n = s.length; return n ? (n % 2 ? s[n >> 1] : (s[n / 2 - 1] + s[n / 2]) / 2) : null; };
export const median = med;

/** Records from the band to minutes. Minutes from before the band knew the time get one when the count goes on without a break (tq 'repaired'), otherwise t is null. */
export function toMinutes(records) {
  const out = records.map((r) => {
    const known = !(r.flags & F.NO_CLOCK) && r.time > REAL_TIME;
    return { i: r.index, t: known ? r.time : null, up: known ? null : r.time, hr: r.hr_x10 ? r.hr_x10 / 10 : 0, hrv: r.rmssd_ms, temp: r.temp_c100 ? r.temp_c100 / 100 : null, steps: r.steps, conf: r.confidence, flags: r.flags & 127, tq: known ? 'ok' : 'unknown' };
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
  return { day: dayKey(t0), t0, night: n, count, recorded: own.length, repaired: own.filter((m) => m.tq === 'repaired').length, steps: own.reduce((a, m) => a + m.steps, 0), simulated: own.some((m) => m.flags & F.SIMULATED),
    load: load(own, maxPulse(person, new Date(t0 * 1000).getFullYear())) };
}

/** The person's own range from earlier nights: middle and usual spread. Nights of poor quality do not count. */
export function range(nights, key, floor, log = false) {
  const v = nights.filter((n) => n && n.quality !== 'poor' && n[key] !== null && n[key] > 0).map((n) => (log ? Math.log(n[key]) : n[key]));
  if (v.length < 7) return { n: v.length, ready: false };
  const m = med(v), s = Math.max(floor, 1.4826 * med(v.map((x) => Math.abs(x - m)))), back = log ? Math.exp : (x) => x;
  return { n: v.length, ready: true, firm: v.length >= 14, m, s, log, mid: back(m), lo: back(m - s), hi: back(m + s), z: (x) => ((log ? Math.log(x) : x) - m) / s };
}
/** Today against the 28 days before. No score: a direction, and the reasons for it. The steps are our own choice, nobody has validated them. */
export function recovery(today, before, need) {
  const past = before.map((d) => d.night), hrv = range(past, 'hrv', 0.1, true), rest = range(past, 'rest', 1.5), temp = range(past, 'temp', 0.3), n = today?.night, r = { hrv, rest, temp, parts: [], state: 'unknown', why: '' };
  if (!n) { r.why = 'No sleep of an hour or more was recorded for this day.'; return r; }
  if (n.quality === 'poor') { r.why = 'The night was recorded too badly to judge it: too few minutes with a clear pulse.'; return r; }
  const left = 7 - Math.min(hrv.n, rest.n);
  if (left > 0) { r.why = `loorp first has to learn what is usual for you: ${left} more good ${left === 1 ? 'night' : 'nights'}.`; return r; }
  let sum = 0; const add = (name, value, points, text) => { sum += points; r.parts.push({ name, value, points, text }); };
  if (n.hrv) { const z = hrv.z(n.hrv); add('Variability', n.hrv, z <= -2 ? -2 : z <= -1 ? -1 : z >= 1 ? 1 : 0, z <= -1 ? 'lower than usual for you' : z >= 1 ? 'higher than usual for you' : 'in your usual range'); }
  if (n.rest) { const z = rest.z(n.rest); add('Resting pulse', n.rest, z >= 2 ? -2 : z >= 1 ? -1 : z <= -1 ? 1 : 0, z >= 1 ? 'higher than usual for you' : z <= -1 ? 'lower than usual for you' : 'in your usual range'); }
  const short = need - n.asleep; add('Sleep', n.asleep, short > 120 ? -2 : short > 45 ? -1 : 0, short > 45 ? `about ${Math.round(short / 15) * 15} minutes less than your goal` : 'close to your goal or above');
  if (temp.ready && n.temp && temp.z(n.temp) >= 2.5) add('Skin temperature', n.temp, -1, 'warmer than usual. A warm room or a tight band can do that too');
  if (r.parts.length < 2) { r.why = 'Too few of the values could be measured.'; return r; }
  r.state = sum <= -2 ? 'lower' : sum >= 1 ? 'higher' : 'usual';
  r.sure = n.quality === 'good' && hrv.firm && rest.firm ? 'good' : 'fair';
  return r;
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
    pulse: +attr(stat('HeartRate'), 'average') || null, distance: +attr(dist, 'sum') || null, unit: attr(dist, 'unit') ?? null, energy: +attr(stat('ActiveEnergyBurned'), 'sum') || null, energyUnit: attr(stat('ActiveEnergyBurned'), 'unit') ?? null };
}
export async function readWorkouts(stream, onWorkout) { // an export can be gigabytes: never hold more than one workout
  const rd = stream.pipeThrough(new TextDecoderStream()).getReader(); let buf = '', n = 0;
  for (;;) {
    const { value, done } = await rd.read(); if (value) buf += value;
    for (;;) {
      const a = buf.search(/<Workout\s/); if (a < 0) { buf = buf.slice(-20); break; }
      const g = buf.indexOf('>', a); if (g < 0) { buf = buf.slice(a); break; }
      let z = g + 1; if (buf[g - 1] !== '/') { const c = buf.indexOf('</Workout>', g); if (c < 0) { buf = buf.slice(a); break; } z = c + 10; }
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
export function csv(min) { return ['time,pulse,rmssd_ms,skin_c,steps,confidence,quality,asleep,charging,moving,time_source\n', ...min.map((m) => `${m.t ? new Date(m.t * 1000).toISOString() : ''},${m.hr || ''},${m.hrv || ''},${m.temp ?? ''},${m.steps},${m.conf},${kind(m)},${m.flags & F.ASLEEP ? 1 : 0},${m.flags & F.CHARGING ? 1 : 0},${m.flags & F.MOVING ? 1 : 0},${m.tq}\n`)]; }
/** Why the band refuses to be charged: WHY_... in firmware/core/loorp_talk.h. */
export const WHY = ['', 'the cell is too hot', 'the cell is too cold', 'the skin side is too hot', 'it warmed up too much', 'no thermistor on the cell', 'the thermistor may have come off the cell', 'thermistor and skin side do not agree', 'the charger chip does not stop when told'];
/** Answer of command 65. */
export function readDiag(b) {
  if (b.length < 27 || b[0] !== 1) return null; const v = new DataView(b.buffer, b.byteOffset, b.byteLength), t = (o) => { const x = v.getInt16(o, true); return x === -32768 ? null : x / 100; }, f = b[25];
  return { id: [...b.slice(1, 9)].reverse().map((x) => x.toString(16).padStart(2, '0')).join(''), cause: v.getUint32(9, true), restarts: b[13], cell_mv: v.getUint16(14, true), rect_mv: v.getUint16(16, true), skin: t(18), cell: t(20), noise: v.getUint16(22, true) / 1000, light: b[24], beats: b[26],
    motion: !!(f & 1), front: !!(f & 2), log: !!(f & 4), raw: !!(f & 8), thermistor: !!(f & 16), calibrated: !!(f & 32), heat: !!(f & 64), why: b.length > 27 ? b[27] : 0 };
}
