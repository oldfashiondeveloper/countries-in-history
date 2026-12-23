"""Optional, nonexclusive claims over the political layer. See docs/disputes.md."""
import shapely as s
from pyproj import Geod
from borders import label_point
from correct_america import records
import disputes_asia
import disputes_west


def build(items):
    geod = Geod(ellps='WGS84')

    def add(name, start, end, geometry, parties, administrator, source):
        g = s.set_precision(geometry.simplify(.003), .00001)
        g = s.orient_polygons(g.segmentize(.5), exterior_cw=True)
        assert g.is_valid and not g.is_empty and len(set(parties)) >= 2
        assert not administrator or administrator in parties
        lon, lat = label_point(g)
        area = abs(geod.geometry_area_perimeter(g)[0]) / 1e6
        items.append(dict(id=-1-len(items), name=name, memberOf='', qid='', wiki='',
                          parties=parties, administrator=administrator, source=source,
                          lon=lon, lat=lat, area=round(area, 2) if area < 10 else round(area),
                          to=end, chunk=-1, **{'from': start},
                          coordinates=[s.geometry.mapping(p)['coordinates'] for p in s.get_parts(g)]))

    disputes_asia.build(add)
    disputes_west.build(add)
    areas = {r['BRK_A3']: g for r, g in records('claims10')}
    # The two Natural Earth polygons meet along the berm.
    add('Western Sahara', 1991, 2024, areas['B19'] | areas['B28'],
        ['Morocco', 'Frente Polisario (SADR)'], '',
        'https://peacekeeping.un.org/en/factsheet/minurso')
    add('Halaib Triangle', 2000, 2024, areas['B93'], ['Egypt', 'Sudan'], 'Egypt',
        'https://assets.publishing.service.gov.uk/media/69285cc0ce50d215cae96149/Egypt_Toponymic_Factfile.pdf#page=6')
    add('Abyei Area', 2011, 2024, areas['B13'], ['Sudan', 'South Sudan'], '',
        'https://peacekeeping.un.org/en/mission/unisfa')
