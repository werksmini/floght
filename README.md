# floght
Minimal black & white flight tracker. Single file (`index.html`), no dependencies.

- Live ADS-B via adsb.lol (fallback airplanes.live); simulated traffic when offline.
- Basemap: Natural Earth coast / rivers / lakes / ranges / peaks; optional borders. Airports from OurAirports.
- Themes: Light, Dark, Color (elevation-tinted topo + hillshade from Terrarium tiles, needs internet). Color planes by altitude/speed/type/climb/accel.
- Tapping an airline flight with a known route zooms to its whole origin→destination path (only that plane shown), with carrier, trip distance, miles flown/left and ETA; tap empty map to return.
- Tap a plane (or its label) or an airport for a detail card with photo (planespotters.net / Wikipedia); route (origin/destination) via adsbdb.com callsign lookup.
- Settings: light/dark, type filters, info fields, vector length, accel/decel schemes (None, Tip+Text, Gap, Spread, All, or mix individually), layers, airspace rings (approximate).

## Build
`src/app.html` is the template; `tools/build_geo.py <dir>` makes `data/geo.json`; `tools/build.py data/geo.json` inlines it into `index.html`.

## Live data on phones: the relay

The public ADS-B feeds answer in a browser tab but don't send CORS headers, so a web page
(especially iOS Safari/Chrome) can't read them. `relay/worker.js` is a tiny Cloudflare Worker
that fetches the feeds server-side and adds the header. It only forwards to the five feed hosts
and only answers `https://werksmini.github.io`.

1. Sign up free at dash.cloudflare.com → Compute → Workers & Pages → Create application.
2. Connect GitHub → pick `werksmini/floght` → under advanced/build settings set **Root directory** to `relay` → Deploy.
   (It reads `relay/wrangler.jsonc`; every push to `relay/` redeploys. Or use Start with Hello World and paste `relay/worker.js`.)
3. Copy the worker URL (e.g. `https://floght.<you>.workers.dev`), paste it in Settings → Data → Relay, tap Save.
   Or open `https://werksmini.github.io/floght/?relay=https://floght.<you>.workers.dev` once.

Free tier is 100k requests/day; one phone polling every 5 s uses ~720/hour.
