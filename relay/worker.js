// floght feed relay — Cloudflare Worker (free tier is plenty for personal use).
// Fetches the public ADS-B feeds server-side and adds the CORS header browsers need.
// Usage: https://<your-worker>.workers.dev/?u=<encoded feed URL>
const HOSTS = ['api.adsb.lol', 'api.airplanes.live', 'opendata.adsb.fi', 'api.adsb.one', 'opensky-network.org'];
const ORIGINS = ['https://werksmini.github.io']; // add more origins if you host floght elsewhere

export default {
  async fetch(req) {
    const origin = req.headers.get('Origin') || '';
    const cors = {
      'Access-Control-Allow-Origin': ORIGINS.includes(origin) ? origin : ORIGINS[0],
      'Access-Control-Allow-Methods': 'GET, OPTIONS',
      'Vary': 'Origin',
    };
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
    let target;
    try { target = new URL(new URL(req.url).searchParams.get('u') || ''); }
    catch { return new Response('bad url', { status: 400, headers: cors }); }
    if (target.protocol !== 'https:' || !HOSTS.includes(target.hostname))
      return new Response('host not allowed', { status: 403, headers: cors });
    const up = await fetch(target, {
      headers: { 'User-Agent': 'floght-relay (+https://github.com/werksmini/floght)', 'Accept': 'application/json' },
      cf: { cacheTtl: 3, cacheEverything: true },
    });
    const h = new Headers(cors);
    h.set('Content-Type', up.headers.get('Content-Type') || 'application/json');
    h.set('Cache-Control', 'no-store');
    return new Response(up.body, { status: up.status, headers: h });
  },
};
