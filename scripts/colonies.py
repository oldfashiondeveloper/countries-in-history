"""Generalized claims and colonial administrations, separate from control. See docs/americas.md."""
import json
from pathlib import Path
from pyproj import Geod
import shapely as s
from shapely import box, Polygon
from correct_america import filtered, states, records, lakes, territory

root = Path(__file__).resolve().parents[1]
sources = {
  'canada': 'https://www.canada.ca/en/canadian-heritage/services/historical-boundaries-canada.html',
  'canadaHistory': 'https://www.canada.ca/en/immigration-refugees-citizenship/corporate/publications-manuals/discover-canada/read-online/canadas-history.html',
  'rupert': 'https://www.canadashistory.ca/explore/exploration/rupert-s-land',
  'france': 'https://www.loc.gov/item/73694932/',
  'paris': 'https://history.state.gov/milestones/1750-1775/treaty-of-paris',
  'line': 'https://history.state.gov/milestones/1750-1775/proclamation-line-1763',
  'spain': 'https://www.nps.gov/elte/learn/historyculture/index.htm',
  'oregon': 'https://history.state.gov/milestones/1830-1860/oregon-territory',
  'louisiana': 'https://www.loc.gov/collections/louisiana-european-explorations-and-the-louisiana-purchase/articles-and-essays/a-question-of-boundaries/',
  'purchase': 'https://www.openhistoricalmap.org/relation/2692793',
  'delta': 'https://www.nps.gov/locations/lowermsdeltaregion/history-and-culture-of-the-mississippi-delta-region.htm',
  'portugal': 'https://www.loc.gov/rr/hispanic/portam/view.html',
}
colors = {'France':'#5597e0','Spain':'#f5b546','Great Britain':'#df786c','United States of America':'#64afc2',
          'Canada':'#db8171','Portugal':'#7fb783','Great Britain;United States of America':'#ad9ed5'}
items = []
geod = Geod(ellps='WGS84')


def add(name, parent, start, end, geo, x, y, source, qid, wiki=None):
    g = filtered(geo.simplify(.009), .015)
    g = s.set_precision(g, .001)
    g = s.orient_polygons(g, exterior_cw=True)
    assert g.is_valid and s.contains_xy(g, x, y), (name, start, x, y)
    area = round(abs(geod.geometry_area_perimeter(g)[0]) / 1e6)
    items.append(dict(id=-1-len(items), name=name, memberOf=parent, qid=qid, wiki='' if name in {'Maritime colonies', 'British Florida'} else (wiki or name),
                      lon=x, lat=y, area=area, to=end, chunk=-1, color=colors[parent],
                      source=sources[source], coordinates=[s.geometry.mapping(p)['coordinates'] for p in s.get_parts(g)],
                      **{'from':start}))


old = {r[0]:g for r,g in states()}
purchase = s.geometry.shape(json.loads((root/'scripts/louisiana.geojson').read_text())['geometry'])
add('Louisiana Purchase','United States of America',1804,1817,purchase,-100,41,'purchase','Q193155')
provs = {r['iso_3166_2'][3:]:g for r,g in records('states50') if r['adm0_a3']=='CAN'}
def region(*codes):
    return s.union_all([provs[c] for c in codes]).difference(lakes())

# Use only external coasts and cross-border limits as geographic references.
# The Atlantic colonies predate Confederation. Labrador's interior was contested.
can = region(*[c for c in provs if c!='NL'])
newfoundland = region('NL')
island = newfoundland.intersection(box(-60,46,-52,51.66))
add('Newfoundland','Great Britain',1713,1762,island,-56,49,'canadaHistory','Q2984260','Newfoundland Colony')
add('Newfoundland and Labrador','Great Britain',1763,1906,newfoundland,-61,54,'canada','Q2984260','Newfoundland Colony')
add('Dominion of Newfoundland','Great Britain',1907,1933,newfoundland,-61,54,'canada','Q38610')
add('Newfoundland and Labrador','Great Britain',1934,1948,newfoundland,-61,54,'canada','Q2984260','Newfoundland Colony')
lowlands = Polygon([(-92,41),(-92,48),(-88.6,49.6),(-83,48),(-80.2,48.2),(-77,48.6),(-73,49),(-70,50.6),(-65,51.8),(-57,52),(-57,41)])
river = region('ON','QC').intersection(lowlands)
maritime = region('NB','NS','PE')
add('Acadia','France',1605,1712,maritime,-66,46.5,'france','Q2822228')
add('Maritime colonies','Great Britain',1713,1866,maritime,-66,46.5,'canadaHistory','','Maritime provinces')
add('Prince Edward Island','Great Britain',1867,1872,region('PE'),-63.6,46.4,'canada','Q1978')
add('Canada (New France)','France',1608,1662,river.intersection(box(-76.2,43,-57,60)),-72,48,'france','Q2569593')
add('Canada (New France)','France',1663,1762,river,-73,47.5,'france','Q2569593')
add('Province of Quebec','Great Britain',1763,1790,river,-73,47.5,'paris','','Province of Quebec (1763–1791)')
divide = Polygon([(-94,39),(-75,39),(-74.5,45.2),(-75.7,45.45),(-77.7,45.6),(-79.55,47.1),(-79.55,51),(-94,51)])
add('Upper Canada','Great Britain',1791,1840,river.intersection(divide),-81,44.2,'canadaHistory','Q795427')
add('Lower Canada','Great Britain',1791,1840,river.difference(divide),-73,47.5,'canadaHistory','Q1134180')
add('Province of Canada','Great Britain',1841,1866,river,-73,47.5,'canada','Q1121436')
# Generalized drainage divide. The western and northern limits were never surveyed by the charter.
basin = Polygon([(-116,48),(-115.3,51),(-117.7,52.1),(-113,54.5),(-108,55.8),(-106,58.5),
 (-101,60),(-105,63),(-101,65.7),(-94,67.7),(-86,68),(-78,63),(-74,62),(-69,61),
 (-67,56),(-65,54),(-63,52),(-68,49),(-78,46),(-87,47),(-100,47)])
rupert = can.intersection(basin).difference(river).difference(maritime)
add("Rupert's Land",'Great Britain',1670,1869,rupert,-100,54.5,'rupert','','Rupert\'s Land')
west = region('BC')
mainland = s.union_all([p for p in s.get_parts(can) if p.area>200 or p.centroid.y<60])
northwest = mainland.difference(s.union_all([river,maritime,rupert,west]))
add('North-Western Territory','Great Britain',1821,1869,northwest,-124,63,'canada','','North-Western Territory')
add('British Pacific Northwest','Great Britain',1846,1857,west,-124,54,'oregon','','New Caledonia (Canada)')
add('British Columbia','Great Britain',1858,1870,west,-124,54,'canada','','Colony of British Columbia (1858–1866)')
dominion = s.union_all([river,region('NS','NB')])
add('Dominion of Canada','Canada',1867,1869,dominion,-73,47.5,'canada','Q16','Canadian Confederation')
for start,end,g in [(1870,1870,mainland.difference(west).difference(provs['PE'])),
                    (1871,1872,mainland.difference(provs['PE'])),(1873,1879,mainland),(1880,1931,can)]:
    add('Dominion of Canada','Canada',start,end,g,-102,55,'canada','Q16','Canadian Confederation')

# Mississippi Valley, Ohio Country and the Great Lakes. These are claims, not settlement density.
east = territory(1783).union(old[203])
mountains = Polygon([(-100,30.9),(-85,30.9),(-84,33),(-83,35),(-81.3,36.6),(-79.4,38),(-78.5,40),
                     (-77.8,41.5),(-79,42.5),(-79,48),(-99,51)])
interior = east.intersection(mountains)
coast = east.difference(interior)
delta = territory(1822).difference(territory(1803)).intersection(box(-91,24,-79,31.1))
florida = delta.intersection(box(-87.64,24,-79,31.1))
add('French Louisiana','France',1682,1762,purchase.union(interior),-96,39,'delta','','Louisiana (New France)')
add('Thirteen Colonies','Great Britain',1733,1775,coast,-78,36.5,'line','Q179997')
add('British interior claims','Great Britain',1763,1782,interior,-86,40,'line','','Royal Proclamation of 1763')
add('Spanish Louisiana','Spain',1763,1802,purchase,-100,41,'paris','','Louisiana (New Spain)')
add('Spanish Florida','Spain',1565,1762,florida,-81.6,28.6,'paris','','Spanish Florida')
add('British Florida','Great Britain',1763,1782,delta,-81.6,28.6,'paris','','British Florida')
add('Spanish Florida','Spain',1783,1820,florida,-81.6,28.6,'louisiana','','Spanish Florida')
add('Oregon Country','Great Britain;United States of America',1818,1845,old[150],-119,46,'oregon','','Oregon Country')
southwest = s.union_all([old[45],old[114],old[166]])
add('Northern New Spain','Spain',1690,1768,southwest.intersection(box(-111,24,-92,37)),-100,31,'spain','','New Spain')
add('Northern New Spain','Spain',1769,1821,southwest,-111,37,'spain','','New Spain')
# The meridian in the Treaty of Tordesillas is uncertain. Use a rounded reference longitude.
land = s.union_all([g for _,g in records('ne_50m_land') if g.intersects(box(-55,-31,-34,2))])
brazil = land.intersection(box(-48.6,-30,-34,1))
add('Portuguese Brazil','Portugal',1534,1749,brazil,-43,-13,'portugal','','Colonial Brazil')
(root/'public/data/claims.json').write_text(json.dumps(items, ensure_ascii=False, separators=(',',':'))+'\n')
print(len(items),'claim intervals')
