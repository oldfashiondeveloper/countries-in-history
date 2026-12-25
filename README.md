# Country History · ChronoAtlas

[Country History](https://countryhistory.org/) is an interactive, static historical globe. English is the default locale. The same map and timeline are also available in [Simplified Chinese](https://countryhistory.org/zh/), Japanese, Korean, French, German, Spanish, Portuguese, Italian, Russian and Indonesian. The production application needs no database, API keys, live Wikidata calls or server-side rendering.

## Explore

- Drag the globe to rotate it. Zoom using the mouse wheel, a two-finger pinch on a phone or Mac trackpad, or the zoom buttons. With keyboard focus on the globe, use the arrow keys and plus or minus.
- Drag the timeline, use the year buttons, select a shorter time scale or choose a playback speed. At 1×, the slider crosses each of the 16 full-range segments in 21 seconds. Compressed periods advance through more years per second. Shorter ranges use evenly spaced years and 0.4 seconds per year at 1×. Select the displayed year for direct entry. The year before AD 1 is 1 BC. Select **Astronomical years** in the date picker to show 1 BC as [year 0](https://countryhistory.org/?calendar=astro&year=0).
- Search with the slash key or search icon. Select a polity or battle to see the corresponding location, dates and source links. The counts beside the year open browsable lists. Choose the event link in a polity panel to see the records whose representative points lie within its mapped extent that year. When a site changes hands, use the dates in its panel to compare the maps. The annual data cannot establish causation.
- A gold book identifies epic tradition, including the [Trojan War](https://countryhistory.org/battles/trojan-war/). A blue flag represents a handover, treaty or political union. The dashed claims layer distinguishes selected colonial claims from other mapped jurisdictions. Toggle it in Layers.
- A teal star marks historical milestones such as the [birth of Muhammad](https://countryhistory.org/?event=He0cc4f6effdc). A violet portrait marks a birthplace such as [Albert Einstein's](https://countryhistory.org/?event=H66c0071fbc61). Switch these layers independently. Hatched areas such as [Western Sahara](https://countryhistory.org/?year=2024&polity=-67) list parties to a dispute.
- Each of the 61 featured events has a static page per language. Examples include [Waterloo](https://countryhistory.org/battles/battle-of-waterloo/) and [Red Cliffs](https://countryhistory.org/battles/battle-of-red-cliffs/). Other records can be linked using a query such as `?battle=Q38789` or `?year=-480`.

## Develop

Use Node.js 24 and npm. The Cloudflare CLI requires at least Node.js 22.19.

```sh
npm ci
npm run dev
```

The historical data, textures and name dictionaries are checked in. Python is only needed to regenerate source data. An initial progress indicator measures the decoded response bytes for the map index, selected language, claims, events, texture and first boundary pack. Later years load additional packs on demand. The app uses Vite, TypeScript, a WebGL 2 sphere renderer with a software fallback, D3 spherical geometry and a separate label and marker canvas.

## Check

```sh
npm test
npm run build
npm run preview -- --host 127.0.0.1 --port 4173
```

With the preview running, use a separate terminal for the browser suite.

```sh
TEST_URL=http://127.0.0.1:4173/ npm run test:browser
```

The browser suite uses Playwright with installed Chrome and an isolated browser profile. Set `CHROME_CHANNEL=chromium` for a Playwright Chromium installation. It checks touch and desktop gestures, time navigation, year transitions, playback, language switching, search, a sample of linked records, FAQ and SEO files. Screenshots go into the ignored `.cache/test` directory.

## Build and deploy

The static output in `dist/` includes 11 locale roots, 671 event pages, JSON-LD, localized canonical and alternate links, `robots.txt` and `sitemap.xml`. Set `SITE_URL` to change the canonical origin for a separate build. The default is `https://countryhistory.org/`. Keep binary packs as stored. Their internal gzip coding is decoded by the browser application.

[Cloudflare configuration](cloudflare.config.ts) targets the assets-only Worker `countryhistory` and its custom domain `countryhistory.org`. For an authorized deployment, store `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` in the ignored local `.env`. Run `npm run deploy`. This builds and validates the site, then deploys only `dist/`. Credentials are used by the local CLI and excluded from the frontend. Verify the target account and domain before deploying to a different environment.

## Coverage and sources

- [Cliopatria v0.2.2](https://github.com/Seshat-Global-History-Databank/cliopatria/releases/tag/v0.2.2), J. S. Bennett et al., Seshat Global History Databank, CC BY 4.0. [Processing notes](docs/borders.md) cover the 12,291 edited records, 1,822 distinct polity names and 695 map start years from 3400 BCE through 2024 CE. The 5,424 selectable calendar years share reconstructed intervals.
- [Battle index](docs/battles.md) from Wikidata contributors via QLever, CC0. Additional collections cite historical sources individually. The 22,167 records include battles, sieges, campaigns, wars and selected territorial changes, milestones and births. Of these, 10,663 have representative or approximate coordinates. All 11 locales have a title for every event. Some translations are machine-assisted and some place names retain the source spelling. Run `npm run test:i18n` to check line counts and translation coverage. See [featured summaries](docs/highlights.md) and [polity names](docs/names.md).
- The [regional source guide](docs/borders.md#regional-sources) covers the [warlord era in China](docs/warlords.md), historical African and American polities, pre-Islamic Arabia and [disputed territories](docs/disputes.md). See the [event catalog](docs/battles.md#milestones-and-births) for the selection criteria and individual sources.
- [GeaCron comparison](docs/comparison.md), [China review](docs/china-review.md), [other regions](docs/border-review.md) and [the Louisiana Purchase claim](docs/louisiana.md) document the sample, changes and remaining disagreements. Historical geometry does not determine sovereignty.
- [The Americas](docs/americas.md) covers the Newberry Library reconstruction and 34 colonial claim intervals. See also [the Qin and Three Kingdoms maps](docs/unification.md), [Alexander’s campaigns](docs/alexander.md) and [historical map colors](docs/colors.md).
- [The Greek world](docs/greece.md) includes Bronze Age Troy, the Aegean leagues, classical and Hellenistic Greece, Roman campaigns, and modern conflicts.
- New records cover [early China](docs/china-ancient.md), [Spring and Autumn](docs/china-spring.md), [Three Kingdoms](docs/china-threekingdoms.md), [imperial](docs/china-imperial.md), [modern](docs/china-modern.md) and [Republican China](docs/china-republic.md), plus [western](docs/europe-west.md), [central](docs/europe-central.md) and [eastern](docs/europe-east.md) medieval Europe.
- [Natural Earth](https://www.naturalearthdata.com/downloads/50m-raster-data/50m-natural-earth-1/) public-domain shaded relief and ocean data, and [Deep Star Maps 2020](https://svs.gsfc.nasa.gov/4851/) by Ernie Wright, NASA Scientific Visualization Studio. See [texture renderer](scripts/basemap.py). Fonts are self-hosted from Fontsource. Interface icons use Lucide.

## License

[GitHub repository](https://github.com/oldfashiondeveloper/countries-in-history) · [MIT-NO-Claude (MITNC-1.0)](LICENSE)

The original project code is source-available under the [MIT + NO CLAUDE license](https://github.com/the-shop/mitnc). Its exclusion of Anthropic and other defined parties differs from standard MIT terms. Existing third-party data, media, fonts and libraries retain their respective licenses. See the sources above and [third-party notices](public/third-party-licenses.txt).


## Correct a record

We welcome [pull requests](https://github.com/oldfashiondeveloper/countries-in-history/pulls) for data and code corrections. Include the year, coordinates, source and a link to the affected view. Change the source collection or generator, rebuild the associated static files and add a regression test when possible.
