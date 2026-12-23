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
    extended = labels([*polities.values(), *wars.values(), *featured.keys(), *extra])
    active = {e['id'] for e in events}
    # This query already contains labels in every language for the event classes.
    for line in (ROOT/'.cache/battles/names.tsv').open():
        match = re.search(r'/(Q\d+)>\t"(.+)"@([a-z]+)$', line)
        if match and match[3] in LANGS and match[1] in active:
            extended.setdefault(match[1], {})[match[3]] = match[2]
    out = DATA/'labels'
    out.mkdir(exist_ok=True)
    for lang in LANGS:
        def localized(table):
            return {k: extended[qid][lang] for k, qid in sorted(table.items())
                    if extended.get(qid, {}).get(lang)}
        labels_for_lang = localized({**polities, **wars, **{k: k for k in active}})
        labels_for_lang.update(override[lang])
        print(lang, len(labels_for_lang), 'labels, missing featured', set(featured) - labels_for_lang.keys())
        (out/f'{lang}.json').write_text(json.dumps(labels_for_lang, ensure_ascii=False, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    build()
