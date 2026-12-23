"""Approximate precolonial political cores. Sources and limits in docs/africa.md."""

import shapely as s

from correct_expansion import polygons


# Each line is an inclusive interval, a polity, a Wikipedia page, a Wikidata
# entity if identified, any superseded atlas claim and a lon/lat control ring.
# Sites with city, ethnonym or modern administrative pages omit the QID.
CORES = """
-2300:-1501|Kingdom of Kerma|Kerma culture|||30.03,20.9 30.66,20.4 30.93,19.64 30.93,18.75 31.58,18.33 31.88,17.93 31.47,17.65 30.64,18.03 30.2,18.62 30.01,19.56 29.73,20.39
-750:-550|Dʿmt|Dʿmt|Q139315||38.12,14.2 38.36,14.75 38.74,15.05 39.23,14.93 39.58,14.42 39.49,13.93 38.88,13.7 38.4,13.83
-400:500|Garamantian Kingdom|Garamantes|||11.12,26.74 11.92,27.15 13.15,27.23 14.33,27.05 14.92,26.72 14.73,25.87 14.02,25.3 13.45,25.59 13.05,26.05 12,26.18
1300:1449|Kingdom of Benin|Kingdom of Benin|Q171203||5.1,6.35 5.34,6.86 5.91,6.93 6.18,6.58 6.09,6.01 5.48,5.9
1450:1896|Kingdom of Benin|Kingdom of Benin|Q171203|British Gold Coast|4.56,6.24 4.85,6.94 5.58,7.35 6.19,7.33 6.57,6.94 6.67,6.18 6.28,5.67 5.65,5.48 5.16,5.73
1100:1599|Kingdom of Ife|Ifẹ|||4.07,7.38 4.23,7.8 4.69,7.93 5.03,7.56 4.86,7.16 4.41,7.04
1625:1723|Kingdom of Dahomey|Dahomey|Q468814||1.72,7.01 1.72,7.37 1.93,7.58 2.28,7.46 2.39,7.11 2.16,6.94
1550:1723|Kingdom of Allada|Kingdom of Ardra|Q640010||1.85,6.76 1.97,6.97 2.39,6.95 2.56,6.71 2.27,6.46 2.02,6.52
1650:1726|Kingdom of Whydah|Kingdom of Whydah|Q1716449||1.78,6.2 1.85,6.52 2.13,6.53 2.31,6.43 2.27,6.15
1724:1726|Kingdom of Dahomey|Dahomey|Q468814||1.68,7.47 2.1,7.66 2.45,7.31 2.56,6.71 2.27,6.46 1.88,6.6 1.71,6.99
1727:1893|Kingdom of Dahomey|Dahomey|Q468814|Oyo Empire|1.43,6.97 1.54,7.67 1.99,8.09 2.37,7.79 2.49,7.22 2.42,6.74 2.29,6.16 1.82,6.18 1.72,6.69
1450:1548|Jolof Empire|Jolof Empire|Q760893|Mali Empire|-16.72,15.78 -16.08,16.09 -15.13,16.12 -14.59,15.58 -14.52,14.88 -15.01,14.43 -16.08,14.52 -16.82,14.85
1549:1889|Kingdom of Jolof|Kingdom of Jolof|Q16850784|French Africa|-16,15.56 -15.77,15.86 -15.18,15.92 -14.66,15.56 -14.62,15.02 -14.98,14.68 -15.7,14.83
1549:1885|Kingdom of Cayor|Cayor|Q1052040|French Africa|-17.21,14.77 -16.96,15.18 -16.52,15.83 -16.13,15.83 -15.95,15.54 -15.88,15.07 -16.2,14.76 -16.83,14.59
1537:1866|Kaabu Empire|Kaabu|Q862478|Mali Empire|-15.18,12.11 -15.26,12.8 -14.89,13.3 -14.01,13.43 -13.1,13.18 -12.75,12.43 -13.08,11.76 -13.68,11.36 -14.61,11.52
1100:1804|Kingdom of Kano|Kingdom of Kano|Q6412613||7.97,11.92 8.19,12.36 8.59,12.73 9.1,12.71 9.63,12.32 9.72,11.74 9.24,11.28 8.64,11.16 8.08,11.53
1400:1804|Kingdom of Katsina|Kingdom of Katsina|Q20190927||6.93,12.92 7.21,13.45 7.74,13.61 8.19,13.39 8.45,12.9 8.24,12.49 7.81,12.14 7.16,12.3
1450:1804|Kingdom of Zazzau|Kingdom of Zazzau|Q8067629||6.82,10.98 7.12,11.62 7.69,11.93 8.03,11.66 8.43,11.17 8.57,10.58 8.11,10.04 7.41,9.95 6.91,10.5
1700:1804|Kingdom of Gobir|Gobir|Q1533541||5.12,13.76 5.47,14.17 6.09,14.34 6.69,13.89 6.76,13.24 6.34,12.94 5.63,13.01
1568:1892|Sultanate of Bagirmi|Sultanate of Bagirmi|Q1472873|Bornu Empire|15.37,11.02 15.44,11.74 15.84,12.12 16.79,12.27 17.48,11.84 17.57,11.13 17.02,10.37 16.13,10.21 15.61,10.58
1500:1895|Kingdom of Wagadugu|Mossi Kingdoms|||-2.54,12.44 -2.22,12.9 -1.55,13.15 -0.76,13.03 -0.41,12.67 -0.32,12.01 -1,11.45 -1.81,11.38 -2.39,11.78
1550:1895|Kingdom of Yatenga|Mossi Kingdoms|||-3.31,13.67 -2.82,14.31 -2.15,14.39 -1.53,13.98 -1.45,13.39 -2.1,13.04 -2.86,13.09
1725:1895|Imamate of Futa Jallon|Imamate of Futa Jallon|Q760741|French Africa|-13.02,10.52 -12.82,11.36 -12.44,12.02 -11.62,12.18 -10.84,11.82 -10.52,11.1 -10.82,10.35 -11.42,9.81 -12.2,9.85
1776:1858|Imamate of Futa Toro|Imamate of Futa Toro|Q861795||-15.91,16.45 -15.45,16.78 -14.54,16.64 -13.47,16 -12.94,15.32 -12.98,14.96 -13.34,15.05 -14.28,15.74 -15.12,16.03 -15.76,16.03
1710:1896|Kong Empire|Kong Empire|Q1587244|French Africa|-5.42,9.08 -5.09,9.73 -4.54,10.54 -4.25,11.32 -3.67,11.56 -3.18,11.07 -3.48,10.41 -3.22,9.91 -3.69,9.18 -4.31,8.57 -5,8.6
1878:1890|Wassoulou Empire|Samorian State|Q568712|French Africa|-10.51,10.23 -10.36,11.07 -9.73,11.73 -8.83,11.82 -7.66,11.37 -7.21,10.44 -7.52,9.58 -8.44,9.18 -9.39,9.14
1892:1897|Wassoulou Empire|Samorian State|Q568712|French Africa|-8.14,8.78 -7.82,9.48 -7.36,10.05 -6.56,10.04 -5.75,9.59 -5.46,8.93 -5.87,8.18 -6.63,7.72 -7.46,7.99
1650:1729|Akwamu Empire|Akwamu Empire|Q1791839||-0.93,5.85 -0.68,6.31 -0.2,6.58 0.37,6.49 0.68,6.22 0.29,5.81 -0.23,5.62
1600:1700|Kingdom of Denkyira|Kingdom of Denkyira|Q1164302||-2.59,6.08 -2.32,6.51 -1.82,6.63 -1.23,6.38 -1.18,5.99 -1.67,5.67 -2.19,5.74
1450:1499|Sultanate of Agadez|Sultanate of Agadez|Q1502813||7.27,16.99 7.52,17.84 8.13,18.82 8.62,19.11 9.22,18.71 9.26,17.71 8.59,16.76 7.93,16.51
1600:1899|Sultanate of Agadez|Sultanate of Agadez|Q1502813||7.27,16.99 7.52,17.84 8.13,18.82 8.62,19.11 9.22,18.71 9.26,17.71 8.59,16.76 7.93,16.51
1753:1853|Kingdom of Kaarta|Kaarta|Q924833||-10.37,14.54 -10.02,15.28 -9.57,15.59 -8.81,15.52 -8.44,14.87 -8.71,14.02 -9.55,13.67 -10.14,13.96
1800:1897|Kingdom of Kénédougou|Kénédougou Kingdom|Q15824804|French Africa|-6.37,11.54 -6.08,12.1 -5.3,12.11 -4.78,11.53 -4.79,10.77 -5.56,10.25 -6.11,10.62
1700:1884|Aro Confederacy|Aro Confederacy|Q761370||7.43,5.34 7.54,5.76 7.91,5.89 8.26,5.67 8.23,5.25 7.94,5.03 7.61,5.11
1700:1889|Kingdom of Bamum|Kingdom of Bamum|Q1629505||10.52,5.49 10.61,6.02 10.92,6.26 11.31,6.17 11.47,5.78 11.27,5.32 10.89,5.16
1390:1439|Kingdom of Kongo|Kingdom of Kongo|Q796583||13.37,-6.66 13.3,-6.07 13.84,-5.53 14.68,-5.39 15.11,-5.97 15.01,-6.84 14.17,-7.12
1709:1884|Kingdom of Kongo|Kingdom of Kongo|Q796583||12.68,-6.18 13.61,-5.85 14.35,-5.35 15.37,-5.09 15.98,-5.63 15.64,-6.84 14.94,-7.64 13.81,-7.76 13.11,-7.28
1660:1749|Kingdom of Lunda|Lunda Empire|Q1796223||21.17,-8.34 21.71,-7.45 22.48,-7.06 23.57,-7.18 24.01,-7.83 23.83,-8.75 23.18,-9.48 22.08,-9.32
1750:1889|Kingdom of Lunda|Lunda Empire|Q1796223||18.92,-8.51 19.51,-7.47 20.98,-7.01 21.74,-6.27 23.19,-6.55 24.05,-7.17 24.47,-8.54 24.07,-9.43 23.16,-10.38 21.74,-10.19 20.66,-9.26 19.38,-9.25
1600:1888|Luba Empire|Luba Empire|Q1768252||24.73,-7.7 25.47,-6.75 26.34,-6.29 27.48,-6.5 28.28,-7.05 28.75,-8.01 28.02,-8.54 27.61,-9.49 26.74,-10.1 25.59,-9.69 24.86,-8.87
1650:1889|Kuba Kingdom|Kuba Kingdom|Q209327||20.05,-4.92 20.42,-4.36 21.21,-4.02 22.13,-4.23 22.82,-4.81 22.65,-5.53 21.77,-5.91 20.99,-5.77 20.38,-5.54
1550:1882|Kingdom of Loango|Kingdom of Loango|Q1479630||10.75,-3.49 11.43,-3.1 12.09,-3.18 12.8,-3.86 12.79,-4.52 12.29,-4.98 11.66,-5.09
1500:1670|Kingdom of Ndongo|Kingdom of Ndongo|Q1796232||13.75,-9.43 14.07,-8.88 14.74,-8.29 15.61,-8.17 16.42,-8.66 16.69,-9.53 15.98,-10.08 14.93,-10.09 14.16,-9.84
1550:1743|Kingdom of Matamba|Kingdom of Matamba|Q973988||16.13,-8.21 16.59,-7.43 17.46,-7.04 18.32,-7.55 18.51,-8.31 18.04,-9.28 17.35,-9.42 16.9,-8.56
1600:1879|Tio Kingdom|Tio Kingdom|Q4778463||14.14,-3.37 14.58,-2.29 15.41,-1.96 16.02,-2.32 16.47,-3.12 16.52,-3.88 15.66,-4.34 14.85,-4.13
1550:1893|Kingdom of Bunyoro|Bunyoro|Q889897||30.5,1.24 30.95,2.17 31.47,2.38 32.01,2.17 32.42,1.7 32.03,1.06 31.74,0.77 31.15,0.88
1600:1749|Kingdom of Buganda|Buganda|Q473748||31.91,0.26 32.04,0.86 32.54,1.02 33.08,0.83 33.24,0.31 32.73,-0.07 32.18,-0.11
1750:1893|Kingdom of Buganda|Buganda|Q473748||31.2,-0.54 31.29,0.23 31.8,0.76 32.05,1.08 32.62,1.53 33.06,1.28 33.31,0.52 32.95,-0.42 32.26,-0.78 31.62,-0.96
1700:1849|Kingdom of Rwanda|Kingdom of Rwanda|Q889884||29.42,-2.39 29.65,-1.9 30.08,-1.79 30.25,-2.19 29.96,-2.55 29.64,-2.59
1850:1896|Kingdom of Rwanda|Kingdom of Rwanda|Q889884||29.03,-2.21 29.27,-1.68 29.93,-1.35 30.43,-1.54 30.69,-2.19 30.29,-2.52 29.84,-2.75 29.39,-2.6
1700:1898|Kingdom of Burundi|Kingdom of Burundi|Q1192936||29.24,-3.14 29.56,-2.79 29.96,-2.72 30.43,-2.89 30.61,-3.52 30.22,-4.02 29.63,-4.18 29.34,-3.72
1700:1893|Kingdom of Ankole|Ankole|Q538636||29.95,-0.77 30.27,-0.13 30.79,0.17 31.22,-0.1 31.21,-0.66 30.86,-1.07 30.27,-1.15
1750:1894|Kingdom of Karagwe|Kingdom of Karagwe|Q28455505||30.68,-1.44 30.94,-1.14 31.39,-1.01 31.62,-1.45 31.55,-2.07 31.07,-2.36 30.79,-2.03
1830:1875|Kingdom of Tooro|Tooro Kingdom|Q889912||29.92,0.49 30.2,0.99 30.53,1.13 30.94,0.77 30.84,0.32 30.35,0.02 30.09,0.15
1891:1893|Kingdom of Tooro|Tooro Kingdom|Q889912||29.92,0.49 30.2,0.99 30.53,1.13 30.94,0.77 30.84,0.32 30.35,0.02 30.09,0.15
1500:1799|Maravi Empire|Maravi|Q1292987||32.51,-13.74 33.25,-12.59 34.09,-12.46 34.87,-13.56 35.85,-14.42 35.56,-15.43 34.76,-15.76 33.96,-15.27 33.09,-14.97
1740:1894|Kingdom of Kazembe|Kazembe|Q5675285||28.02,-9.54 28.42,-8.89 29.04,-8.62 29.61,-9.24 29.75,-10.15 29.06,-11.27 28.44,-11.18 28.52,-10.63
1220:1299|Kingdom of Mapungubwe|Kingdom of Mapungubwe|Q98085401||28.59,-22.06 29.14,-21.76 29.84,-21.83 30.22,-22.14 29.92,-22.55 29.28,-22.62 28.7,-22.47
1300:1450|Kingdom of Great Zimbabwe|Kingdom of Great Zimbabwe|Q596092||29.36,-20.33 29.69,-19.49 30.54,-18.94 31.48,-19.22 32.12,-19.93 31.81,-20.75 31.04,-21.22 30.11,-21.18
1450:1692|Mutapa Empire|Mutapa Empire|Q854468||29.08,-16.82 29.73,-16.22 30.74,-15.83 31.88,-15.75 32.83,-16.29 33.2,-17.07 32.43,-18.07 31.59,-18.56 30.27,-18.32 29.37,-17.73
1490:1682|Kingdom of Butua|Kingdom of Butua|Q986881||26.86,-20.32 27.38,-19.47 28.26,-19.06 29.28,-19.42 29.88,-20.12 29.46,-20.99 28.58,-21.45 27.37,-21.19
1683:1834|Rozvi Empire|Rozvi Empire|Q986822||26.87,-20.49 27.52,-19.07 28.48,-18.57 29.41,-18.23 30.93,-18.87 31.72,-19.36 31.76,-20.02 31.18,-20.79 30.09,-21.21 28.83,-21.46 27.58,-21.16
1840:1892|Ndebele Kingdom|Mthwakazi|Q1193853|British Africa|26.66,-19.71 27.21,-18.98 28.19,-18.43 29.08,-18.58 29.87,-19.22 30.31,-20.11 29.57,-21.19 28.39,-21.69 27.39,-21.09
1835:1894|Gaza Empire|Gaza Empire|Q3780537||32.2,-23.62 32.37,-22.31 33.43,-21.51 34.66,-21.6 35.17,-22.47 35.04,-23.67 34.49,-24.71 33.47,-25.1 32.69,-24.77
1824:1867|Basotho Kingdom|History of Lesotho|||26.88,-29.22 27.31,-28.63 28.36,-28.45 28.83,-29.05 28.41,-29.87 27.53,-30.23 26.93,-29.88
1750:1837|Lozi Kingdom|Lozi kingdom|Q808750||22.3,-14.69 22.62,-13.87 23.16,-13.52 23.72,-14.27 23.88,-15.2 23.6,-16.15 23.07,-16.48 22.55,-15.74
1838:1863|Kololo Kingdom|Kololo people|||22.28,-14.91 22.63,-13.91 23.39,-13.75 23.83,-14.82 23.95,-16.05 24.91,-17.02 24.19,-17.66 23.18,-17.27 22.46,-15.89
1864:1894|Lozi Kingdom|Lozi kingdom|Q808750||22.2,-14.84 22.54,-13.78 23.45,-13.21 23.95,-14.26 24.26,-15.39 24.01,-16.69 23.28,-16.89 22.51,-15.98
1750:1894|Bemba Kingdom|Bemba people|||30.23,-10.19 30.6,-9.54 31.25,-9.33 31.8,-9.78 32.42,-10.4 32.1,-11.36 31.38,-11.62 30.65,-11.1
1600:1709|Merina Kingdom|Imerina|Q1071439||46.76,-18.79 47.13,-18.06 47.77,-18.09 48.27,-18.72 48,-19.51 47.54,-19.86 46.98,-19.39
1650:1823|Kingdom of Menabe|Menabe|||43.63,-20.9 44,-19.34 44.48,-18.35 45.24,-18.65 45.71,-19.65 45.49,-20.61 44.74,-21.36 43.86,-21.54
1690:1823|Kingdom of Boina|Boina Kingdom|Q557842||45.21,-15.97 45.98,-15.42 46.92,-15.25 47.56,-15.71 47.33,-16.46 46.66,-17.07 45.87,-17.18 45.43,-16.59
1712:1750|Betsimisaraka Confederation|Betsimisaraka people|||49.44,-16.24 49.95,-16.63 49.74,-17.72 49.62,-18.69 49.03,-19.41 48.67,-19.18 48.89,-18.18 49.09,-17.39
1450:1675|Ajuran Sultanate|Ajuran Sultanate|Q862532||42.39,1.24 42.29,2.72 42.85,3.92 43.97,4.94 45.02,5.01 45.73,4.11 45.89,3.06 45.01,2.04 43.89,1.35 43.12,0.54
1750:1889|Geledi Sultanate|Sultanate of the Geledi|Q862518|Omani Slave Coast|43.51,1.96 43.82,2.99 44.61,3.47 45.44,3.07 45.6,2.43 45.12,1.88 44.34,1.43
1647:1874|Emirate of Harar|Emirate of Harar|Q5372551||41.61,9.33 41.92,9.68 42.44,9.63 42.68,9.24 42.34,8.86 41.8,8.92
1885:1886|Emirate of Harar|Emirate of Harar|Q5372551|Khedivate of Egypt|41.61,9.33 41.92,9.68 42.44,9.63 42.68,9.24 42.34,8.86 41.8,8.92
1390:1896|Kingdom of Kaffa|Kingdom of Kaffa|Q1462877||35.33,7.13 35.7,7.57 36.32,7.61 36.86,7.42 36.95,6.96 36.46,6.55 35.74,6.67
1100:1271|Sultanate of Shewa|Sultanate of Shewa|Q7636800||39.31,9.61 39.56,10.05 40.26,10.14 40.55,9.53 40.13,8.98 39.44,9.05
1734:1895|Sultanate of Aussa|Sultanate of Aussa|Q791787|Ethiopian Empire|40.79,11.51 41.13,12.12 41.68,12.38 42.26,11.89 42.27,11.28 41.83,10.88 41.17,11.01
1200:1315|Kingdom of Damot|Kingdom of Damot|Q2902588||36.16,9.45 36.86,9.87 37.77,9.73 38.14,9.13 37.68,8.57 36.83,8.59
1830:1883|Kingdom of Jimma|Kingdom of Jimma|Q1759078||36.48,7.65 36.83,7.46 37.14,7.5 37.28,7.8 36.99,8.01 36.67,7.94
1800:1885|Kingdom of Limmu-Ennarea|Kingdom of Limmu-Ennarea|Q48723590||36.42,8.08 36.72,8.44 37.13,8.54 37.28,8.19 37.08,8.06 36.62,7.98
1450:1599|Tunjur Kingdom|Tunjur kingdom|Q21849682||22.62,14 23.17,15.02 24.01,15.54 25.14,15.23 25.9,14.26 25.58,13.17 24.8,12.5 23.65,12.69
""".strip()


def _land(atlas):
    # Dissolve the entire coastline layer first: no present-day national
    # boundary determines a historical frontier. Preserve major inland lakes.
    region = s.box(-20, -35, 53, 30)
    parts = [g.intersection(region) for _, p, g in atlas.rows
             if p['FromYear'] <= 2020 <= p['ToYear'] and g.intersects(region)]
    return s.set_precision(s.union_all(parts, grid_size=0.00001), 0.00001)


def _ring(points):
    coords = [tuple(map(float, pair.split(','))) for pair in points.split()]
    return s.set_precision(s.Polygon(coords), 0.00001)


def _place(atlas, land, start, end, name, wiki, qid, donor, ring):
    core = polygons(_ring(ring).intersection(land))
    if donor:
        # A dated local court takes precedence only over the named overlay.
        atlas.edit(donor, start, end, lambda g, y: g.difference(core))

    # Keep all other pre-existing countries. Split at actual intersections
    # and coalesce adjacent equal outlines to avoid duplicate snapshots.
    events = {start, end + 1}
    neighbors = []
    for _, p, g in atlas.rows:
        a, b = max(start, p['FromYear']), min(end, p['ToYear'])
        if a > b or not core.intersects(g):
            continue
        overlap = polygons(core.intersection(s.set_precision(g, 0.00001)))
        if overlap.area > 0.000001:
            events.update((a, b + 1))
            neighbors.append((a, b, overlap))

    stages = []
    dates = sorted(events)
    for lo, hi in zip(dates, dates[1:]):
        active = [g for a, b, g in neighbors if a <= lo <= b]
        shape = polygons(core - s.union_all(active)) if active else core
        pieces = [p for p in s.get_parts(shape) if p.area > 0.001]
        if not pieces:
            continue
        shape = max(pieces, key=lambda p: p.area)
        if stages and stages[-1][1] == lo - 1 and stages[-1][2].equals(shape):
            stages[-1][1] = hi - 1
        else:
            stages.append([lo, hi - 1, shape])
    for lo, hi, shape in stages:
        atlas.add(name, lo, hi, shape, wiki, qid, region='core', notes='africa')


def correct(atlas):
    # In the inherited layer, Lunda almost exactly repeats Kongo's Atlantic
    # outline. Rebuild the two kingdoms independently from their own centers.
    atlas.edit('Kingdom of Lunda', 1709, 1889, lambda g, y: s.Polygon())
    land = _land(atlas)
    for line in CORES.splitlines():
        years, *fields = line.split('|')
        lo, hi = map(int, years.split(':'))
        _place(atlas, land, lo, hi, *fields)
