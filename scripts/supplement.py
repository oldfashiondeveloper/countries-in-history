"""Merge verified event collections into the base export from battles.py."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from re import sub, fullmatch
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUTPUT = ROOT / 'public/data/battles/index.json'
SOURCES = [
    'china_ancient', 'china_spring', 'china_warring', 'china_threekingdoms',
    'china_imperial', 'china_modern', 'china_republic', 'china_bulk',
    'alexander', 'europe_west', 'europe_central', 'europe_east', 'transitions',
    'rome_punic', 'rome_gaul', 'rome_republic', 'rome_empire', 'islam_expansion',
    'greece_epic', 'greece_classical', 'greece_hellenistic', 'greece_modern',
    'warlords_north', 'warlords_south', 'warlords_west',
    'births_arts', 'births_leaders', 'births_science',
    'milestones', 'milestones_prophet', 'milestones_islam', 'milestones_extra', 'milestones_political', 'treaties',
]


def read(key):
    return json.loads((HERE / (key + '.json')).read_text(encoding='utf-8'))


def normalized(value):
    return sub(r'[^\w]', '', sub(r'[（(].*?[）)]', '', value.casefold()))


def convert(event):
    if 'names' in event:
        names = event['names']
        assert len(names) == 11 and all(names)
        item = convert(dict(start=event['year'], end=event.get('end'), en=names[0], zh=names[1],
                            kind=event.get('kind', 'milestone'), source=event['source'], lat=event['lat'], lon=event['lon']))
        if event.get('uncertain'):
            item['uncertain'] = True
        return item
    if 'id' in event:
        return event.copy()
    key = str(event['start']) + '/' + event['en'] + '/' + event['zh']
    identifier = event.get('qid') or 'H' + sha256(key.encode()).hexdigest()[:12]
    assert fullmatch('Q[0-9]+|H[a-f0-9]{12}', identifier), identifier
    source = event['source']
    assert source.startswith('https://'), source
    item = dict(id=identifier, year=event['start'], name=event['en'], zh=event['zh'],
                lat=event['lat'], lon=event['lon'], kind=event['kind'], approx=True,
                source=source, war='', warZh='', rank={'birth': 82, 'milestone': 90, 'war': 25, 'campaign': 10, 'siege': 7}.get(event['kind'], 5))
    if event['end'] and event['end'] != event['start']:
        item['end'] = event['end']
    return item


def merge(base):
    assert len(base) == 18315, 'Regenerate the base with scripts/battles.py before merging.'
    index = {e['id']:e for e in base}
    seen = set()
    def register(e):
        signatures = {(e['year'],normalized(e[field])) for field in ('zh','name') if e[field]}
        duplicate = bool(seen & signatures)
        seen.update(signatures)
        return duplicate
    # Distinct Wikidata items for the same Sicilian, Iberian, Numidian and Adriatic engagements.
    for duplicate in ['Q1362023', 'Q233363', 'Q233406', 'Q20011035', 'Q97178906',
                      'Q2890429', 'Q11688130']:
        del index[duplicate]
    # The purported battle of Gatae has no verifiable site in Turin.
    del index['Q4871083']
    index['Q125627656'].update(year=712, end=713,
                               source='https://ebrary.net/279456/history/conquest_andalus')
    for key in ['rome_punic', 'rome_gaul', 'rome_empire', 'islam_expansion']:
        for patch in read(key + '_repairs'):
            item = index[patch['id']]
            item.update(patch)
            if item.get('end') == item['year']:
                del item['end']
            if key == 'rome_gaul':
                item['war'] = 'Gallic War'
    index['Q657620'].update(year=-113, approx=True,
                             source='https://assets.cambridge.org/97805218/25207/excerpt/9780521825207_excerpt.pdf')
    index['Q123412084'].update(year=-48, end=-47, approx=True,
                                source='https://api.pageplace.de/preview/DT0400.9780511685606_A24404682/preview-9780511685606_A24404682.pdf')
    for e in index.values():
        register(e)
    for repair in read('china_repairs'):
        e = index[repair['qid']]
        e.update(lon=repair['lon'], lat=repair['lat'], approx=True, source=repair['source'])
    for multiple in ['Q19823647','Q10858072']:
        # Haemus/Shipka and Olbia were each indexed twice.
        del index[multiple]
    for e in read('alexander_repairs'):
        index[e['id']].update(e)
    titles = read('supplement-labels')
    siping_source = 'https://www.mod.gov.cn/gfbw/gfjy_index/16084141.html'
    index['Q3950658'].update(name='First Battle of Siping', zh=titles['Q3950658'], source=siping_source)
    index['Q5027847'].update(zh=titles['Q5027847'], source=siping_source)
    index['Q7525789'].update(zh=titles['Q7525789'], source=siping_source)
    for key in SOURCES:
        batch = read(key)
        n = 0
        for raw in batch:
            e = convert(dict(raw, kind='birth') if key.startswith('births_') else raw)
            if e['id'] in index or register(e):
                continue
            e['collection'] = key
            index[e['id']] = e
            n += 1
        print(key,n,'added,',len(batch)-n,'overlapping candidates')
    for e in index.values():
        year = e['year']
        if e.get('collection') == 'rome_gaul' and e['id'] != 'Q202161':
            e['war'] = 'Gallic War'
        if e['war'] == 'Gallic War':
            e['warZh'] = index['Q202161']['zh']
        if e['id'] == 'Q42937':
            e.update(rank=100, wiki='Trojan War', wikiZh=e['zh'])
        if e.get('collection') == 'alexander' or (e['id'] in ['Q11892360','Q213074','Q131564123'] or
                e['war'] in {'Wars of Alexander the Great', "Alexander's Balkan campaign",
                             'Indian campaign of Alexander the Great'} and -336 <= year <= -323):
            e['war'], e['warZh'] = 'Wars of Alexander the Great', titles['alexander']
            if e['name']==e['war']:
                e['war']=''
        if e.get('collection','').startswith('china_') and -236<=year<=-221 and e['id'] not in ['Q1767890','Q2986801']:
            e['war'],e['warZh']='Qin wars of unification',titles['unification']
            e['rank'] = 55 if titles['conquest'] in e['zh'] else 30
    rows = sorted(index.values(),key=lambda b:(b['year'],-b['rank'],b['id']))
    print(len(rows),'records,',sum(e['approx'] for e in rows),'approximate,',sum(bool(e['zh']) for e in rows),'Chinese labels')
    print(Counter(e.get('kind') for e in rows))
    return rows


if __name__ == '__main__':
    base = json.loads(Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else OUTPUT.read_text())
    data = merge(base)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,separators=(',', ':'))+'\n')
