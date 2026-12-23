"""Separate the 1946–47 Northeast and Korean occupation zones from foreign states."""
import shapely as s
from correct_america import records


def correct(rows):
    result = rows.copy()
    ussr = 'Union of Soviet Socialist Republics'
    usa = 'United States of America'
    roc = 'Republic of China'

    def find(name, year):
        i, = [i for i, (p, _) in enumerate(rows)
              if p['Name'] == name and p['FromYear'] <= year <= p['ToYear']]
        return i

    def shape(name, year):
        return s.set_precision(rows[find(name, year)][1], 1e-5)

    def put(name, year, geom):
        i = find(name, year)
        p = rows[i][0]
        assert p['FromYear'] == p['ToYear'] == year
        assert geom.is_valid and not geom.is_empty
        result[i] = p, geom

    # Reuse the shared external edges. Isolate the single contiguous component
    # around Harbin so other historical frontiers in Central Asia stay unchanged.
    mask = shape("People's Republic of China", 1950)
    # The simplified Amur line crosses the city of Heihe. Use the river
    # reach from Natural Earth within a small window on the two-country edge.
    heihe = s.box(126.8, 49.8, 128.0, 50.6)
    river = next(g for r, g in records('states50') if r['iso_3166_2'] == 'CN-HL')
    mask = mask.difference(heihe).union(s.set_precision(river, 1e-5).intersection(heihe))
    zones = [
        (ussr, "Democratic People's Republic of Korea", 'Korea (Soviet zone)', 'Soviet Civil Administration'),
        (usa, 'Republic of Korea', 'Korea (US zone)', 'United States Army Military Government in Korea'),
    ]
    for year in (1946, 1947):
        soviet = shape(ussr, year)
        northeast, = [p for p in s.get_parts(soviet.intersection(mask)) if s.contains_xy(p, 126.64, 45.75)]
        assert 150 < northeast.area < 151 and s.contains_xy(northeast, 121.26, 38.81)
        china = shape(roc, year).union(northeast)
        assert not s.contains_xy(china, 131.9, 43.1)
        put(roc, year, china)
        for name, reference, label, wiki in zones:
            territory = soviet.difference(northeast) if name == ussr else shape(name, year)
            zone = shape(reference, 1948)
            assert zone.difference(territory).area < 0.03
            zone = s.union_all([part for part in s.get_parts(zone.intersection(territory)) if part.area > 0])
            put(name, year, territory.difference(zone))
            if year == 1946:
                props = dict(rows[find(name, year)][0], Name=label, Wikidata='', SeshatID='',
                             Wikipedia=wiki, MemberOf='', FromYear=1946, ToYear=1947)
                result.append((props, zone))
    return result
