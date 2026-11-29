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
