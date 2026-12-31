// Strava: fetches the wearer's own workouts for the app: the list of them, and minute by minute the pulse of those that the band has not seen.
// Strava's API Policy of June 2026: only the wearer may see them, nothing is kept longer than 7 days, and nothing may reach an AI. So this file
// answers the app only. It writes keys to the disk, never workouts, and the tools for Claude in index.js get nothing from here. The policy also
// forbids calculating with them. The app does that all the same when the wearer leaves "Count them" on, see docs/app.md.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto'), https = require('https'), http = require('http');
const TEST = /^http:\/\/127\.0\.0\.1:\d+$/.test(process.env.LOORP_STRAVA || '') ? process.env.LOORP_STRAVA : null; // a stand-in on this computer, for the tests
const SITE = TEST || 'https://www.strava.com', BASES = TEST ? [`${TEST}/api/v3`, `${TEST}/new`] : ['https://www.strava.com/api/v3', 'https://api-v3.strava.com']; // Strava moves from the first to the second between January and June 2027
class Trouble extends Error { constructor(code) { super(code); this.code = code; } }

function ask(method, url, { form = null, headers = {} } = {}) { // one call, no redirects, 15 s, 8 MB
  return new Promise((ok, no) => {
    const body = form ? new URLSearchParams(form).toString() : null, q = (url.startsWith('https:') ? https : http).request(url, { method, timeout: 15000, headers: { accept: 'application/json', ...(body === null ? {} : { 'content-type': 'application/x-www-form-urlencoded', 'content-length': Buffer.byteLength(body) }), ...headers } }, (a) => {
      const part = []; let n = 0; a.on('data', (c) => { n += c.length; if (n > 8e6) q.destroy(new Error('too much')); else part.push(c); }); a.on('error', no);
      a.on('end', () => { let json = null; try { json = JSON.parse(Buffer.concat(part).toString('utf8')); } catch { /* not every answer has a body */ } ok({ code: a.statusCode, json }); });
    });
    q.on('timeout', () => q.destroy(new Error('timeout'))); q.on('error', () => no(new Trouble('net'))); q.end(body);
  });
}
const text = (v, n) => (typeof v === 'string' ? v.replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, n) : ''), num = (v) => (typeof v === 'number' && Number.isFinite(v) && v > 0 ? v : null);
/** What the app gets of a workout. No map, no place, no photos, no other people. */
function clean(w) {
  const start = Date.parse(w?.start_date) / 1000, id = String(w?.id_str ?? w?.id ?? ''); if (!Number.isFinite(start) || !/^\d{1,20}$/.test(id) || !num(w.elapsed_time)) return null;
  return { id, name: text(w.name, 100), sport: text(w.sport_type || w.type, 40).replace(/[^A-Za-z]/g, '') || 'Workout', start, end: start + w.elapsed_time, moving: num(w.moving_time), meters: num(w.distance), climb: num(w.total_elevation_gain), pulse: num(w.average_heartrate), top: num(w.max_heartrate), watts: num(w.average_watts), measured: w.device_watts === true };
}

/** Pulse for every minute from the start on, null where there was none. Strava gives single points and the seconds they belong to. */
function curve(o) {
  const t = o?.time?.data, h = o?.heartrate?.data; if (!Array.isArray(t) || !Array.isArray(h) || t.length !== h.length) return null; const sum = [], n = [];
  for (let k = 0; k < t.length; k++) { const m = Math.floor(t[k] / 60); if (!(h[k] >= 30 && h[k] <= 240) || !(m >= 0 && m < 2880)) continue; sum[m] = (sum[m] ?? 0) + h[k]; n[m] = (n[m] ?? 0) + 1; }
  return sum.length ? Array.from(sum, (v, k) => (n[k] ? Math.round((10 * v) / n[k]) / 10 : null)) : null;
}

module.exports = ({ home, app: here }) => {
  const file = path.join(home, 'strava.json'), key = (id) => crypto.createHash('sha256').update(String(id)).digest('hex').slice(0, 16), open = new Map(), turn = new Map(); let base = 0;
  const load = () => { try { const d = JSON.parse(fs.readFileSync(file, 'utf8')); return { app: d.app ?? null, people: d.people ?? {} }; } catch { return { app: null, people: {} }; } };
  const store = (d) => { if (!d.app && !Object.keys(d.people).length) { fs.rmSync(file, { force: true }); return; } fs.mkdirSync(home, { recursive: true, mode: 0o700 }); const t = `${file}.${process.pid}.new`; fs.writeFileSync(t, JSON.stringify(d), { mode: 0o600 }); fs.renameSync(t, file); };
  const drop = (id) => { const d = load(); delete d.people[key(id)]; if (!Object.keys(d.people).length) d.app = null; store(d); };
  /** The key and secret of the app are wrong, or the wearer has ended it: these two need different help. */
  const refused = (a) => (a.code === 429 ? 'slow' : a.code >= 500 ? 'strava' : (a.json?.errors ?? []).some((e) => /application|client/i.test(`${e.resource} ${e.field}`)) ? 'app' : a.code === 402 || a.code === 403 ? 'plan' : 'gone');
  async function token(id, force = false) {
    const last = turn.get(id) ?? Promise.resolve(), mine = last.catch(() => {}).then(async () => { // one after the other: every refresh makes the key before it useless
      const d = load(), p = d.people[key(id)]; if (!p || !d.app) throw new Trouble('off'); if (!force && p.expires - Date.now() / 1000 > 300) return p.access;
      const a = await ask('POST', `${SITE}/oauth/token`, { form: { client_id: d.app.id, client_secret: d.app.secret, grant_type: 'refresh_token', refresh_token: p.refresh } });
      if (a.code !== 200 || !a.json?.access_token) { const why = refused(a); if (why === 'gone') drop(id); throw new Trouble(why); }
      const n = load(); if (!n.people[key(id)]) throw new Trouble('off'); n.people[key(id)] = { ...p, access: a.json.access_token, refresh: a.json.refresh_token || p.refresh, expires: a.json.expires_at }; store(n); return a.json.access_token;
    }); turn.set(id, mine); return mine;
  }
  /** One question to Strava with the wearer's key. none: 404 is an answer too, nothing there. */
  async function get(id, what, o, none = false) {
    const go = async (force) => ask('GET', `${BASES[base]}${what}?${new URLSearchParams(o)}`, { headers: { authorization: `Bearer ${await token(id, force)}` } }), gone = (c) => [301, 302, 307, 308, 410].includes(c) || (c === 404 && !none);
    let a = await go(); if (base === 0 && gone(a.code)) { base = 1; a = await go(); if (a.code >= 300 && a.code !== 401) base = 0; } if (a.code === 401) a = await go(true); if (a.code === 401) { drop(id); throw new Trouble('gone'); }
    if (none && a.code === 404) return null; if (a.code !== 200 || !a.json) throw new Trouble(a.code === 429 ? 'slow' : a.code === 402 || a.code === 403 ? 'plan' : 'strava'); return a.json;
  }
  return {
    status(id) { const d = load(), p = d.people[key(id)]; return { app: !!d.app, on: !!p, name: p?.name ?? '' }; },
    /** Where the wearer says yes. The new key and secret only count once that has worked. */
    begin(id, cid, secret) {
      const own = cid || secret ? { id: String(cid ?? '').trim(), secret: String(secret ?? '').trim() } : load().app; if (!own) throw new Trouble('key'); if (!/^\d{1,12}$/.test(own.id) || !/^[\w-]{20,100}$/.test(own.secret)) throw new Trouble('key');
      for (const [k, v] of open) if (Date.now() - v.at > 600000) open.delete(k); if (open.size > 20) open.clear(); const state = crypto.randomBytes(24).toString('hex'); open.set(state, { id, own, at: Date.now() });
      return { url: `${SITE}/oauth/authorize?${new URLSearchParams({ client_id: own.id, response_type: 'code', redirect_uri: `${here}/strava`, approval_prompt: 'auto', scope: 'activity:read_all', state })}` };
    },
    /** The way back from Strava. Only with a state that this program has given out, once, within 10 minutes. */
    async back(q) {
      const s = open.get(q.get('state')); open.delete(q.get('state')); if (!s || Date.now() - s.at > 600000) return 'late'; if (q.get('error') || !q.get('code')) return 'denied'; if (!/activity:read/.test(q.get('scope') ?? '')) return 'scope';
      try {
        const a = await ask('POST', `${SITE}/oauth/token`, { form: { client_id: s.own.id, client_secret: s.own.secret, grant_type: 'authorization_code', code: q.get('code') } }); if (a.code !== 200 || !a.json?.access_token || !a.json.refresh_token) { const why = refused(a); return why === 'gone' ? 'late' : why; }
        const d = load(); d.app = s.own; d.people[key(s.id)] = { access: a.json.access_token, refresh: a.json.refresh_token, expires: a.json.expires_at, name: text(a.json.athlete?.firstname, 40) }; store(d); return 'ok';
      } catch (e) { return e.code ?? 'strava'; }
    },
    async list(id, after, before) {
      if (!Number.isFinite(after) || !Number.isFinite(before) || before <= after || before - after > 70 * 86400) throw new Trouble('strava'); const out = [];
      for (let page = 1; page <= 5; page++) { const a = await get(id, '/athlete/activities', { after: Math.floor(after), before: Math.floor(before), page, per_page: 200 }); if (!Array.isArray(a)) throw new Trouble('strava'); out.push(...a.map(clean).filter(Boolean)); if (a.length < 200) break; }
      return { at: Math.floor(Date.now() / 1000), list: out };
    },
    async pulse(id, workout) { if (!/^\d{1,20}$/.test(workout)) throw new Trouble('strava'); return { at: Math.floor(Date.now() / 1000), pulse: curve(await get(id, `/activities/${workout}/streams`, { keys: 'time,heartrate', key_by_type: 'true', resolution: 'medium' }, true)) }; },
    /** Ends it here at once. With all also at Strava, when it can be reached. That ends every program that uses the same app at Strava, so the wearer chooses. */
    async off(id, all) {
      const d = load(), p = d.people[key(id)]; drop(id); if (!all || !p || !d.app) return { told: true };
      try { return { told: (await ask('POST', `${SITE}/oauth/revoke`, { form: { token: p.refresh, token_type_hint: 'refresh_token' }, headers: { authorization: `Basic ${Buffer.from(`${d.app.id}:${d.app.secret}`).toString('base64')}` } })).code === 200 }; } catch { return { told: false }; }
    },
  };
};
Object.assign(module.exports, { clean, curve });
