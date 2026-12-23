// Locale content is pre-rendered for crawlers and remains available without JavaScript.
const links = {
  newberry: 'https://publications.newberry.org/ahcb/downloads/united_states.html',
  canada: 'https://www.canada.ca/en/canadian-heritage/services/historical-boundaries-canada.html',
  northeast: 'https://history.state.gov/historicaldocuments/frus1946v09/d497',
  qin: 'https://ctext.org/shiji/qin-shi-huang-ben-ji/zhs',
  alexander: 'https://www.iranicaonline.org/articles/alexander-the-great/',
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
export function content(count: string) {
  return {
    title: 'ChronoAtlas — Interactive World History Map & Battle Timeline',
    heading: 'Interactive world history map',
    faq: 'FAQ & sources',
    explore: 'Explore key battles',
    top: 'Back to globe',
    desc:
      'Explore changing borders from 3400 BC to AD 2024 on a 3D globe. Browse 1,558 historical polity names and ' +
      count +
      ' mapped battles, or play the timeline.',
    items: [
      [
        'How do I navigate the globe and timeline?',
        'Drag to rotate. Use the mouse wheel or pinch with two fingers on a touchscreen or Mac trackpad to zoom. Select the year to jump directly. The timeline runs from 1 BC to AD 1 without a year zero. At 1×, one year takes 0.4 seconds. All time uses uneven intervals to give recent centuries more space. Shorter ranges use a linear scale.',
      ],
      [
        'Where do the historical borders come from?',
        `J. S. Bennett and colleagues at the Seshat Global History Databank provide ${cliopatria} under ${cc}. We filtered out composite and relation geometries, quantized coordinates, split the data by time and calculated label positions. The result has 11,569 records across 529 map start years. For North America we also used the ${a('newberry', 'Newberry Library')} and ${a('canada', 'Canadian historical maps')}. The 1946–47 Northeast China revision distinguishes sovereignty from the military presence documented in the ${a('northeast', 'Sino-Soviet agreements')}. Chinese names use ${wiki} labels, editorial translations and transliterations. Read the ${a('study', 'research paper')} for details.`,
      ],
      [
        'How accurate are the dates and boundaries?',
        'The timeline moves year by year. The interval for a reconstructed border can span decades and can differ from the lifetime of a state. Polities include colonies, political groups and areas of control. Uncolored areas may lack records. Ancient frontiers, small islands and disputed borders are especially uncertain. The map makes no claims about sovereignty.',
      ],
      [
        'How does this map compare to GeaCron?',
        `We compared 23 selected world views to ${a('geacron', 'GeaCron')}. Their ${a('method', 'methodology')} uses the start of each year. Our sources vary by region and may show later events or areas under military occupation. We reviewed several differences, including Xinjiang and Central Europe. From 1272 through 1293 the Mongol branches have estimated internal boundaries. The dashed outline over North America in 1804–1817 is a disputed US claim from ${a('claim', 'OpenHistoricalMap contributors')} (CC0). Colonial claims, especially in North America, can differ substantially from the areas of control shown here.`,
      ],
      [
        'How are battles dated and located?',
        `The base index comes from ${wiki} contributors via ${qlever}. Additional records cite sources such as the ${a('qin', 'Records of the Grand Historian')} and ${a('alexander', 'Encyclopaedia Iranica')}. These include campaigns, sieges, battles and transfers. We deduplicated by item ID and corrected selected dates and locations. Events appear throughout their recorded years. Locations based on a nearby place or region are marked approximate. Europe and recent centuries have more records. Counts alone cannot measure the intensity of conflict. Some entries retain their original language.`,
      ],
      [
        'Why are some battles missing from the globe?',
        'Red swords mark conflicts. A gold book marks a story from epic tradition. Blue flags indicate handovers, treaties or unions. Zoom in for more sites, or browse by year or polity. Where available, the event panel compares mapped territories at the site before and after the event. Boundaries also change through treaties or succession. Proximity alone cannot establish cause.',
      ],
      [
        'Where can I find the source code and license?',
        `View ${a('repo', 'oldfashiondeveloper/countries-in-history')} on GitHub. The original project code uses ${a('terms', 'MIT-NO-Claude (MITNC-1.0)')}, which excludes Anthropic and the other parties defined in the license. Historical datasets, maps, fonts and ${a('dependencies', 'third-party components')} retain their own terms.`,
      ],
      [
        'Who created the terrain and star field?',
        `The terrain and ocean relief use recolored public domain rasters from ${land}. The sky was rendered from Deep Star Maps 2020 by Ernie Wright, ${sky}.`,
      ],
    ],
  }
}

type LocalizedInfo = {
  title?: string
  heading: string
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

export function translate(info: LocalizedInfo, count: string) {
  const labels: Record<string, string> = {
    newberry: a('newberry', 'Newberry Library'),
    canada: a('canada', 'Canada'),
    northeast: a('northeast', 'FRUS 1946'),
    qin: a('qin', 'Shiji'),
    alexander: a('alexander', 'Encyclopaedia Iranica'),
    study: a('study', info.study),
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
    desc: info.desc.replace('{count}', count),
    items: info.items.map(([question, answer]) => [
      question,
      answer.replace(/\{(\w+)\}/g, (_, key) => labels[key]),
    ]),
  }
}
