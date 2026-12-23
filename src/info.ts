// Locale content is pre-rendered for crawlers and remains available without JavaScript.
const links = {
  regional:
    'https://github.com/oldfashiondeveloper/countries-in-history/blob/main/docs/borders.md#regional-sources',
  atlas: 'https://chronoatlas.nl/',
  newberry: 'https://publications.newberry.org/ahcb/downloads/united_states.html',
  canada: 'https://www.canada.ca/en/canadian-heritage/services/historical-boundaries-canada.html',
  northeast: 'https://history.state.gov/historicaldocuments/frus1946v09/d497',
  qin: 'https://ctext.org/shiji/qin-shi-huang-ben-ji/zhs',
  alexander: 'https://www.iranicaonline.org/articles/alexander-the-great/',
  rome: 'https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Caesar/Gallic_War/home.html',
  islam: 'https://www.iranicaonline.org/articles/arab-ii/',
  repo: 'https://github.com/oldfashiondeveloper/countries-in-history',
  terms: '/license.txt',
  dependencies: '/third-party-licenses.txt',
  geacron: 'https://geacron.com/home-en/',
  method: 'https://geacron.com/assets/bibliography.html',
  claim: 'https://www.openhistoricalmap.org/relation/2692793',
  dataset: 'https://github.com/Seshat-Global-History-Databank/cliopatria/releases/tag/v0.2.2',
  study: 'https://doi.org/10.1038/s41597-025-04516-9',
  license: 'https://creativecommons.org/licenses/by/4.0/',
  wiki: 'https://www.wikidata.org/wiki/Wikidata:Licensing',
  qlever: 'https://qlever.dev/wikidata',
  land: 'https://www.naturalearthdata.com/downloads/50m-raster-data/50m-natural-earth-1/',
  sky: 'https://svs.gsfc.nasa.gov/4851/',
}
const a = (key: keyof typeof links, title: string) =>
  '<a rel="noopener" target="_blank" href="' + links[key] + '">' + title + '</a>'
const cliopatria = a('dataset', 'Cliopatria v0.2.2')
const cc = a('license', 'CC BY 4.0')
const wiki = a('wiki', 'Wikidata (CC0)')
const qlever = a('qlever', 'QLever')
const land = a('land', 'Natural Earth')
const sky = a('sky', 'NASA Scientific Visualization Studio')
type LocalizedInfo = {
  title?: string
  heading: string
  regional: string
  faq: string
  top: string
  explore: string
  more: string
  desc: string
  items: string[][]
  study: string
  dependencies: string
  method: string
}

export function translate(
  info: LocalizedInfo,
  counts: { count: string; records: string; snapshots: string; polities: string },
) {
  const labels: Record<string, string> = {
    ...counts,
    rome: a('rome', 'Caesar & Hirtius'),
    islam: a('islam', 'M. Morony'),
    newberry: a('newberry', 'Newberry Library'),
    canada: a('canada', 'Canada'),
    northeast: a('northeast', 'FRUS 1946'),
    qin: a('qin', 'Shiji'),
    alexander: a('alexander', 'Encyclopaedia Iranica'),
    study: a('study', info.study),
    atlas: a('atlas', 'ChronoAtlas.nl'),
    regional: a('regional', info.regional),
    dataset: cliopatria,
    method: a('method', info.method),
    geacron: a('geacron', 'GeaCron'),
    claim: a('claim', 'OpenHistoricalMap'),
    license: cc,
    wiki,
    qlever,
    sky,
    land,
    repo: a('repo', 'oldfashiondeveloper/countries-in-history'),
    terms: a('terms', 'MIT-NO-Claude (MITNC-1.0)'),
    dependencies: a('dependencies', info.dependencies),
  }
  return {
    ...info,
    title: info.title || 'ChronoAtlas — ' + info.heading,
    desc: info.desc.replace(/\{(\w+)\}/g, (_, key) => labels[key]),
    items: info.items.map(([question, answer]) => [
      question,
      answer.replace(/\{(\w+)\}/g, (_, key) => labels[key]),
    ]),
  }
}
