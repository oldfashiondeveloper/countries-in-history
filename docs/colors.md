# Historical map colors

The generated file `src/colors.json` maps each full English polity name to a single sRGB hex color. One name keeps the same color across its entire history and in every interface language. Geographically separated states may share a color. A color is a visual aid and carries no claim of political continuity.

## Rebuild

After updating the production border files, run the offline build with Python 3.10 or newer, NumPy and Shapely 2.1 or newer.

```sh
python3 scripts/colors.py
```

The program reads `public/data/borders/index.json` and the referenced compressed geometry chunks directly. It validates the assignment before writing the JSON. The browser only loads the finished mapping.

## Choosing distinct neighbors

1. Decode the same delta-encoded rings, holes and island polygons used in the browser. For each new map interval, use a spatial index to compare newly active polygons with all contemporaneous polygons. This tests each pair when their periods of coexistence first overlap.
2. Connect different names whose polygons touch, overlap or lie close together. The proximity allowance of 0.9 degrees of latitude is about 100 km. Scaling longitude by latitude and checking both sides of the antimeridian picks up narrow straits. Rounding toward the pole can include additional pairs. This is an intentionally broad visual test.
3. Take the union of those connections across history. Use a variant of DSATUR that gives priority to names with few acceptable colors remaining. The palette varies hue and lightness, with lighter and darker accents reserved for crowded regions. A preference for familiar colors preserves landmarks such as Han China and the major states on the 1942 map.
4. Evaluate differences in OKLab after rounding to the actual 8-bit sRGB values. Prefer separation that also survives a reduction in the red–green component. Revisit choices with all neighbors present and reduce the largest remaining shortfalls. Deterministic tie breaks make repeated builds reproducible for the same inputs and numerical environment.

## Validation

The build checks every map start year separately with a second spatial query in unscaled coordinates. Each direct contact, overlap or close pair found by this check must be present in the graph at that date. The build also checks all extra coastal and dateline edges. It targets a minimum OKLab distance of 0.133 and rejects a result below 0.110. The distance uses the 0–1 lightness convention. These are project thresholds for base fills. Actual screen contrast varies with relief shading, display settings, zoom and color vision.

The command reports the current snapshot count, unique edges, minimum and median distances, and sample pairs in 63, 1942 and 2024. Examples include Han and Xianbei, France and Germany, Germany and Poland, and the English Channel. Counts are derived from the current boundaries and may change as the atlas is revised.

The graph includes the dashed colonial claims layer in `public/data/claims.json`. Each named colony has its own entry even if it shares a parent with a neighbor. The [1795 view](https://countryhistory.org/?year=1795&polity=-27) uses gold for Spanish Louisiana and violet for Northern New Spain. Hatching for modern disputes uses a separate pattern over the base fill.

The current run evaluates 1,467 candidate colors and uses 688 across 1,847 names. It checks 9,322 distinct neighboring pairs, with a minimum OKLab distance of 0.1255 and a median of 0.2007.
