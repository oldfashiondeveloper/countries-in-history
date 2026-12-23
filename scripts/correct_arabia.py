"""Selected oases, trading centers and tribal cores. See docs/arabia.md."""
import shapely as s
from correct_america import records
from correct_south_arabia import add_sites

# The dated areas mark concentrations around known sites or pastoral ranges.
# Keep the oasis chains separate even when trade routes linked them.
SITES = """
-800:-501|core|Dadan|Dedan, Saudi Arabia|37.92,26.64|37.38,26.97 37.59,27.26 38.04,26.98 38.29,26.47 38.27,26.06 37.87,26.19 37.59,26.61
-500:-165|core|Kingdom of Lihyan|Lihyan|37.92,26.64|36.78,27.59 37.10,27.98 37.74,27.57 38.15,27.01 38.54,26.06 38.35,25.47 37.84,25.69 37.41,26.46 37.21,27.06
-900:-101|culture|Tayma oasis|Tayma|38.53,27.62|38.06,27.63 38.27,27.99 38.75,28.07 39.06,27.73 38.87,27.36 38.45,27.21
-750:-500|core|Qedar (Dumat al-Jandal)|Qedarites|39.86,29.8|38.84,30.02 39.41,30.48 40.65,30.26 41.1,29.95 40.29,29.45 39.55,29.28 39.06,29.59
500:629|culture|Dumat al-Jandal oasis|Dumat al-Jandal|39.86,29.8|39.19,30.07 39.73,30.29 40.38,30.06 40.56,29.71 39.87,29.34 39.31,29.59
-350:400|culture|Qaryat al-Faw|Qaryat al-Faw|45.14,19.81|44.51,19.76 44.64,20.11 45.28,20.27 45.62,19.79 45.31,19.36 44.89,19.44
450:530|core|Kinda confederation|Kindah|44.55,21.5|42.86,21.49 43.51,22.88 44.72,23.4 45.71,22.93 46.46,21.98 45.79,20.41 44.55,20.03 43.24,20.22
500:631|core|Banu Hanifa in Yamama|Banu Hanifa|46.71,24.63|45.38,24.43 45.61,25.67 46.34,26.29 47.11,25.64 47.68,24.28 47.1,23.47 46.41,23.29
500:629|core|Quraysh of Mecca|Quraysh|39.83,21.42|39.18,21.46 39.35,21.94 39.78,22.07 40.16,21.76 40.05,21.09 39.56,20.86 39.32,21.04
500:621|culture|Yathrib oasis|Medina|39.61,24.47|39.05,24.58 39.26,24.96 39.74,25.03 40.19,24.61 40.08,24.18 39.68,23.95 39.23,24.09
500:629|core|Thaqif of Taif|Banu Thaqif|40.41,21.3|40.12,21.33 40.28,21.71 40.81,21.63 40.98,21.12 40.5,20.77 40.21,20.95
500:627|culture|Khaybar oasis|Khaybar|39.28,25.69|38.83,25.81 39.11,25.94 39.47,25.85 39.79,25.53 39.38,25.27 39.02,25.36
500:627|culture|Fadak oasis|Fadak|40.47,25.99|40.08,26.09 40.24,26.36 40.65,26.28 40.89,25.9 40.6,25.65 40.24,25.74
350:630|culture|Najran oasis|Najran|44.2,17.5|43.71,17.5 43.96,17.85 44.52,17.87 44.84,17.56 44.53,17.22 44.03,17.2
400:630|culture|Tayy of Jabal Shammar|Tayy|41.69,27.52|40.71,27.56 41.3,28.51 42.22,28.36 43.01,27.46 42.42,26.84 41.23,26.75
550:629|culture|Banu Sulaym|Banu Sulaym|40.8,23.4|39.73,23.03 40.33,23.89 41.21,24.08 41.88,23.42 41.34,22.67 40.5,22.4
550:629|culture|Ghatafan|Ghatafan|42.4,25.5|41.04,25.18 41.56,26.25 42.52,26.43 43.77,25.91 43.46,24.87 42.31,24.14 41.51,24.42
550:629|culture|Hawazin|Hawazin|41.6,21.8|40.87,21.83 41.6,22.48 42.36,22.57 42.84,21.92 42.31,21.24 41.57,20.69
-2200:-1600|core|Dilmun (Bahrain)|Dilmun|50.52,26.23|50.39,26.36 50.75,26.31 50.73,25.71 50.4,25.74
-1900:-1500|culture|Dilmun (Failaka)|Failaka Island|48.32,29.44|48.24,29.51 48.43,29.52 48.42,29.37 48.22,29.37
-300:300|culture|Thaj|Thaj|48.73,26.92|48.2,27.02 48.66,27.38 49.04,27.23 49.19,26.77 48.76,26.5 48.39,26.66
-250:-130|culture|Mleiha|Mleiha Archaeological Centre|55.87,25.13|55.56,25.15 55.83,25.44 56.12,25.27 56.16,24.91 55.71,24.85
""".strip()


def correct(atlas):
    bounds = s.box(34, 16, 58, 32)
    land = s.union_all([g & bounds for _, g in records('ne_50m_land') if g.intersects(bounds)], grid_size=1e-5)
    # The smaller-scale coastline omits Failaka.
    island = s.box(48.22, 29.37, 48.43, 29.52)
    land = land.union(s.union_all([g & island for _, g in records('states10') if g.intersects(island)]))
    add_sites(atlas, SITES, land, 'arabia')
