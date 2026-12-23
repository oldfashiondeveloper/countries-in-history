"""Limited editorial corrections to Cliopatria v0.2.2. Evidence in docs/border-review.md.

All geometry comes from the same release. The caller recomputes areas, label points
and IDs after this step. Guard the expected source names, shapes and date ranges
so an upstream change cannot silently reassign unrelated territory.
"""
from __future__ import annotations

import shapely

GRID = 0.00001
USSR = "Union of Soviet Socialist Republics"


def correct(rows):
    rows = [(p.copy(), geom) for p, geom in rows]
    index = {(p["Name"], p["FromYear"]): i for i, (p, _) in enumerate(rows)}
    removed = set()

    def row(name, year):
        return rows[index[name, year]]

    def shape(name, year):
        return shapely.set_precision(row(name, year)[1], GRID)

    def update(i, geom):
        assert geom.geom_type in ("Polygon", "MultiPolygon") and geom.is_valid and not geom.is_empty
        rows[i] = rows[i][0], geom

    def add(template, start, end, geom, **fields):
        assert start <= end
        props = dict(template, FromYear=start, ToYear=end, **fields)
        rows.append((props, geom))
        update(len(rows) - 1, geom)

    # Ptolemy became satrap of Egypt only after Alexander died in 323 BCE.
    # The two earlier polygons cover Alexander's conquests beyond Macedonia.
    for start, end in [(-331, -327), (-326, -324)]:
        mac, pto = "Macedonian Empire", "Ptolemaic Kingdom"
        assert row(mac, start)[0]["ToYear"] == row(pto, start)[0]["ToYear"] == end
        conquered = shape(pto, start)
        assert shapely.contains_xy(conquered, 31.24, 30.05)
        combined = shapely.union(shape(mac, start), conquered)
        assert shapely.contains_xy(combined, 22.52, 40.76)
        update(index[mac, start], combined)
        removed.add(index[pto, start])

    # Split only the part of the USSR polygon overlapping a neighboring snapshot
    # of the missing polity. Do not expand into unrecorded areas or other states.
    def restore(name, reference, years, lon, lat):
        template, _ = row(name, reference)
        mask = shape(name, reference)
        for year in years:
            soviet, _ = row(USSR, year)
            before = shape(USSR, year)
            restored = before.intersection(mask)
            assert restored.area > 0.99 * mask.area and shapely.contains_xy(restored, lon, lat)
            remaining = before.difference(mask)
            assert not shapely.contains_xy(remaining, lon, lat)
            assert abs(remaining.area + restored.area - before.area) < 0.0001
            update(index[USSR, year], remaining)
            add(template, year, soviet["ToYear"], restored)

    restore("Republic of Poland", 1953, [1945, 1946, 1947, 1948, 1949, 1950], 21.01, 52.23)
    restore("Czechoslovakia", 1947, [1945, 1946], 14.43, 50.08)
    restore("Czechoslovakia", 1953, [1969, 1973, 1976, 1979, 1983, 1987, 1990, 1991], 14.43, 50.08)
    restore("Republic of Estonia", 1992, [1991], 24.75, 59.44)
    restore("Republic of Latvia", 1992, [1991], 24.11, 56.95)

    # The federation lasted through 31 December 1992.
    czech = shape("Czech Republic", 1992)
    slovak = shape("Slovakia", 1992)
    united = czech.union(slovak)
    assert shapely.contains_xy(united, 14.43, 50.08) and shapely.contains_xy(united, 17.11, 48.15)
    add(row("Czechoslovakia", 1953)[0], 1992, 1992, united)
    for name in ["Czech Republic", "Slovakia"]:
        props, _ = row(name, 1992)
        assert props["ToYear"] >= 1993
        props["FromYear"] = 1993

    # The UN registered the name change in February 2019.
    mk, outline = row("Former Yugoslav Republic of Macedonia", 2000)
    assert mk["ToYear"] == 2024 and mk["Wikidata"] == "Q221"
    mk["ToYear"] = 2018
    add(mk, 2019, 2024, outline, Name="North Macedonia")

    # By January 2024 Azerbaijan controlled Nagorno-Karabakh. Use the Armenian
    # mainland from 1992 to split the later composite shape, preserving the
    # combined outer perimeter and leaving the 2023 transition year unchanged.
    armenia, azerbaijan = "Republic of Armenia", "Republic of Azerbaijan"
    mainland, = [g for g in shapely.get_parts(shape(armenia, 1992))
                 if shapely.contains_xy(g, 44.52, 40.18)]
    am, az = shape(armenia, 1996), shape(azerbaijan, 1996)
    transfer = am.difference(mainland)
    assert transfer.geom_type == "Polygon" and shapely.contains_xy(transfer, 46.75, 39.82)
    retained, expanded = am.intersection(mainland), az.union(transfer)
    assert shapely.contains_xy(retained, 44.52, 40.18) and shapely.contains_xy(expanded, 49.86, 40.41)
    assert abs(am.area + az.area - retained.area - expanded.area) < 0.0001
    for name, geom in [(armenia, retained), (azerbaijan, expanded)]:
        props, _ = row(name, 1996)
        assert props["ToYear"] == 2024
        props["ToYear"] = 2023
        add(props, 2024, 2024, geom)

    return [item for i, item in enumerate(rows) if i not in removed]
