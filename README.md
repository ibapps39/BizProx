# Colorado ZIP Boundary Explorer

A static page for GitHub Pages: draw a crude boundary on a Colorado map, get
the ZIP codes it crosses, then run the same keyword search as the companion
Python program (Colorado Secretary of State business entities in good
standing, name-matched with keywords / anti-keywords) across all crossed ZIPs
at once — with per-ZIP counts, matches per km², and CSV downloads.

No build step, no server, no API key. Everything runs in the browser.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The whole page (HTML + CSS + JS in one file). |
| `prepare_zips.py` | Optional helper: download ZIP boundaries into `data/` so the page loads a local copy. |

## Deploy to GitHub Pages

1. Create a new repository (e.g. `zip-boundary-map`).
2. Upload `index.html` (and `prepare_zips.py` if you want it) to the repo root.
3. Repo **Settings → Pages** → Source: *Deploy from a branch* → Branch `main`, folder `/ (root)` → Save.
4. After a minute the page is live at `https://<your-username>.github.io/zip-boundary-map/`.

That's it — `index.html` has no external assets except CDN libraries and open
data sources, so nothing else needs uploading.

## How it works

- **Map & drawing** — [Leaflet](https://leafletjs.com) + [Leaflet-Geoman](https://github.com/geoman-io/leaflet-geoman-free):
  draw a polygon, rectangle or circle; draw again to replace it.
- **ZIP crossing** — the page loads Colorado ZIP (ZCTA) boundaries (US Census
  2010, via the [OpenDataDE State-zip-code-GeoJSON](https://github.com/OpenDataDE/State-zip-code-GeoJSON)
  repo, ~26 MB on first visit, cached by the browser afterwards) and marks
  every ZIP polygon that intersects the drawn boundary, including ZIPs that
  are only partially crossed.
- **Business search** — queries `data.colorado.gov` (Socrata) exactly like the
  Python script: `entitystatus = 'Good Standing'`, `principalstate = 'CO'`,
  a `LIKE` name prefilter, and a `principalzipcode` filter for all crossed
  ZIPs. The keyword/anti-keyword lists are editable on the page and match the
  script's rules (abbreviations like `m.d.`, `n.p.` match whole words;
  excluded keywords also exclude their plural forms). Results are deduplicated
  by `entityid` and paginated through the API in batches of 1,000.

## Data sources & notes

- ZIP boundaries are 2010 ZCTAs — ZIPs and ZCTAs aren't identical (a few rural
  / PO-box ZIPs have no polygon), but for "which ZIPs does my area cross" they
  are the standard proxy.
- The business data reflects the Secretary of State's principal address, same
  as the Python script — a company's mailing address may differ from its
  physical location.
- Both external services allow browser CORS requests, so no proxy is needed.

## Self-hosting the boundary data (optional)

The ~26 MB state file is fetched from GitHub raw on first load. To serve it
from your own repo instead (faster, no external dependency):

```bash
python prepare_zips.py                       # full state
# or a metro-sized subset, optionally simplified:
python prepare_zips.py --bbox -105.25 39.55 -104.60 39.95 --simplify 0.001
```

Then commit the generated `data/colorado_zips.json`. The page checks for that
local file first and only falls back to the remote copy when it is missing.
(`--simplify` needs `pip install shapely`.)

## Adapting to another state

The ZIP-boundary URL and the Colorado SOS API are both set as constants at the
top of the `<script>` block in `index.html` (`REMOTE_DATA_URL`, `SOS_URL`,
`ZIP_PROP`); other states' files follow the same OpenDataDE naming pattern,
and Socrata datasets for other states can be swapped in the same way.
