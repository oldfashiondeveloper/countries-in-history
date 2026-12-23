"""South Arabian settlement and political cores. See docs/south-arabia.md."""

import shapely as s

from correct_expansion import polygons


# Inclusive sample periods, category, name, optional article, test site, envelope.
# Use separate envelopes for distant centers. None of the gaps between them
# imply absence of settlement or indicate the limit of a trading network.
SITES = """
-3000:-2701|culture|Hafit culture (Oman)|Hafit period|56.75,23.27|56.34,23.14 56.52,23.46 56.97,23.55 57.42,23.22 57.56,22.89 57.22,22.55 56.88,22.74
-2700:-2001|culture|Magan (Umm an-Nar culture)|Umm al-Nar culture|56.75,23.27|56.04,23.36 56.41,23.77 56.99,23.71 57.48,23.52 57.88,23.19 57.71,22.79 57.26,22.46 56.94,22.55 56.36,23.04
-2500:-2001|culture|Magan coast (Ras al-Jinz)|Ras al-Jinz|59.80,22.43|59.29,22.58 59.68,22.75 60.02,22.52 59.85,22.15 59.62,21.79 59.36,21.87 59.44,22.23
-2000:-1601|culture|Wadi Suq culture (Oman)|Wadi Suq culture|58.15,22.80|57.11,22.77 57.36,23.13 57.94,23.21 58.36,23.02 58.89,22.65 58.77,22.37 58.25,22.29 57.91,22.65 57.45,22.55
-1600:-1301|culture|Late Bronze Age central Oman||58.13,22.56|57.83,22.65 58.07,22.94 58.55,22.84 58.86,22.60 58.66,22.33 58.13,22.28
-1300:-301|culture|Iron Age oases of Oman|Salut, Oman|57.21,22.75|56.33,23.31 56.68,23.62 57.23,23.74 57.75,23.61 58.16,23.30 58.46,22.83 58.31,22.52 57.82,22.61 57.26,22.47 56.98,22.73 56.53,23.01
-300:300|culture|Samad Late Iron Age culture|Samad al-Shan|58.15,22.80|57.55,22.88 57.79,23.12 58.11,23.20 58.47,23.05 58.76,22.63 58.57,22.42 58.13,22.49 57.84,22.68
-2400:-1200|culture|Bronze Age Yemeni highlands||44.4,14.54|43.91,14.76 44.22,15.08 44.60,15.25 44.94,15.06 44.83,14.66 44.46,14.19 44.14,14.22
-1900:-1000|culture|Al-Midamman culture||43.14,14.1|42.87,14.37 43.19,14.45 43.37,14.20 43.32,13.94 43.23,13.79 43.01,13.84
-1700:-800|culture|Sabir culture||44.92,13.06|44.46,13.09 44.77,13.31 45.07,13.27 45.35,13.04 45.21,12.74 44.64,12.78
-1200:-701|culture|Early Shabwah settlements|Shabwah|47.00,15.40|46.70,15.39 46.83,15.61 47.10,15.68 47.41,15.55 47.22,15.24 46.96,15.18
-800:-700|core|Kingdom of Awsan|Kingdom of Awsan|46.41,14.72|46.06,14.30 46.13,14.65 46.32,14.94 46.62,15.08 46.89,14.79 46.67,14.54 46.45,14.31
-800:-601|core|Kingdom of Nashshan|Nashshan|44.75,16.167|44.46,16.08 44.54,16.28 44.75,16.35 44.93,16.19 44.84,16.05 44.59,15.99
-600:-551|core|Early Minaean kingdom|Kingdom of Ma'in|44.82,16.13|44.48,16.12 44.65,16.34 44.97,16.31 45.20,16.13 45.02,15.91 44.67,15.97
-700:-351|core|Early Qataban|Qataban|45.76,14.91|45.37,14.86 45.56,15.03 45.79,15.17 46.02,15.13 46.18,14.92 45.99,14.72 45.67,14.60
1:300|core|Qana (port of Hadhramaut)||48.34,14.03|47.91,14.06 48.10,14.34 48.41,14.48 48.70,14.31 48.75,13.96 48.39,13.82 48.09,13.85
1:100|core|Socotra under Hadhramaut|Socotra|54.02,12.59|53.63,12.78 54.48,12.88 54.71,12.61 54.31,12.46 53.84,12.47
-700:-301|culture|Dhofar coastal culture||54.44,17.04|54.02,17.07 54.16,17.23 54.50,17.22 54.76,17.05 54.60,16.86 54.13,16.83
-300:450|culture|Sumhuram and the frankincense coast|Khor Rori|54.43,17.04|53.88,17.06 53.97,17.36 54.19,17.31 54.65,17.21 54.89,16.98 54.42,16.80 54.01,16.79
-300:300|culture|Shisr caravan oasis|Shisr|53.65,18.25|53.46,18.24 53.52,18.42 53.75,18.43 53.86,18.24 53.78,18.12 53.54,18.10
""".strip()


def _point(text):
    return tuple(map(float, text.split(',')))


def correct(atlas):
    # Dissolve all modern land first. Only the coastline survives.
    area = s.box(42, 12, 61, 24)
    land = s.union_all([area & g for _, p, g in atlas.rows
                        if p['FromYear'] <= 2020 <= p['ToYear'] and g.intersects(area)],
                       grid_size=0.00001)
    add_sites(atlas, SITES, land, 'south-arabia')


def add_sites(atlas, sites, land, notes):
    for line in sites.splitlines():
        period, region, name, article, site, ring = line.split('|')
        start, end = map(int, period.split(':'))
        anchor = s.Point(_point(site))
        envelope = s.Polygon([_point(pair) for pair in ring.split()])
        core = s.set_precision(envelope & land, 0.00001)
        # Existing polities always take precedence. Avoid disconnected slivers
        # and split a period only if the retained shape actually changes.
        cuts = {start, end + 1}
        nearby = []
        for _, p, g in atlas.rows:
            a, b = max(start, p['FromYear']), min(end, p['ToYear'])
            if a <= b and core.intersects(g):
                occupied = s.set_precision(g, 0.00001) & core
                if occupied.area > 0:
                    cuts.update((a, b + 1))
                    nearby.append((a, b, occupied))
        dates = sorted(cuts)
        phases = []
        for lo, stop in zip(dates, dates[1:]):
            masks = [g for a, b, g in nearby if a <= lo <= b]
            usable = polygons(core - s.union_all(masks)) if masks else core
            shape = next((g for g in s.get_parts(usable) if g.covers(anchor)), None)
            if shape is None:
                continue
            if phases and phases[-1][1] == lo - 1 and shape.equals(phases[-1][2]):
                phases[-1][1] = stop - 1
            else:
                phases.append([lo, stop - 1, shape])
        for lo, hi, shape in phases:
            atlas.add(name, lo, hi, shape, article, region=region, notes=notes)
