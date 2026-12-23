"""Generate the atlas's simplified Chinese labels. See docs/names.md."""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
from time import sleep
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from opencc import OpenCC

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache/names'
SOURCE = ROOT / 'public/data/borders/index.json'
OVERRIDES = ROOT / 'scripts/names-overrides.json'
OUT = ROOT / 'public/data/names.json'
LANGUAGES = ['zh-cn', 'zh-hans', 'zh', 'zh-sg', 'zh-tw', 'zh-hk']
API = 'https://www.wikidata.org/w/api.php?'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def fetch(qids):
    query = urlencode(dict(action='wbgetentities', format='json', ids='|'.join(qids),
                           props='labels', languages='|'.join(LANGUAGES + ['en']), maxlag=10))
    req = Request(API + query, headers={
        'User-Agent': 'ChronoAtlasMap/1.0 (https://github.com/oldfashiondeveloper/countries-in-history)'})
    for attempt in range(5):
        try:
            with urlopen(req, timeout=30) as f:
                data = json.load(f)
            if 'entities' not in data:
                raise ValueError(data)
            return {qid: {lang: label['value'] for lang, label in entity.get('labels', {}).items()}
                    for qid, entity in data['entities'].items()}
        except (ValueError, OSError) as exc:
            if attempt == 4:
                raise
            print(exc, flush=True)
            sleep(5 * (attempt + 1))
    raise RuntimeError('Failed to query Wikidata')


def generate(source):
    CACHE.mkdir(exist_ok=True, parents=True)
    cache_file = CACHE / 'labels.json'
    labels = load(cache_file) if cache_file.exists() else {}
    entries = defaultdict(set)
    for row in load(source):
        if not row['name'].startswith('('):
            entries[row['name']].add(row['qid'])
        for group in row.get('memberOf', '').split(';'):
            if group:
                entries.setdefault(group, set())
    overrides = load(OVERRIDES) if OVERRIDES.exists() else {}
    missing = sorted({qid for name, qids in entries.items() if name not in overrides
                      for qid in qids if qid and qid not in labels})
    for i in range(0, len(missing), 50):
        print(f'Loading {i} of {len(missing)}...', flush=True)
        labels.update(fetch(missing[i:i+50]))
        save(cache_file, labels)
        sleep(0.6)

    converter = OpenCC('t2s')
    output = {}
    with (CACHE / 'check.tsv').open('w', encoding='utf-8') as fp:
        for name, qids in sorted(entries.items()):
            candidates = [labels.get(qid, {}) for qid in sorted(qids)]
            # The source occasionally reuses a name for different Wikidata IDs.
            # In that case, use a reviewed label instead of choosing by QID order.
            raw = ''
            if len(candidates) == 1:
                raw = next((candidates[0][lang] for lang in LANGUAGES if lang in candidates[0]), '')
            zh = overrides.get(name, converter.convert(raw))
            if zh:
                output[name] = zh
            print(name, zh, ', '.join(item.get('en','') for item in candidates), sep='\t', file=fp)
    missing = [name for name in entries if not re.search('[\u3400-\u9fff]', output.get(name, ''))]
    if missing:
        raise ValueError(f'Check {CACHE / "check.tsv"} and add translations for {missing}')
    save(OUT, output)
    print(f'{len(output)} / {len(entries)} translated')


if __name__ == '__main__':
    generate(Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE)
