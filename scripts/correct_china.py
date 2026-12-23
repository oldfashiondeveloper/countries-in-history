"""Reviewable adjustments to Cliopatria v0.2.2. See docs/china-review.md.

The caller supplies the original POLITY rows sorted by (FromYear, Name)
and recomputes projected areas after applying corrections. New intervals
are appended to keep unrelated source offsets stable.
"""
from __future__ import annotations

import shapely
from shapely.geometry import Point


def _check(condition, message):
    if not condition:
        raise ValueError(f"China review: {message}")


def _transfer(source, region, destination=None):
    """Move the intersection only, retaining all existing external edges."""
    moved = source.intersection(region)
    _check(moved.area >= 0.999999 * region.area, "reference region no longer matches")
    rest = source.difference(region)
    if destination is None:
        result = moved
    else:
        _check(destination.intersection(moved).area < 1e-9, "recipient already covers region")
        result = destination.union(moved)
    for geometry in (rest, result):
        _check(geometry.geom_type in ("Polygon", "MultiPolygon"), "unexpected geometry type")
        _check(not geometry.is_empty and geometry.is_valid, "invalid result")
        rounded = shapely.set_precision(geometry, 1e-5, mode="pointwise")
        _check(rounded.is_valid, "invalid result on output grid")
    original = source if destination is None else source.union(destination)
    _check(rest.intersection(result).area < 1e-9, "overlapping transfer")
    _check(original.symmetric_difference(rest.union(result)).area < 1e-9, "changed footprint")
    return rest, result


def correct(rows):
    """Return new rows without changing any input geometry or properties."""
    output = list(rows)

    def source(i, name, first, last):
        props, geom = rows[i]
        key = props["Name"], props["FromYear"], props["ToYear"]
        _check(key == (name, first, last), f"source changed at row {i}: {key}")
        return props, geom

    # Use the existing Jin polygons through the transition, without inferring
    # fresh borders. Both dynasties ruled in 420. The map switches in 421.
    liu_song, _ = source(1534, "Liu Song Dynasty", 426, 438)
    jin = [i for i, (p, _) in enumerate(rows) if p["Name"] == "Western Jin" and p["ToYear"] >= 317]
    _check(len(jin) == 15 and jin[0] == 1300 and jin[-1] == 1527, "unexpected Jin intervals")
    for i in jin:
        p, geom = rows[i]
        eastern = dict(p, Name="Eastern Jin", Wikipedia="Eastern Jin", Wikidata="Q306928",
                       SeshatID="", FromYear=max(317, p["FromYear"]), ToYear=min(420, p["ToYear"]))
        if p["FromYear"] < 317:
            output[i] = (dict(p, ToYear=316), geom)
            output.append((eastern, geom))
        else:
            output[i] = (eastern, geom)
        if p["ToYear"] > 420:
            output.append((dict(liu_song, FromYear=421, ToYear=p["ToYear"]), geom))

    # The source combines rival administrations under a party name. Use the
    # broader state label without claiming a single government held all areas.
    republic, _ = source(10605, "Republic of China", 1930, 1931)
    nationalists = [i for i, (p, _) in enumerate(rows) if p["Name"] == "Kuomintang"]
    _check(len(nationalists) == 9, "unexpected Republican intervals")
    for i in nationalists:
        p, geom = rows[i]
        _check(1917 <= p["FromYear"] <= p["ToYear"] <= 1929, "unexpected party label")
        output[i] = (dict(p, Name=republic["Name"], Wikipedia=republic["Wikipedia"],
                          Wikidata=republic["Wikidata"], SeshatID=republic["SeshatID"]), geom)

    # The detached western part of the 1938 source feature matches the
    # province embedded in three later Soviet geometries to within rounding.
    p, china = source(10692, "Communist Party of China", 1938, 1939)
    urumqi = Point(87.62, 43.82)
    province = next(g for g in shapely.get_parts(china) if g.contains(urumqi))
    _check(province.contains(Point(75.99, 39.48)), "Kashgar missing")
    remaining, transferred = _transfer(china, province)
    _check(remaining.contains(Point(109.49, 36.59)), "lost Yan'an")
    output[10692] = (dict(p), remaining)
    xinjiang = dict(p, Name="Xinjiang (Sheng Shicai)", Wikipedia="Xinjiang Province, Republic of China",
                    Wikidata="Q11083808", SeshatID="", MemberOf="(Republic of China)")
    output.append((xinjiang, transferred))

    for i, year in [(10748, 1940), (10769, 1941), (10789, 1942)]:
        props, ussr = source(i, "Union of Soviet Socialist Republics", year, year)
        remaining, clipped = _transfer(ussr, province)
        _check(remaining.contains(Point(37.61, 55.75)), "lost Moscow")
        _check(clipped.contains(urumqi), "lost Urumqi")
        if year == 1940:
            output.append((dict(xinjiang, FromYear=1940, ToYear=1942), clipped))
        else:
            _check(clipped.equals(output[-1][1]), "Soviet overlap changes within 1940–42")
        output[i] = (dict(props), remaining)

    # Keep the mixed 1997 snapshot. Change only the next two full years,
    # leaving the separate Portuguese and Macao record untouched.
    british, colonies = source(11328, "British Colonial Empire", 1987, 1999)
    chinese, mainland = source(11391, "People's Republic of China", 1992, 1999)
    hong_kong = next(g for g in shapely.get_parts(colonies) if g.contains(Point(114.17, 22.32)))
    _check(hong_kong.contains(Point(114.19, 22.26)), "Hong Kong Island missing")
    rest, combined = _transfer(colonies, hong_kong, mainland)
    _check(not combined.covers(Point(113.54, 22.19)), "unintended transfer of Macao")
    for i, props, before, after in [(11328, british, colonies, rest), (11391, chinese, mainland, combined)]:
        output[i] = (dict(props, ToYear=1997), before)
        output.append((dict(props, FromYear=1998), after))

    return output
