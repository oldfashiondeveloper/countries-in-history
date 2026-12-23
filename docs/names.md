# Simplified Chinese polity names

The [label dictionary](../public/data/names.json) uses names from the [boundary index](../public/data/borders/index.json) as keys. It covers all 1,558 distinct polity names in 11,569 records. Splitting `memberOf` on semicolons yields 45 lookup terms for political groups, alliances and periods. Nine of those terms appear only in that field, bringing the total to 1,567 keys.

## Sources and limitations

- Names and Wikidata IDs come from James S. Bennett and colleagues’ [Cliopatria v0.2.2](https://github.com/Seshat-Global-History-Databank/cliopatria/releases/tag/v0.2.2), used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [boundary notes](borders.md) for temporal and geographic limitations.
- The generator retrieves [Wikidata structured labels](https://www.wikidata.org/wiki/Wikidata:Licensing) under CC0 via the [MediaWiki Action API](https://www.wikidata.org/wiki/Wikidata:Data_access#MediaWiki_Action_API). It prefers mainland Chinese and Simplified Chinese labels, using OpenCC to normalize traditional characters.
- The [editorial overrides](../scripts/names-overrides.json) supply translations, abbreviations and disambiguations. For example, Northern and Southern Song share a Wikidata ID but need separate names. Where no common Chinese name was available we used transliterations. Other sources may use different spellings.
- Each English name maps to one Chinese label across all dates. The [China review](china-review.md) describes the separation of Western Jin and Eastern Jin in the corrected data.

## Regeneration

The browser reads local static data. Python and network access are needed only for regeneration. Run these commands from the project root.

```sh
python3 -m venv .cache/names/env
.cache/names/env/bin/python -m pip install opencc-python-reimplemented==0.1.7
.cache/names/env/bin/python scripts/names.py
```

To fetch fresh labels, move the previous cache at `.cache/names/labels.json` aside. Wikidata labels can change, so review the resulting diff. The report at `.cache/names/check.tsv` compares atlas names, Chinese translations and Wikidata English labels. Missing translations and new ambiguous IDs stop regeneration before the previous dictionary is overwritten. Add reviewed labels to the override file and rerun.

## Other locales

The UI, help, structured metadata and featured summaries use local translations. Run `python3 scripts/labels.py` after preparing the QLever tables with [the event extractor](battles.md). This retrieves available Wikidata labels and applies [reviewed overrides](../scripts/label-overrides.json) for the nine additional locales. Colonial names are maintained in [the claim dictionary](../scripts/claim-labels.json). Unavailable names fall back to the recorded English or original title. Search includes the local title, English name and available Chinese aliases.
