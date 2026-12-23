# World map comparison

The review used the public [GeaCron map](https://geacron.com/home-en/) and its [methodology](https://geacron.com/assets/bibliography.html). GeaCron describes the world at the start of the selected year. ChronoAtlas combines reconstructed layers that may capture different points in a year. Its battle list includes events that occurred anywhere within that year. A change during a year can therefore look different without being a transcription error.

## Sample

We selected the following 23 years in the public viewer and compared its world overview with the atlas polygons rendered separately. We checked the broad distribution and grouping of territories, then used point-in-polygon tests and independent historical references for selected discrepancies. The comparison was qualitative. It did not measure every frontier or compare a complete event catalogue. This repository contains no GeaCron tiles, copied outlines or extracted database.

| Years | Checks and remaining differences |
| --- | --- |
| 3000 and 1000 BCE | Nile and Mesopotamian cores, early China. Both maps leave large gaps. Coverage in Central Asia and the Nile Valley varies. |
| 331 and 220 BCE | Alexander, Persia and Qin. Corrected premature Ptolemaic assignments. Indian and Central Asian extents vary. Qin and the Qin dynasty have different intervals in the source. |
| 117 and 220 CE | Roman Mediterranean, Parthia and Han. The western frontier of Han influence and steppe groupings vary. The Three Kingdoms transition remains coarse. |
| 750, 1000 and 1200 | Caliphates, the Mediterranean and Inner Asia. Steppe polities, dependent kingdoms and administrative divisions use different groupings. |
| 1279, 1500 and 1644 | Mongol branches, Ming and its transition, Russia and Atlantic expansion. Reconstructed the branches as described below. Colonial claims and areas of influence vary. |
| 1804 and 1815 | Louisiana and imperial claims. Added the separate [Louisiana Purchase outline](louisiana.md) for 1804–1817. The inset is a disputed US claim. Neither this overlay nor colonial settlements establish control over Indigenous lands. The [Americas revision](americas.md) adds US jurisdictions and estimates of French, British, Spanish and Portuguese claims. Differences remain in Australia and along the limits of colonial authority. |
| 1912, 1914 and 1942 | China, European empires, occupation zones. Corrected the Xinjiang assignment. Colonial entities are sometimes separate and sometimes grouped. The 1942 Java layer predates the Japanese occupation. |
| 1945, 1949 and 1950 | Polish and Czechoslovak reconstructions, military occupation and Chinese transitions. Berlin sectors and changes within 1945 are particularly uncertain. |
| 1991, 1992 and 2022 | The Soviet and Yugoslav transitions, Central Europe and recent disputes. Corrected several Baltic and Czechoslovak records. Military occupation, de facto control and recognized borders still vary by source. |

For sources, assumptions and unresolved cases see [China](china-review.md), [other regions](border-review.md) and [base data](borders.md). Selected points are covered by `npm test`. These checks do not establish global agreement with GeaCron.

## Mongol branches

The original release uses a single Mongol Empire polygon through 1293. [The Metropolitan Museum of Art](https://www.metmuseum.org/essays/the-legacy-of-genghis-khan) describes the four branches and dates the Yuan dynasty from 1271. Grouping the entire empire as a single unit in 1279 obscures important political distinctions.

[The correction](../scripts/correct_khanates.py) partitions the source footprints for 1272–1278, 1279–1284 and 1285–1293. It intersects the three western branch masks in the 1294 snapshot with each earlier footprint. The remaining eastern mainland goes to Yuan. Detached pieces use the nearest of the four reference shapes. The union must match the earlier footprint to the tolerance specified in the script. The Golden Horde includes tributary territory on the western edge. The four labels describe approximate branches. Internal frontiers, especially in Central Asia, remain uncertain.

## Later regional checks

The [Macedonian campaigns](alexander.md), [unification of China](unification.md), [Northeast China and Korea](china-review.md) and [American territories](americas.md) use additional references to address issues in the source data. These changes are separate from the 23-year visual comparison.

## Using the result

Treat polity tooltips as dates of applicability for each reconstruction. For claims or ongoing disputes consult a specialist historical atlas, contemporary documents and relevant international records. For battle dates and positions refer to [the event data notes](battles.md) and the source links in each event panel.
