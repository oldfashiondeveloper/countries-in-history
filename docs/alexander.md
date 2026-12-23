# Alexander's campaigns and the Macedonian frontier

The [map correction](../scripts/correct_alexander.py) divides the source's long intervals into stages of the Macedonian advance. Each stage approximates the position by the end of the indicated year. All dates in this note are BCE. A regional fill may cover a satrapy whose capital had surrendered while resistance elsewhere continued.

The chronology draws on [Jona Lendering's campaign chronology at Livius](https://www.livius.org/articles/person/alexander-the-great/alexander-the-great-5) and [Pierre Briant's account in Encyclopaedia Iranica](https://www.iranicaonline.org/articles/alexander-the-great/). The polygons come from the [atlas base dataset](borders.md). The intermediate geographic divisions are editorial estimates.

## Changes on the map

| Year | Campaign and map treatment |
| --- | --- |
| 337–335 | Retain the source's 337 outlines. The Balkan campaign in 335 has event markers without a separate redrawing of every affected community. |
| 334 | After the Granicus, the advance to Sardis and Ephesus and the fighting at Halicarnassus, transfer a western Anatolian coastal strip from the Persian to the Macedonian polygon. |
| 333 | Use the source's 333 reference for the advance across Anatolia and the campaign culminating at Issus. |
| 332 | Extend the map along the eastern Mediterranean and into Egypt after the campaigns at Tyre and Gaza. The source's 331 outline guides this adjustment. |
| 331 | After Gaugamela, Babylon and Susa, advance across Mesopotamia. A broad line near the Zagros approximates the eastern limit. |
| 330 | The occupation of Persepolis and Ecbatana and death of Darius III end the separate Achaemenid layer. The map covers much of the Iranian plateau and leaves some eastern areas unassigned. Rival claimants and local resistance continued. |
| 329–328 | Expand into Bactria and Sogdiana. The map uses one broad extent for both years, including the period of Spitamenes' revolt. |
| 327 | Extend the eastern edge toward the approaches to the upper Indus. |
| 326 | Use the source's broad 326 footprint for the Punjab campaign, withholding the lower Indus sector. The advance stopped at the Hyphasis. |
| 325–324 | Add the lower Indus sector. The expedition through Gedrosia and the return west appear separately in the events layer. |
| 323 | Resume the source's 323–319 interval. This transition compresses the consequences of Alexander's death at Babylon and the subsequent division of authority. |

## How to read the reconstruction

Through 331 the script intersects the estimated gains with the contemporary Persian polygon, transfers the intersection to Macedonia and removes the same area from Persia. From 330 onward it clips the later 326 reference using broad regions. This avoids assigning the entire eastern empire to Alexander upon the death of Darius. Several edges follow straight segments because the historical evidence cannot resolve a continuous frontier.

For 325–324 the script borrows only the lower Indus portion of the 323 reference. It retains the earlier Macedonian footprint in Egypt and Babylonia and removes the overlap from the Nanda polygon. That adjustment prevents two map fills covering the same area. It does not establish a conquest of the Nanda heartland. The reach of local rulers, tribute relationships and satrapal government remains uncertain.

[Encyclopaedia Iranica on Sogdiana](https://www.iranicaonline.org/articles/sogdiana-iii-history-and-archaeology/) and [UNESCO's history of Alexander and his successors in Central Asia](https://en.unesco.org/silkroad/sites/default/files/knowledge-bank-article/vol_II%20silk%20road_alexander%20and%20his%20successors%20in%20central%20asia.pdf) provide additional context for resistance and the difficulty of reconstructing routes.

## Event markers

The [campaign supplement](../scripts/alexander.json) distinguishes the overall wars of 335–323 from regional campaigns, sieges, negotiated submissions and particular engagements. A campaign marker identifies one representative location. The [record updates](../scripts/alexander_repairs.json) refine Chinese display names and flag uncertain sites including Cyropolis, Aornos and Sangala. See [Livius on Alexander's campaigns](https://www.livius.org/articles/person/alexander-the-great/alexander-the-great-4) and the [archaeological discussion of Aornos](https://ph.hu.edu.pk/public/uploads/vol-10/161-178.pdf). A marker can fall near or beyond a generalized map edge, particularly during a march or a disputed siege.

## Disambiguation

The catalog associates 49 records with the Macedonian king's campaigns. It keeps the Battle of Pandosia in southern Italy separate. [Livy's account of Alexander of Molossis](https://www.livius.org/sources/content/livy/livy-on-alexander-of-molossis) concerns the Macedonian king's uncle.
