# Featured battle summaries

[highlights.json](../public/data/highlights.json) contains 61 short editorial summaries in Simplified Chinese and English. Each is keyed by the Wikidata identifier used in the [battle index](../public/data/battles/index.json). [Troy](greece.md) uses a traditional chronology with explicit qualifications. The selection includes the ten highest-ranked entries for 1942, other widely documented battles, and examples from several regions and periods. The index rank is a discovery aid. It cannot measure the historical significance of an event.

Each record includes a reading link in `url`. The summaries were written for this atlas after consulting the linked historical accounts. Sources include the [Australian War Memorial](https://www.awm.gov.au/collection/E84733), the UK [National Army Museum](https://www.nam.ac.uk/explore/battle-alamein), the US National WWII Museum’s accounts of [Midway](https://www.nationalww2museum.org/war/articles/battle-midway) and [Guadalcanal](https://www.nationalww2museum.org/war/articles/battle-guadalcanal), and individual English Wikipedia articles. See each record for its specific source.

Dates can reflect one of several historical chronologies. A map point may refer to a wider battlefield, a campaign or a departure point, such as the Doolittle Raid’s launch at sea. In particular, the location of Red Cliffs remains disputed. Reading links are external and may change independently of this static snapshot.

Run `node scripts/highlights-check.mjs` after refreshing the battle index. This checks identifiers, languages, dates, Chinese text length, URL syntax and the featured 1942 entries. It does not test external server availability or historical accuracy.
