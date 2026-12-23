"""US states and territories from the Newberry Atlas. See docs/americas.md."""
import datetime
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import subprocess
import shapefile
import shapely as geo

CACHE = Path(__file__).resolve().parents[1]/'.cache/louisiana'
SOURCES = {
    'states10': ('https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_1_states_provinces.zip',
                 'efc59726337323058f9446210adc96673179cd344e053666ee3d28cb58ba2b05'),
    'claims10': ('https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_0_disputed_areas.zip',
                 'a250c1cf8ab68898399928a1fa1d5c242eb4de6335cb51a7f7a7f12a9f3c8438'),
    'states': ('https://publications.newberry.org/ahcb/downloads/gis/US_AtlasHCB_StateTerr_Gen01.zip',
               'db6f124d913bdda718fbf4153d5b1abe569cb9b60cb2a4d73b25afb5a258c457'),
    'ne_50m_land': ('https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_land.zip',
                    '0b8e670cf80dce9cbebe2a193bc44ba5602758c22e1fa603980553646d7ff162'),
    'ne_50m_lakes': ('https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_lakes.zip',
                     'f28d42c286d96b57a17aac2cbeb432f8c65532c20063495711fbc64e24666df3')
}


SOURCES['states50'] = ('https://naturalearth.s3.amazonaws.com/50m_cultural/ne_50m_admin_1_states_provinces.zip',
                       '61f79e6705e62a55d6bcf698394295a589af5e24a4b2684c6519dd35c1300bf6')

def records(key):
    url, digest = SOURCES[key]
    path = CACHE/(key + '.zip')
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        subprocess.run(['curl', '-fsSL', '--retry', '3', url, '-o', path], check=True)
    assert sha256(path.read_bytes()).hexdigest() == digest
    with shapefile.Reader(str(path)) as reader:
        for entry in reader.iterShapeRecords():
            yield entry.record, geo.geometry.shape(entry.shape.__geo_interface__).buffer(0)


@lru_cache
def states():
    return list(records('states'))


@lru_cache
def lakes():
    return geo.union_all([g for r, g in records('ne_50m_lakes') if -130 < g.centroid.x < -60 and g.area > .15])


def filtered(geom, minimum=.001):
    return geo.union_all([p for p in geo.get_parts(geom) if p.area > minimum])


@lru_cache
def territory(year):
    date = datetime.date(year, 12, 31)
    # Treat Oregon Country separately while the US and Britain shared access.
    excluded = {'fl_uft', 'gd_purchase', 'or_country', 'ub_area', 'vt_republic', 'tx_republic', 'ds_deseret'}
    if year >= 1821:
        excluded.discard('fl_uft')
    rows = [g for r, g in states() if r[4] <= date <= r[5] and r[2] not in excluded]
    # Independent state generalization leaves tiny slivers at shared borders.
    joined = geo.union_all(rows).buffer(.011, quad_segs=2).buffer(-.011, quad_segs=2)
    return filtered(joined.difference(lakes()).simplify(.025))


def correct(rows):
    confederacy = {p['FromYear']: g for p, g in rows if p['Name'] == 'Confederate States of America'}
    output, extra = [], []
    for p, g in rows:
        first, last = p['FromYear'], p['ToYear']
        name = p['Name']
        # A stray French polygon survives in Wisconsin through 1829, east
        # of the Mississippi ceded in 1763. It overlaps US records after 1783.
        if 1763 <= first <= 1829 and ('French' in name or 'France' in name):
            wisconsin = geo.box(-91.20, 43.20, -90.98, 43.35)
            parts = list(geo.get_parts(g))
            kept = [part for part in parts if not wisconsin.contains(part)]
            if len(kept) < len(parts):
                g = geo.MultiPolygon(kept)
        # Florida and the Gadsden strip change hands within a source interval.
        if (name, first) in {('Spanish Empire', 1820), ('Second Federal Republic of Mexico', 1853)}:
            next_year = first + 1
            output.append(({**p, 'ToYear': first}, g))
            revised = filtered(g.difference(territory(next_year)), .00005)
            extra.append(({**p, 'FromYear': next_year}, revised))
            continue
        if name in {'First Mexican Empire', 'Federated Republic of Mexico',
                    'Centralist Republic of Mexico', 'Second Federal Republic of Mexico'} and first < 1848:
            # The northern provinces, including the area later ceded to the US.
            northern = [h for r, h in states() if r[0] in (45, 114) or (first < 1836 and r[0] == 166)]
            mask = territory(first)
            if first >= 1836:
                mask = mask.union(next(h for r, h in states() if r[0] == 165))
            g = filtered(geo.union_all([g, *northern]).difference(mask).simplify(.018))
        if name == 'Republic of Texas':
            g = filtered(next(h for r, h in states() if r[0] == 165).difference(territory(first)).simplify(.018))
        if p['Name'] != 'United States of America' or not 1783 <= first <= 1897:
            output.append((p, g))
            continue
        changes = [first, *(y for y in (1818, 1821, 1854) if first < y <= last), last + 1]
        for start, end in zip(changes, changes[1:]):
            country = territory(start)
            if start in confederacy:
                country = filtered(country.difference(confederacy[start]))
            (output if start == first else extra).append((
                {**p, 'FromYear': start, 'ToYear': end - 1}, country))
    return output, extra
