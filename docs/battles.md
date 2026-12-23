# Battles and historical events

The checked-in [battle index](../public/data/battles/index.json) combines an editorial supplement with a static, offline-readable extract of structured facts contributed to [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The extractor queries the [University of Freiburg's QLever endpoint](https://qlever.dev/wikidata). No Wikipedia article text, images, casualty figures or commercial map layers are copied. Titles refer to articles linked directly from Wikidata. The app can display the data without credentials or a live query service.

## Published catalog

The catalog contains 22,167 records. Of these, 10,663 have approximate coordinates and 9,348 carry Chinese titles directly in the shared index. The separate [localized title catalogs](../public/data/labels) cover every ID. An event with several locations uses one representative point. The number of events includes wars and their component actions. A blue flag distinguishes an administrative or political event from a military engagement. The map compares dated polygons at a point when the mapped name changes. Neither proximity nor timing proves that the event caused that change.

[The merge](../scripts/supplement.py) drops two duplicate entries for Haemus and Olbia, applies coordinate corrections and inserts 2,114 records from the Chinese collections, 27 on [Alexander](alexander.md), 517 from medieval European collections, 266 from [Greek history and epic tradition](greece.md), and six additional records for transfers and the Fourth Battle of Siping. A shared Wikidata ID or normalized name and start year suppresses a duplicate candidate. Historical aliases, changing names and broad campaign titles can still produce overlaps.

The Roman and early Islamic review added 396 records, reconciled seven additional duplicate IDs and excluded a claim for a battle at Gatae with an unverified coordinate in Turin. The [Punic Wars](rome-punic.md) account for 113 additions, [the late Republic and Gaul](rome-gaul.md) for 63, [the Empire](rome-empire.md) for 85 and [early Islamic expansion](islam-expansion.md) for 135. The review combines the two accounts of [Zama in 109 BCE](https://en.wikipedia.org/wiki/Siege_of_Zama) and uses a winter interval in 48–47 BCE for [Tauris](https://api.pageplace.de/preview/DT0400.9780511685606_A24404682/preview-9780511685606_A24404682.pdf#page=17).

- [Ancient China](china-ancient.md), [Spring and Autumn](china-spring.md), [Warring States](unification.md), [Three Kingdoms](china-threekingdoms.md), [imperial](china-imperial.md), [modern](china-modern.md), [Republican](china-republic.md) and [additional Chinese events](china-bulk.md) describe the source families.
- See [western](europe-west.md), [central and northern](europe-central.md) and [eastern](europe-east.md) Europe for sources, chronologies and geographic limitations.
- [Transfers and related events](../scripts/transitions.json) illustrate the partitions of Francia, Eleanor of Aquitaine's marriage, the Kalmar Union and the Soviet withdrawal from Northeast China. Each entry contains a reference URL.

## Coverage of the original Wikidata extract

| Metric | Records |
| --- | ---: |
| Distinct Wikidata items examined | 31,595 |
| Events retained | 18,315 |
| Single coordinate on the event | 11,536 |
| Approximate or representative points | 6,779 |
| Events spanning more than one calendar year | 1,102 |
| Simplified Chinese event names | 5,260 |
| Associated conflict, campaign, theater or historical context | 14,933 |
| Chinese context names | 12,858 |
| English Wikipedia links | 13,656 |
| Chinese Wikipedia links | 2,779 |

The earliest entry in the Wikidata extract is the Egyptian campaign against Kerma, dated approximately 1506 BCE. The latest start year is 2024 CE. Eight events starting in the covered years have an end year of 2025, retained as recorded. Some years have no qualifying records. Coverage favors modern eras and regions with active Wikimedia communities. A missing marker says nothing about whether fighting occurred.

The selection includes battles, naval battles, sieges, skirmishes, ambushes, landings, offensives, raids, air strikes and some broader military campaigns. Campaigns may contain separately indexed actions. Two events at the same point may be historically distinct. Filtering and deduplication cannot resolve every disputed identification, disputed date, wrong coordinate or mislabeled item. Never interpret marker counts as an estimate of military activity, loss of life or historical importance.

## Milestones and births

The supplement adds 189 events from the [warlord-era review](warlords.md). The catalog also contains 167 star markers, including the reclassified Xi'an Incident, selected [treaties](../scripts/treaties.json), [political changes](../scripts/milestones_political.json), [events in Muhammad's life](muhammad.md), [Islamic history](islamic-history.md) and [other milestones](../scripts/milestones.json). The estimate for Jesus's birth spans 6–4 BCE and uses Bethlehem as a traditional location. The marker represents a single event with an uncertain date. The map links 161 sampled changes of control to 194 related events. These links are examples and do not cover every change.

There are 181 additional violet markers for [scientists and inventors](births-science.md), [artists and writers](births-arts.md) and [leaders, reformers and thinkers](births-leaders.md). The selection covers 60, 61 and 60 individuals respectively. The three collections use one record per person and 11 localized names. Each source entry provides a year, a city or locality point, a reference and an optional uncertainty flag. The browser supplies the localized birth wording. The personal names in the title catalogs remain directly searchable. Coordinates represent places at map scale. Traditional births already included as religious or cultural milestones retain the star symbol.

## How an event enters the index

1. [The extractor](../scripts/battles.py) selects explicit instance types from Wikidata P31. The broad military-operation type requires additional combat terminology. It removes known fictional, mythical, canceled, drill, nonmilitary and general war records. The original 31,595 distinct IDs yielded 143 excluded or unnamed items, 2,966 generic operations outside the filter, 5,800 missing or ambiguous dates, 288 dates or durations outside the limits, 4,073 items without a usable location and 10 duplicate matches. The counts follow the order of the filters.
2. Start time P580 takes priority over point in time P585. The extractor skips dates with precision below a year, conflicting start years and spans longer than ten years. End time P582 is optional. The [Wikidata RDF date convention](https://www.wikidata.org/wiki/Help:Dates) uses astronomical numbering. Year 0 becomes 1 BCE in this dataset. BCE values are negative integers, CE values positive. The exact calendar day can vary with calendar conversion.
3. Coordinate P625 on the event takes precedence except for the documented corrections. If it is missing, the extractor looks for P625 on location P276, then the linked administrative area P131. Country, ocean, river and other broad classes are filtered. When a normalized area is available, the limits are 15,000 km² for a locality and 5,000 km² for an administrative area. City-level items may cover up to 60,000 km² because some municipal boundaries encompass rural areas. A single point may represent an extensive front. No route, line or exact field position is implied.
4. P361 and P607 provide optional context. The most frequently represented relation is used when there are several. Selected entries have explicit corrections. The context may refer to a historical period or the surrounding campaign. The event and the context can have similar titles. Direct sitelinks supply the English and Chinese article destinations. OpenCC normalizes traditional Chinese labels to simplified forms. Some names are manually translated in the extractor. An unavailable translation falls back to English, then another available label.
5. Query rows are grouped by Wikidata ID. Matching raw date sets, name and coordinates trigger deduplication. Separate actions in one city and year retain their article titles for disambiguation where available. The two battles of Canton in March and May 1841 are a regression test.
6. The output is ordered by start year, descending Wikimedia sitelink count and Wikidata ID. The marker priority is a proxy for international coverage. It does not measure military importance.

## Selected checks and corrections

The code maps representative locations in `NEARBY` to the corresponding Wikidata IDs in adjacent comments. Every replacement is flagged as approximate. Most events use the original Wikidata values. The following sources document spot checks and editorial decisions.

| Subject | Decision and evidence |
| --- | --- |
| Early chronology | The unsourced 3240 BCE date for [Naqada](https://www.wikidata.org/wiki/Q124304483) is omitted. Historical chronology remains approximate even for [Kerma and the reign of Thutmose I](https://openstax.org/books/world-history-volume-1/pages/9-3-the-kingdom-of-kush). |
| Anyi and Jingxing | [Yuncheng's historical gazetteer](https://www.yuncheng.gov.cn/doc/2019/10/29/2221.shtml) identifies the old capital near Xia County in Shanxi. [Jingxing County](https://www.sjzjx.gov.cn/columns/cf618d1e-cf4b-4552-a5cc-4635204fcaa2/index.html) dates Han Xin's battle to 204 BCE. |
| Guandu and Changban | Local place-name references identify [Zhongmu](https://mzj.zhengzhou.gov.cn/work/9569476.jhtml) and [Dangyang](https://mzj.yichang.gov.cn/content-63849-997459-1.html) respectively. |
| Jiangling, Dingjun and Xiaoting | Use the Jingzhou area for [Jiangling](https://www.ezhou.gov.cn/zjez/ezrw/ezss/202208/t20220826_493393.html), the mountain near Mian County for [Dingjun in 219 CE](https://jhj.hanzhong.gov.cn/hzjhjwz/hzgk/202606/98440972e0f4426ebc97e61861d96a9c.shtml) and the 221–222 span for [Xiaoting](https://en.wikipedia.org/wiki/Battle_of_Xiaoting). |
| Yanmen | Merge two names for the [siege of 615 CE](https://www.ylq.gov.cn/zjyl/mlyl/rwjg/gdmr/1906937790733021186.html) and locate it near Dai County. |
| West Hunan, Tashan and the Three Major Campaigns | Use representative locations for [West Hunan](https://www.saac.gov.cn/zt/2014-09/15/content_67067_5.htm), [Tashan](https://mzt.ln.gov.cn/mzt/hdzl/decqgdmpczl/29407911EB1A46BB87458BC8DD0EAD61/index.shtml), [Liaoshen](https://www.mod.gov.cn/gfbw/gfjy_index/js_214151/4911864.html), [Huaihai](https://www.mod.gov.cn/gfbw/gfjy_index/js_214151/4914191.html) and [Pingjin](https://www.mod.gov.cn/gfbw/gfjy_index/16104241.html). The last three are anchored at Jinzhou, Xuzhou and Tianjin. |
| Large campaigns | City or component-action locations replace overly broad coordinates for the [1940 campaign in Western Europe](https://www.iwm.org.uk/sites/default/files/press-release/dunkirk_film_2017_fact_sheet_and_iwm_resources_available.pdf), [Battle of the Atlantic](https://www.wikidata.org/wiki/Q6497833), [North Africa](https://www.wikidata.org/wiki/Q611089), [Dnieper](https://www.wikidata.org/wiki/Q4098652), [Kerensky Offensive](https://www.wikidata.org/wiki/Q697697) and [invasion of Kuwait](https://history.state.gov/milestones/1989-1992/gulf-war). |

Two comparison datasets informed the research and coverage checks. [Tristan Hotham, Every battle in history](https://github.com/Tristan-Hotham/every-battle) describes the value and limitations of matching battle items to linked places. [The War Atlas](https://github.com/Purcell-Analytics/war_atlas_data) documents coverage gaps, coordinate provenance and the risks of misinterpreting year-only dates. The extractor uses independent live queries to Wikidata. Neither comparison dataset is an input to the shipped index.

## Format and maintenance

Each object in the original extract contains `id` (Wikidata QID), `year`, optional inclusive `end`, `lon`, `lat` (decimal degrees), `name`, `zh`, `war`, `warZh`, `rank` (sitelinks), `approx` (Boolean) and optional `wiki` and `wikiZh` (article titles for URL encoding). The direct source URL is `https://www.wikidata.org/wiki/` followed by the ID. When the shared Chinese field is empty, the client reads the ID in the Chinese title catalog.

Supplement records may also provide a `source` URL, `collection` key and `kind`. An event without a confirmed Wikidata item uses an H-prefixed 12-digit hexadecimal identifier based on the start year and bilingual title. Editorial ranking helps specific events remain visible near broader wars on a crowded map.

For an optional data refresh, run from the project root with Python 3 and curl installed.

```sh
python3 -m pip install --target .cache/battles/packages opencc-python-reimplemented==0.1.7
python3 scripts/battles.py --refresh
python3 scripts/supplement.py
python3 scripts/labels.py
npm test
```

Omit `--refresh` to reuse local TSV responses. The checked-in JSON is the snapshot for ordinary frontend builds. The supplement expects an 18,315-record base extract. Reconcile changed IDs, dates, coordinates and counts before updating the guard for a new release. The query service is continuously updated, so a fresh export can have different counts, names or positions. Review those changes and update the coverage figures after refreshing. The extractor checks IDs, bounds, BCE conversion, selected historical years, duplicate handling and the top ten entries visible in 1942 before writing.
