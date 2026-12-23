"""Build the static battle index using public Wikidata facts via QLever.

    python3 -m pip install --target .cache/battles/packages opencc-python-reimplemented==0.1.7
    python3 scripts/battles.py [--refresh]

No runtime API or network translation is needed. See docs/battles.md.
"""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache' / 'battles'
CACHE.mkdir(exist_ok=True, parents=True)
sys.path.insert(0, str(CACHE / 'packages'))
from opencc import OpenCC

to_simplified = OpenCC('t2s')

# Deliberately bounded list. The military operation subclass tree also
# contains thousands of nuclear tests, drills and similar non-battle events.
TYPES = """
Q178561 Q188055 Q831663 Q1261499 Q2001676 Q467011 Q2380335 Q476807
Q4688003 Q678146 Q680838 Q111034471 Q997267 Q48767773 Q646740 Q27653727
Q830494 Q104708121 Q17912683 Q23036198 Q6857862 Q15047343 Q9182943
Q17772965 Q5392931 Q814290 Q9173759 Q49095175 Q743488 Q645883
"""
PREFIX = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX psv: <http://www.wikidata.org/prop/statement/value/>
PREFIX psn: <http://www.wikidata.org/prop/statement/value-normalized/>
PREFIX schema: <http://schema.org/>
"""
SELECTION = 'VALUES ?category { ' + ' '.join('wd:' + t for t in TYPES.split()) + ' }\n?item wdt:P31 ?category .\n'
WAR_NAMES = '?war rdfs:label ?name . FILTER(LANG(?name) IN ("en","zh","zh-cn","zh-hans","zh-tw","zh-hant"))'
QUERIES = {
    'events': ('?item ?category ?coord ?point ?start ?end ?count ?loc ?locxy ?war', """
        OPTIONAL {?item wdt:P625 ?coord }
        OPTIONAL {?item wdt:P585 ?point }
        OPTIONAL {?item wdt:P580 ?start }
        OPTIONAL {?item wdt:P582 ?end }
        OPTIONAL {?item wikibase:sitelinks ?count }
        OPTIONAL {?item wdt:P276 ?loc . OPTIONAL {?loc wdt:P625 ?locxy } }
        OPTIONAL {?item wdt:P361 ?war }"""),
    'names': ('DISTINCT ?item ?name', '?item rdfs:label ?name .'),
    'sitelinks': ('DISTINCT ?item ?language ?name', """
        ?page schema:about ?item .
        VALUES ?pageURL { <https://zh.wikipedia.org/> <https://en.wikipedia.org/> }
        ?page schema:isPartOf ?pageURL . ?page schema:inLanguage ?language . ?page schema:name ?name ."""),
    'wars': ('DISTINCT ?war ?name', '?item wdt:P361 ?war . ' + WAR_NAMES),
    'conflict': ('DISTINCT ?item ?war ?name', '?item wdt:P607 ?war . ' + WAR_NAMES),
    'localities': ('DISTINCT ?place ?area ?type', """
        { ?item wdt:P276 ?place . } UNION { ?item wdt:P131 ?place . }
        ?place wdt:P625 ?coord .
        OPTIONAL { ?place p:P2046 ?statement . ?statement a wikibase:BestRank .
                   ?statement psn:P2046 ?value . ?value wikibase:quantityUnit wd:Q25343 .
                   ?value wikibase:quantityAmount ?area . }
        OPTIONAL {?place wdt:P31 ?type .}"""),
    'administrative': ('DISTINCT ?item ?place ?coord', '?item wdt:P131 ?place . ?place wdt:P625 ?coord .'),
    'times': ('?item ?date ?precision', """
        { ?item p:P585 ?statement . ?statement psv:P585 ?value . }
        UNION { ?item p:P580 ?statement . ?statement psv:P580 ?value . }
        ?statement a wikibase:BestRank .
        ?value wikibase:timeValue ?date . ?value wikibase:timePrecision ?precision .
        FILTER (?precision < 9)"""),
    'other': ('DISTINCT ?item ?type ?label', """
        ?item wdt:P31 ?type . FILTER (?type != ?category)
        ?type rdfs:label ?label . FILTER(LANG(?label)="en")"""),
}


def rows(name):
    path = CACHE / f'{name}.tsv'
    if not path.exists() or '--refresh' in sys.argv:
        fields, body = QUERIES[name]
        query = PREFIX + f'SELECT {fields} WHERE {{\n' + SELECTION + body + '\n}'
        tmp = path.with_suffix('.incomplete')
        print(f'Retrieving {name}', flush=True)
        subprocess.run(['curl', '--compressed', '--retry', '3', '--max-time', '300', '-fsS',
                        'https://qlever.dev/api/wikidata', '-H', 'Accept: text/tab-separated-values',
                        '--data-urlencode', 'query=' + query, '-o', tmp], check=True)
        if tmp.stat().st_size < 1000:
            raise ValueError(f'Unexpected response for {name}')
        tmp.replace(path)
    with path.open(encoding='utf-8') as stream:
        header = next(stream).strip().split('\t')
        for line in stream:
            values = line.rstrip('\r\n').split('\t')
            if len(values) != len(header):
                raise ValueError(f'Malformed row in {name}: {line}')
            yield ['' if '/.well-known/genid/' in v else v.rsplit('/', 1)[-1][:-1] if v.startswith('<http://www.wikidata.org/entity/') else v
                   for v in values]


def year(value):
    if not value:
        return None
    y = int(re.match(r'^[+-]?\d+', value).group())
    return y - 1 if y <= 0 else y  # RDF uses astronomical year numbering.


def coordinates(value):
    match = re.fullmatch(r'POINT\(([-.\d]+) ([-.\d]+)\)', value)
    if not match:
        return None
    x, y = (round(float(n), 5) for n in match.groups())
    if abs(x) <= 180 and abs(y) <= 90 and (x or y):
        return x, y


def label(value):
    literal, lang = value.rsplit('@', 1)
    return lang, ' '.join(literal[1:-1].replace(r'\"', '"').split())


def english(labels):
    return next((labels[k] for k in ('en', 'en-gb', 'en-ca', 'fr', 'es', 'de', 'pt', 'it', 'zh', 'ja')
                 if k in labels), labels[min(labels)] if labels else '')


def chinese(labels):
    for k in ('zh-cn', 'zh-hans', 'zh', 'zh-hant', 'zh-tw', 'zh-hk'):
        if k in labels and re.search(r'[\u3400-\u9fff]', labels[k]):
            return simplify(labels[k])
    return ''


@lru_cache(maxsize=None)
def simplify(name):
    return to_simplified.convert(name)


# Campaigns with no geotag or a large region centroid. P625 of representative
# localities or component actions. Source links and rationale in docs/battles.md.
NEARBY = {
    'Q835015': (114.13881, 38.03143),   # Jingxing County, Q1362567
    'Q65082946': (111.2158, 35.13922),  # Xia County, Q612136
    'Q1057910': (114.08434, 34.73358),  # Guandu, Q10948440
    'Q1330310': (111.79098, 30.8258),   # Dangyang, Q1159699
    'Q2888872': (112.23611, 30.32444),  # Jingzhou, Q71247
    'Q2116669': (106.66194, 33.1125),   # Mount Dingjun, Q838550
    'Q252281': (110.286, 34.606),       # Tong Pass, Q6757995
    'Q4870870': (103.86126, 35.37731),  # Lintao, Q632997
    'Q109415492': (112.9571, 39.06477), # Dai County, Q1157514
    'Q4872768': (114.00075, 33.58856),  # Yancheng District, Q1198720
    'Q4872515': (120.9339, 40.84684),   # Tashan, Q10930784
    'Q15896860': (118.77889, 32.06083), # Nanjing, Q16666
    'Q7480131': (121.3558, 41.16757),   # Linghai, Q1362450
    'Q697247': (109.68587, 27.43959),   # Zhijiang, Q197787
    'Q221967': (25.32444, 50.74778),    # Lutsk, Q7550
    'Q4272689': (121.12917, 41.11445),  # Jinzhou, Q28996
    'Q372153': (117.18587, 34.26104),   # Xuzhou, Q57719
    'Q4348111': (117.20556, 39.14667),  # Tianjin, Q11736
    'Q151340': (4.9425, 49.7025),       # Sedan, Q269207
    'Q2649081': (4.45124, 51.96443),    # Rotterdam, Q714349
    'Q697625': (5.68083, 50.79722),     # Fort Eben-Emael, Q714288
    'Q157627': (-16.2, 48.16667),       # Last battle of Bismarck, Q6497833
    'Q856650': (47.98, 29.375),         # Kuwait City, Q35178
    'Q313836': (31.3139, 49.95419),     # Bukrin, Q4098652
    'Q327061': (27.56184, 53.90225),    # Minsk, Q2280
    'Q690308': (25.15, 49.66667),       # Zborov, Q697697
    'Q218678': (23.9614, 32.0761),      # Tobruk, Q611089
}
# Parent names may indicate a theater or a broader campaign. Use less
# ambiguous parent conflicts for selected high-profile events.
CONTEXT = {
    'Q48314': 'Q78994', 'Q171416': 'Q78994',  # Napoleonic Wars
    'Q52418': 'Q184425', 'Q296754': 'Q184425', 'Q713516': 'Q184425',  # Pacific War
    'Q852365': 'Q218678', 'Q218678': 'Q362', 'Q270517': 'Q362',
    'Q110197514': '',  # remove anachronistic 20th-century conflict
    'Q65082946': 'Q1151705', 'Q830059': 'Q116123', 'Q252281': 'Q116123',
}
EVENT_TRANSLATIONS = json.loads(
    Path(__file__).with_name('event-translations.json').read_text(encoding='utf-8')
)
TRANSLATIONS = EVENT_TRANSLATIONS['zhTitles']
BLOCK_TYPE = re.compile(
    r'fiction|myth|legend|exercise|disambiguation|duplicated page|cancelled military|'
    r'counterfactual|hypothetical|Bible story|police raid|anti-drug|humanitarian aid|'
    r'peacekeeping|rescue operation|espionage|assassination|military unit|chicken nugget|'
    r'Facebook event|artificial satellite|Wikinews|Wikipedia overview|demonstration|^war$|'
    r'^total war$|^civil war$|^colonial war$|^theater of war$|^war front$', re.I)
BROAD = {'Q6256', 'Q3624078', 'Q5107', 'Q3024240', 'Q9430', 'Q165', 'Q4022', 'Q1620908'}
COMBAT = re.compile(
    r'battle|siege|offensive|raid|incursion|attack|landing|invasion|assault|'
    r'combat|ambush|bombardment|strike|capture|'
    + '|'.join(map(re.escape, EVENT_TRANSLATIONS['zhCombatTerms'])),
    re.I,
)


def build():
    skip = Counter()
    missing_precision = {(q, date) for q, date, _ in rows('times')}
    excluded = {q for q, _, t in rows('other') if BLOCK_TYPE.search(label(t)[1])}
    # Unsupported Naqada date, pest control, duplicate of Q109415492.
    excluded.update({'Q124304483', 'Q14665', 'Q25475586'})
    labels = defaultdict(dict)
    links = defaultdict(dict)
    parts = defaultdict(set)
    for q, _, raw in rows('sitelinks'):
        lang, text = label(raw)
        links[q]['wikiZh' if lang == 'zh' else 'wiki'] = text
    for q, raw in rows('names'):
        lang, text = label(raw)
        labels[q][lang] = text
    for q, raw in rows('wars'):
        lang, text = label(raw)
        labels[q][lang] = text
    for q, war, raw in rows('conflict'):
        lang, text = label(raw)
        labels[war][lang] = text
        parts[q].add(war)
    for q, text in TRANSLATIONS.items():
        labels[q]['zh-cn'] = text

    # Prefer direct points. Disallow entire countries, oceans and other broad areas
    # as substitute points. Use normalized P2046 values in square meters.
    areas = defaultdict(float)
    broad = set()
    cities = set()
    admin = defaultdict(set)

    for place, area, category in rows('localities'):
        if category in BROAD:
            broad.add(place)
        if category in {'Q515', 'Q1549591', 'Q748149'}:
            cities.add(place)
        if area:
            areas[place] = max(float(area) / 1_000_000, areas[place])
    for q, place, point in rows('administrative'):
        admin[q].add((place, point))

    events = defaultdict(list)
    for q, kind, xy, point, start, end, rank, loc, locxy, war in rows('events'):
        events[q].append((kind, xy, point, start, end, rank, loc, locxy))
        if war and war != q and labels[war]:
            parts[q].add(war)
    popularity = Counter(w for ws in parts.values() for w in ws)
    result = []
    exact_dates = {}
    for q, claims in events.items():
        name = labels[q].get('en') or links[q].get('wiki') or english(labels[q])
        zh = chinese(labels[q]) or simplify(links[q].get('wikiZh', ''))
        kinds, points, dates, starts, ends, ranks, _, _ = map(set, zip(*claims))
        if not name or q in excluded:
            skip['unnamed or excluded'] += 1
            continue
        if kinds == {'Q645883'} and not COMBAT.search(name + zh):
            skip['generic non-battle operation'] += 1
            continue
        years = {year(v) for v in starts if v and (q, v) not in missing_precision}
        if not years:
            years = {year(v) for v in dates if v and (q, v) not in missing_precision}
        if len(years) != 1:
            skip['uncertain or no date'] += 1
            continue
        y = years.pop()
        if q == 'Q835015':
            y = -204
        elif q == 'Q2116669':
            y = 219
        last = max((year(v) for v in ends if v), default=y)
        if q == 'Q1141614':
            last = 222
        if not -3400 <= y <= 2024 or last - y > 10:
            skip['out of range or long war'] += 1
            continue

        proxy = NEARBY.get(q)
        own = [] if proxy else sorted(filter(None, (coordinates(p) for p in points)))
        if not own and not proxy:
            places = {(c[6], c[7]) for c in claims if c[7]}
            for choices, limit in [(places, 15000), (admin[q], 5000)]:
                proxies = sorted((areas[p] or limit, p, coordinates(pt)) for p, pt in choices
                                 if p not in broad and coordinates(pt)
                                 and (areas[p] <= limit or (p in cities and areas[p] <= 60000)))
                if proxies:
                    proxy = proxies[0][-1]
                    break
        if not own and not proxy:
            skip['no local point'] += 1
            continue
        x, z = own[0] if own else proxy
        war = CONTEXT.get(q, min(parts[q], key=lambda w: (-popularity[w], w), default=''))
        exact_dates[q] = tuple(sorted(starts - {''} or dates)), tuple(sorted(ends))
        result.append(dict(
            id=q, year=y, lon=x, lat=z, name=name, zh=zh, war=english(labels[war]),
            warZh=chinese(labels[war]), rank=max(int(v or 0) for v in ranks),
            approx=not own or len(own) > 1,
            **({'end': last} if last > y else {}),
            **links[q],
        ))

    # Preserve distinct operations in the same city and year. Only collapse
    # cases in which the dates, name and location all match.
    unique = {}
    for event in sorted(result, key=lambda e: (e['approx'], -e['rank'], e['id'])):
        key = exact_dates[event['id']], event['name'].casefold(), event['lon'], event['lat']
        unique.setdefault(key, event)
    skip['exact duplicates'] = len(result) - len(unique)
    data = sorted(unique.values(), key=lambda e: (e['year'], -e['rank'], e['id']))
    collisions = Counter((e['year'], e['name'], e['lon'], e['lat']) for e in data)
    for e in data:
        if collisions[e['year'], e['name'], e['lon'], e['lat']] > 1 and e.get('wiki'):
            e['name'] = e['wiki']
    english_titles = EVENT_TRANSLATIONS['enTitles']
    english_contexts = EVENT_TRANSLATIONS['enContexts']
    for e in data:
        e['name'] = english_titles.get(e['id'], e['name'])
        e['war'] = english_contexts.get(e['war'], e['war'])
    print('Candidate QIDs:', len(events), 'omitted:', dict(skip))
    print('Index:', len(data), 'years:', data[0]['year'], data[-1]['year'])
    print('Fields present:', {key: sum(bool(e.get(key)) for e in data)
                              for key in ('zh', 'war', 'warZh', 'end', 'approx', 'wiki', 'wikiZh')})
    index = {e['id']: e for e in data}
    assert len(index) == len(data) > 15000
    assert all(e['year'] and -180 <= e['lon'] <= 180 and -90 <= e['lat'] <= 90 for e in data)
    for q, y in {'Q31900': -490, 'Q179591': -216, 'Q830059': 208, 'Q48314': 1815, 'Q38789': 1942}.items():
        assert index[q]['year'] == y, (q, index.get(q))
    assert index['Q38789']['end'] == 1943
    assert index['Q4870632']['name'] != index['Q4870635']['name']  # March and May 1841
    assert all(e['zh'] and e['warZh'] and e['wiki'] and e['wikiZh'] for e in
               sorted((e for e in data if e['year'] <= 1942 <= e.get('end', e['year'])),
                      key=lambda e: -e['rank'])[:10])

    folder = ROOT / 'public' / 'data' / 'battles'
    folder.mkdir(exist_ok=True, parents=True)
    (folder / 'index.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n',
                                       encoding='utf-8')


if __name__ == '__main__':
    build()
