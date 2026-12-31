// Strava: fetches the wearer's own workouts so that the app can show them on their day. Strava's API Policy of June 2026 sets the limits:
// only the wearer sees them, nothing is kept longer than 7 days, nothing is mixed into other numbers, and nothing may reach an AI.
// So this file answers the app only. It writes keys to the disk, never workouts, and the tools for Claude in index.js get nothing from here.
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
      if (!Number.isFinite(after) || !Number.isFinite(before) || before <= after || before - after > 70 * 86400) throw new Trouble('strava'); const out = []; let again = true;
      for (let page = 1; page <= 5; page++) {
        const get = async (k) => ask('GET', `${BASES[base]}/athlete/activities?${new URLSearchParams({ after: Math.floor(after), before: Math.floor(before), page, per_page: 200 })}`, { headers: { authorization: `Bearer ${k}` } });
        let a = await get(await token(id)); if (base === 0 && ([301, 302, 307, 308, 404, 410].includes(a.code))) { base = 1; a = await get(await token(id)); if (a.code >= 300 && a.code !== 401) base = 0; }
        if (a.code === 401 && again) { again = false; a = await get(await token(id, true)); } if (a.code === 401) { drop(id); throw new Trouble('gone'); } if (a.code !== 200 || !Array.isArray(a.json)) throw new Trouble(a.code === 429 ? 'slow' : a.code === 402 || a.code === 403 ? 'plan' : 'strava');
        out.push(...a.json.map(clean).filter(Boolean)); if (a.json.length < 200) break;
      }
      return { at: Math.floor(Date.now() / 1000), list: out };
    },
    /** Ends it here at once, and at Strava when it can be reached. */
    async off(id) {
      const d = load(), p = d.people[key(id)]; drop(id); if (!p || !d.app) return { told: true };
      try { return { told: (await ask('POST', `${SITE}/oauth/revoke`, { form: { token: p.refresh, token_type_hint: 'refresh_token' }, headers: { authorization: `Basic ${Buffer.from(`${d.app.id}:${d.app.secret}`).toString('base64')}` } })).code === 200 }; } catch { return { told: false }; }
    },
  };
};
module.exports.clean = clean;
