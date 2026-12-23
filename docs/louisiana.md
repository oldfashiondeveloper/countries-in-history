# Louisiana Purchase claim

[The GeoJSON feature](../scripts/louisiana.geojson) depicts an approximate United States territorial claim following the 1803 purchase. Boundaries were contested and the transfer between European and US governments did not extinguish Indigenous sovereignty. A claim polygon cannot establish who actually controlled a locality.

## Provenance and reuse

Map data courtesy of [OpenHistoricalMap contributors](https://www.openhistoricalmap.org/copyright). [Relation 2692793](https://www.openhistoricalmap.org/relation/2692793), version 34 dated 2026-10-20, carries an explicit [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) dedication. Its source is the Newberry Library's *Atlas of Historical County Boundaries*, US Historical States and Territories, record 73 (`la_purchase`, version 1). [Newberry's current download terms](https://publications.newberry.org/ahcb/downloads/united_states.html) allow any lawful commercial or noncommercial reuse and supersede old license notices in the archives.

The Overpass response contained one relation, 571 outer ways and 53,875 nodes. No member had a restrictive license tag. To inspect the source, run the following query at [OpenHistoricalMap Overpass](https://overpass-api.openhistoricalmap.org/api/interpreter). Check the relation version before comparing refreshed data.

```text
[out:json][timeout:40];
relation(2692793);
(._;>;);
out meta;
```

The ways formed one complete polygon without dangling or invalid edges. The exported WGS84 ring uses longitude first and counterclockwise winding. Topology-preserving simplification at 0.005 degrees and rounding to five decimals retained 2,909 coordinates including closure. The result passed a validity check and contains New Orleans, St. Louis, Kansas City, Omaha and Denver. Houston, Dallas, Winnipeg, Chicago and Salt Lake City fall outside.

## Historical interpretation

The Newberry record dates the purchase to April 30, 1803 and formal possession to December 20, 1803. Its organizational end date of September 30, 1804 marks the partition into the District of Louisiana and Orleans Territory. Newberry records 72, 75 and 100 carry the same northern extent through October 19, 1818, under successive administrative names. This makes the claim outline useful for 1804 and 1815. Oregon Country was a separate claim. Changes in West Florida also require separate treatment.

The [Library of Congress](https://www.loc.gov/collections/louisiana-european-explorations-and-the-louisiana-purchase/articles-and-essays/a-question-of-boundaries/) explains the ambiguity of the original agreement. The northern edge above 49 degrees is particularly uncertain. The 1818 convention with Britain and the [Adams–Onís Treaty with Spain](https://history.state.gov/milestones/1801-1829/florida), signed in 1819 and ratified in 1821, changed the limits. Avoid extrapolating the unchanged shape beyond those settlements.

The exported outline measures about 2,493,251 km² on the WGS84 ellipsoid. The original OHM geometry measured 2,493,244 km². A separate check of [Newberry's 0.01-degree shapefile](https://publications.newberry.org/ahcb/downloads/gis/US_AtlasHCB_StateTerr_Gen01.zip) found 2,478,800 km² for record 73, about 0.6% less. These measurements describe the broader early claim and exceed the [National Archives' commonly cited purchase area](https://www.archives.gov/dc/highlights/louisiana-purchase) of 828,000 square miles. Use the polygon only as a historical reconstruction.
