# Simplified Chinese polity names

The [label dictionary](../public/data/names.json) uses names from the [boundary index](../public/data/borders/index.json) as keys. It covers all 1,563 distinct polity names in 11,726 records. Splitting `memberOf` on semicolons yields 45 lookup terms for political groups, alliances and periods. Nine of those terms appear only in that field, bringing the total to 1,572 keys.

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

## Interface and event localization

The eleven interface files in [src/locales](../src/locales) share the same structure, including short map labels, FAQ entries and 61 featured summaries. English is the reference language. The separate [event catalogs](../public/data/labels) have one title per ID per line. The build only sends the active language and omits duplicate titles already present in the English and Chinese event fields. Search also accepts the recorded name and available aliases.

Titles combine [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) labels, editorial translations and localized templates for standard names such as battles and sieges. Place names use matching local forms from Wikidata event locations and [Natural Earth populated places](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-populated-places/) where available. Selected missing titles were translated offline with [M2M-100](https://huggingface.co/facebook/m2m100_418M) using [a quantized model](https://huggingface.co/jncraton/m2m100_418M-ct2-int8). The checked-in catalogs are the editable source. Generated translations may need further review. Uncertain names may retain the source spelling. Matching line and ID counts cannot establish linguistic or historical accuracy.

After preparing the QLever tables as described in [the event extractor](battles.md), run `python3 scripts/labels.py`. It preserves existing event titles, imports missing Wikidata labels and applies [overrides](../scripts/label-overrides.json). Fill missing titles for new IDs and run `npm run test:i18n`. The tests compare each locale against the language registry, the English UI and the complete event index. They also check placeholders, missing keys and empty names. The [separate context dictionary](../public/data/label-context.json) contains available names of polities and parent wars. Those and [colonial names](../scripts/claim-labels.json) are separate from event title coverage.
