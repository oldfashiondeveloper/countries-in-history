"""Build per-language search and map dictionaries from public Wikidata labels."""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from time import sleep
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'public/data'
CACHE = ROOT / '.cache/names'
LANGS = 'de es fr id it ja ko pt ru'.split()
CACHE.mkdir(parents=True, exist_ok=True)


def read(file):
    return json.loads(file.read_text(encoding='utf8'))


def labels(ids):
    path = CACHE / 'intl.json'
    values = read(path) if path.exists() else {}
    missing = sorted(set(ids) - values.keys())
    for i in range(0, len(missing), 50):
        print('Wikidata translations', i, 'of', len(missing), flush=True)
        query = urlencode(dict(action='wbgetentities', format='json', ids='|'.join(missing[i:i + 50]),
                               props='labels', languages='|'.join(LANGS), maxlag=10))
        req = Request('https://www.wikidata.org/w/api.php?' + query,
                      headers={'User-Agent': 'ChronoAtlas/1.0 (https://countryhistory.org/)'})
        for attempt in range(5):
            try:
                with urlopen(req, timeout=35) as resp:
                    entities = json.load(resp)['entities']
                break
            except (OSError, ValueError, KeyError):
                if attempt == 4:
                    raise
                sleep(4 * (attempt + 1))
        for key, obj in entities.items():
            values[key] = {k: v['value'] for k, v in obj.get('labels', {}).items()}
        path.write_text(json.dumps(values, ensure_ascii=False))
        sleep(0.65)
    return values


def build():
    borders = read(DATA/'borders/index.json')
    events = read(DATA/'battles/index.json')
    names = defaultdict(set)
    for row in borders:
        if re.fullmatch('Q[0-9]+', row['qid']):
            names[row['name']].add(row['qid'])
    polities = {k: next(iter(v)) for k, v in names.items() if len(v) == 1}
    contexts = {e['war'] for e in events if e['war']}
    parents = defaultdict(set)
    # Reuse the QLever exports from battles.py. Match only unambiguous names.
    for file in ['conflict', 'wars']:
        for line in (ROOT/f'.cache/battles/{file}.tsv').open():
            match = re.search(r'/(Q\d+)>\t"(.+)"@en$', line)
            if match and match[2] in contexts:
                parents[match[2]].add(match[1])
    wars = {k: next(iter(v)) for k, v in parents.items() if len(v) == 1}
    featured = read(DATA/'highlights.json')
    override = read(ROOT/'scripts/label-overrides.json')
    extra = [e['id'] for e in events if e.get('collection') and e['id'].startswith('Q')]
    needed = [qid for name,qid in polities.items() if not all(name in override[k] for k in LANGS)]
    extended = labels([*needed, *wars.values(), *featured.keys(), *extra])
    active = {e['id'] for e in events}
    milestones = {}
    for collection in {e['collection'] for e in events if e.get('kind') in ('milestone', 'birth')} - {'china_modern'}:
        for entry in read(ROOT / 'scripts' / (collection + '.json')):
            milestones[entry['names'][0]] = dict(zip('en zh ja ko fr de es pt it ru id'.split(),entry['names']))
    # This query already contains labels in every language for the event classes.
    for line in (ROOT/'.cache/battles/names.tsv').open():
        match = re.search(r'/(Q\d+)>\t"(.+)"@([a-z]+)$', line)
        if match and match[3] in LANGS and match[1] in active:
            extended.setdefault(match[1], {})[match[3]] = match[2]
    out = DATA/'labels'
    out.mkdir(exist_ok=True)
    context = {}
    for lang in LANGS:
        def localized(table):
            return {k: extended[qid][lang] for k, qid in sorted(table.items())
                    if extended.get(qid, {}).get(lang)}
        context[lang] = localized({**polities, **wars})
        context[lang].update({k: v for k, v in override[lang].items() if k not in active})
        # Preserve reviewed titles. Import Wikidata only for newly added IDs.
        path = out / f'{lang}.json'
        titles = localized({k: k for k in active})
        titles.update({k: v for k, v in read(path).items() if k in active})
        titles.update({k: v for k, v in override[lang].items() if k in active})
        titles.update({e['id']: milestones[e['name']][lang] for e in events
                       if e['name'] in milestones and e.get('kind') in ('milestone', 'birth')})
        save_titles(path, titles, active)
    save_titles(out / 'en.json', {e['id']: e['name'] for e in events}, active)
    chinese = read(out / 'zh.json')
    save_titles(out / 'zh.json', {e['id']: e['zh'] or chinese.get(e['id']) for e in events}, active)
    (DATA / 'label-context.json').write_text(json.dumps(context, ensure_ascii=False, indent=2) + '\n')


def save_titles(path, titles, active):
    missing = active - {k for k, v in titles.items() if v}
    if missing:
        raise ValueError(f'Add titles in {path} for {sorted(missing)}')
    path.write_text(json.dumps(titles, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(path.stem, len(titles), 'event titles')


if __name__ == '__main__':
    build()
