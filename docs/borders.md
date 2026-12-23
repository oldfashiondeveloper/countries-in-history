# Historical borders

The atlas uses [Cliopatria v0.2.2](https://github.com/Seshat-Global-History-Databank/cliopatria/releases/tag/v0.2.2) by James S. Bennett and colleagues at the Seshat Global History Databank under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The static distribution includes [NOTICE.txt](../public/data/borders/NOTICE.txt) with attribution and a summary of changes. The authors describe their methods and sampling limitations in [Scientific Data](https://doi.org/10.1038/s41597-025-04516-9).

## Coverage and interpretation

- The original archive contains 13,246 records. Filtering yields 11,504 individual POLITY records under 1,551 distinct names. The [editorial review](comparison.md) yields 11,569 records under 1,558 distinct names from 3400 BCE to 2024 CE. The names include political groups, colonies and areas under effective control, so the count cannot be interpreted as the number of sovereign states.
- The 377 RELATION records and 1,365 composite polity records overlap the territories of their members. To avoid drawing the same territory twice, the map draws the members and preserves their group names in `memberOf`. A semicolon separates multiple group names.
- Both endpoints of each interval are inclusive, following the [dataset specification](https://github.com/Seshat-Global-History-Databank/cliopatria#data-description). Negative years indicate BCE. The calendar advances directly from 1 BCE to 1 CE. Five source records end at year zero, which the atlas treats as an end date of 1 BCE.
- The 5,424 selectable years share 529 map snapshots. Each record applies throughout its stated interval. Update frequency varies by region. For example, the source first maps the Qin dynasty in 218 BCE (revised to 221 BCE in the [editorial chronology](unification.md)), the Tang dynasty in 623 CE and the Ming dynasty in 1375 CE. Snapshot dates alone cannot establish founding dates, conquests or the end of a regime.
- The original map scale, selected dates, definition of each polity and available historical evidence limit the reconstruction. Unshaded areas may lack records. Steppe territories, coastlines, small islands and frontiers are especially uncertain. The atlas leaves gaps in coverage and makes no claim about present sovereignty or legal boundaries.
- We also reviewed [CShapes 2.0](https://icr.ethz.ch/data/cshapes/) and [CHGIS v6](https://chgis.fas.harvard.edu/data/chgis/v6/). CShapes covers world borders from 1886 to 2019 under CC BY-NC-SA 4.0. CHGIS covers Chinese administrative history and its project page restricts redistribution. The atlas excludes both datasets.

## Rebuild and verify

The checked-in static files are ready for use. Rebuilding them requires Python, PyProj, PyShp, NumPy and Shapely. Run the commands below from the project root. We tested with Python 3.14, Shapely 2.2.0 and Node.js 22.18.

```sh
python3 -m venv .cache/borders/.venv
.cache/borders/.venv/bin/python -m pip install shapely==2.2.0 pyproj==3.8.0 pyshp numpy
.cache/borders/.venv/bin/python scripts/borders.py
.cache/borders/.venv/bin/python scripts/colonies.py
.cache/borders/.venv/bin/python scripts/colors.py
node scripts/borders-check.mjs
```

The builder downloads the pinned archive into `.cache/borders/`, verifies its SHA-256 checksum and record counts, generates polygons and label points, checks geometry validity and antimeridian handling, and writes to `public/data/borders/`. The Node test uses the TypeScript loader to visit all 5,424 years, every record and every ring. It checks closure, winding, geographic bounds, spherical label containment and file caching.

The [Greek world](greece.md), [Americas](americas.md), [China](china-review.md), [Qin and the Three Kingdoms](unification.md), [Macedonian campaigns](alexander.md) and [world review](border-review.md) describe changes to the source. The builder also verifies downloads for the Newberry Library and Natural Earth geographic references in the local cache. The 34 intervals in the separate dashed layer are outside the main snapshot counts.

## Browser data format

- Use `index.json` for builds or offline inspection. The browser calls `loadBorderIndex()` in `scripts/borders-loader.ts` to read the same data from gzip-compressed `index.bin`. Each `id` is a zero-based row number within this release. The atlas recomputes `area` in square kilometers using EPSG:6933. The atlas rounds it to the nearest integer. The source provides `wiki` and `qid` as reference links that may need verification for a specific period.
- `loadBorders(year)` returns active index records with GeoJSON MultiPolygon `coordinates` in longitude, latitude order. The first ring of each polygon runs clockwise for D3. Subsequent rings define holes. The label position approximates the center of the largest inscribed circle in the largest component by latitude-adjusted area. This position has no connection to a historical capital.
- To improve compression, the builder rounds coordinates to 0.00001 degrees. Historical precision depends on the original evidence. GEOS repairs self-intersections introduced by rounding. The edited release includes 2,833,793 vertices. The builder avoids independent simplification of neighboring borders.
- The 47 numbered packs contain gzip-compressed JSON keyed by record ID. Decode each ring by accumulating integer coordinate differences from zero and dividing by 100,000. The `chunk` field identifies the first pack containing the shape. Later packs include copies of shapes that remain active. The largest active pack number for a given year identifies the complete map, so the browser only needs one index request and one pack request. The loader retains the last three packs in memory. Serve `.bin` files as binary data with their internal gzip payload intact.
