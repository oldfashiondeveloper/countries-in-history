"""Indigenous centers and archaeological regions. See docs/north-america.md."""
import shapely as s
from correct_america import lakes, records
from correct_expansion import polygons

# An observation window, label, reference topic and a generalized core ring.
# A date of last coverage does not imply the disappearance of a people.
CULTURES = """
-1700:-1100|Poverty Point|Poverty Point|91.78,32.4 91.36,32.34 91.25,32.63 91.35,32.95 91.68,32.98 91.89,32.72
-200:500|Ohio Hopewell|Hopewell tradition|83.99,39.4 83.43,38.69 82.66,38.67 82.16,39.24 81.98,40.18 82.98,40.27 83.45,39.84
650:1200|Effigy Mound region|Effigy Mounds National Monument|91.96,42.42 91.12,42.32 90.14,42.5 89.19,42.8 89.32,43.46 90.33,43.58 91.37,44.21 91.8,43.54
600:1280|Mesa Verde Pueblo communities|Mesa Verde National Park|109.31,37.02 108.38,37.07 107.62,37.01 107.71,37.5 108.3,37.79 109.22,37.59
500:1450|Hohokam|Hohokam|113.4,33.04 112.9,32.55 111.63,31.83 110.5,31.96 110.43,32.57 111.03,33.47 111.85,33.85 112.68,33.63
1000:1130|Classic Mimbres|Mogollon culture|108.96,32.58 108.42,31.96 107.59,32.07 107.37,32.85 107.78,33.42 108.55,33.35
1200:1450|Paquimé|Paquimé|108.57,30.75 108.04,29.7 107.56,29.65 107.26,30.38 107.55,31.11 108.23,31.21
"""
CENTERS = """
1050:1350|Cahokia|Cahokia|90.8,38.49 90.26,38.07 89.77,38.23 89.54,38.83 89.99,39.2 90.48,39.1
1120:1450|Moundville|Moundville Archaeological Site|88.1,32.68 87.75,32.33 87.28,32.53 87.05,33.08 87.44,33.5 87.93,33.28
1000:1450|Etowah|Etowah Indian Mounds|85.22,34.02 84.8,33.83 84.38,34.01 84.24,34.32 84.7,34.52 85.1,34.39
1451:1600|Coosa chiefdom|Coosa chiefdom|85.93,34.04 85.4,33.86 84.8,34.24 84.34,34.62 84.49,35.3 85.24,35.34 85.75,34.76
1500:1650|Neutral Confederacy|Neutral Nation|81.2,42.44 79.39,42.62 78.91,43.28 80.04,43.48 80.67,43.59 81.44,43.1
1580:1649|Wendat Confederacy|Wyandot people|80.34,44.4 79.74,44.23 79.23,44.55 79.38,44.94 80.24,45.02
1580:1649|Petun|Petun|81,44.32 80.7,43.99 80.31,44.11 80.36,44.71 81.02,44.83
1600:1655|Erie Nation|Erie people|81.31,41.55 80.97,41.1 80.11,41.45 79.39,41.85 79.16,42.41 80.4,42.31
1600:1637|Pequot|Pequot|72.36,41.26 71.81,41.23 71.8,41.6 72.12,41.76 72.4,41.55
1590:1675|Wampanoag|Wampanoag|71.33,41.6 70.61,41.25 69.77,41.3 69.88,42.1 70.8,42.11 71.28,41.88
1590:1675|Narragansett|Narragansett people|71.8,41.29 71.39,41.32 71.33,41.86 71.66,41.91 71.79,41.57
1590:1646|Powhatan paramount chiefdom|Powhatan|77.66,37.33 77.02,36.7 75.85,36.71 75.97,37.44 76.1,38.07 76.79,38.31 77.52,37.96
1500:1712|Beothuk|Beothuk|57.99,48.38 56.67,48.03 55.38,48.54 54.82,49.52 55.8,50.16 56.75,49.9 57.53,49.24
1500:1712|Mi’kma’ki|Miꞌkmaq|66.38,43.42 64.58,43.38 62.22,44.5 59.59,45.72 60.4,47.29 61.21,47.21 62.45,46.01 64.32,45.94 66.02,45.08
1600:1729|Natchez|Natchez people|91.83,31.32 91.33,31.01 90.97,31.4 91.02,31.84 91.48,32.02 91.91,31.84
1650:1782|Overhill Cherokee|Overhill Cherokee|84.9,35.25 84.27,35 83.44,35.33 83.54,35.9 84.05,36.16 84.55,35.9
1650:1782|Chickasaw|Chickasaw|90,34.33 89.14,33.81 88.44,33.63 88.08,34.15 88.37,34.91 89.46,35.03
1650:1782|Choctaw|Choctaw|89.95,32.22 89.2,31.37 88.5,31.55 88,32.29 88.45,33.39 89.26,33.48 89.85,32.94
1690:1782|Muscogee Confederacy|Muscogee|86.91,32.37 86.39,31.77 85.34,31.87 84.7,32.22 84.85,32.94 85.53,33.37 86.35,33.13
1500:1802|Caddo confederacies|Caddo|95.92,33.27 95.33,32.44 95.1,31.44 94.37,31.18 93.32,31.64 93.17,33.45 93.85,34.23 94.96,34.11
1673:1802|Osage Nation|Osage Nation|96.02,37.3 95.12,36.55 94.04,36.73 92.89,37.75 92.91,38.43 94.08,38.95 95.24,38.7
1650:1802|Pawnee|Pawnee people|100.2,41.48 99.46,40.73 98.51,40.54 96.49,41.09 96.88,41.73 98.76,42.21 99.84,41.99
1450:1781|Mandan villages|Mandan|101.43,46.69 100.68,45.92 100.14,46.05 100.34,46.95 101.1,47.24
1782:1802|Mandan villages|Mandan|101.61,46.88 101.01,46.81 100.83,47.17 101.03,47.38 101.32,47.32 101.43,47.27 101.52,47.2
1600:1802|Hidatsa villages|Hidatsa|102.47,47.2 101.51,46.95 101.05,47.36 101.38,47.85 102.18,47.73
1700:1802|Arikara villages|Arikara|101.3,45.52 100.9,44.58 100.17,43.92 99.49,44.06 99.87,45.31 100.35,45.86
1750:1802|Comanchería|Comancheria|104.4,35.23 103.41,33.08 101.7,32.69 99.35,33.25 98.65,34.93 99.84,36.59 102.6,37.55 104.03,36.93
1750:1876|Blackfoot Confederacy|Blackfoot Confederacy|115.04,50.1 114,49 111.03,48.44 108.96,49.53 109.97,51.17 112.61,52.35 114.57,51.84
1775:1802|Lakota in the Black Hills|Lakota people|104.98,44.51 104.17,43.17 103.07,43.39 102.77,44.58 103.88,45.34
1750:1802|Apsáalooke|Crow people|110.89,45.62 109.75,44.66 108.26,44.5 106.31,45.22 106.96,46.35 108.42,46.66 109.81,46.47
1500:1850|Haida Gwaii communities|Haida people|133.85,54.44 132.66,52.46 130.82,51.61 131.11,53.93 132.01,54.32
1500:1804|Tlingit communities|Tlingit|139.37,59.89 136.8,56.98 133.66,55.33 131.04,55.13 131.41,56.51 133.76,58.42 135.74,59.73
"""


def correct(atlas):
    box = s.box(-140,29,-53,61)
    land = s.set_precision((s.union_all([g & box for _,g in records('ne_50m_land')
                                        if g.intersects(box)]) - lakes()).simplify(.02),.00001)
    # The English outline swallows the Narragansett winter settlement by 1640.
    # Keep the local core around Great Swamp through the December 1675 attack.
    swamp = s.set_precision(s.Polygon([
        (-71.70,41.41),(-71.66,41.51),(-71.59,41.55),(-71.51,41.51),
        (-71.50,41.45),(-71.56,41.40),(-71.65,41.38)
    ]), .00001) & land
    atlas.edit('English Colonial Empire',1640,1675,lambda g, _: g - swamp)
    # The later Mandan ring is placed before the Hidatsa ring to retain the
    # downriver Mandan villages while leaving Big Hidatsa upriver.
    for kind,table in [('culture',CULTURES),('core',CENTERS)]:
        for line in table.strip().splitlines():
            interval,name,wiki,points = line.split('|')
            start,end = map(int,interval.split(':'))
            # The table uses positive degrees west.
            ring = s.Polygon([(-float(x),float(y)) for x,y in (v.split(',') for v in points.split())])
            assert ring.is_valid, name
            core = polygons(s.set_precision(ring,.00001) & land)
            # Preserve existing mapped neighbors. The separately switchable
            # claim layer can extend over Indigenous settlements.
            dates = {start,end+1}
            overlaps = []
            for _,p,g in atlas.rows:
                lo,hi = max(start,p['FromYear']),min(end,p['ToYear'])
                if lo > hi or not core.intersects(g):
                    continue
                overlap = polygons(core & s.set_precision(g,.00001))
                if not overlap.is_empty:
                    overlaps.append((lo,hi,overlap))
                    dates.update([lo,hi+1])
            phases = []
            dates = sorted(dates)
            for a,b in zip(dates,dates[1:]):
                blocked = [g for lo,hi,g in overlaps if lo <= a <= hi]
                g = polygons(core - s.union_all(blocked)) if blocked else core
                g = polygons(s.union_all([p for p in s.get_parts(g) if p.area > .002]))
                if g.is_empty:
                    continue
                if phases and phases[-1][1]+1 == a and phases[-1][2].equals(g):
                    phases[-1][1] = b-1
                else:
                    phases.append([a,b-1,g])
            assert phases, name
            for a,b,g in phases:
                atlas.add(name,a,b,g,wiki,region=kind,notes='north-america')
