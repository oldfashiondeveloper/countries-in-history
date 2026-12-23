"""Restore the Troad and Aegean gaps. See docs/greece.md for the evidence and limits."""
import shapely as s


def correct(rows):
    result = rows.copy()
    ids = {(p["Name"], p["FromYear"]): i for i, (p, _) in enumerate(rows)}

    def geom(name, start):
        return s.set_precision(rows[ids[name, start]][1], 1e-5)

    def parts(shape, predicate):
        return s.union_all([p for p in s.get_parts(shape) if p.area > .00001 and predicate(p)])

    def update(name, start, shape, end=None):
        i = ids[name, start]
        p = rows[i][0].copy()
        if end is not None:
            p["ToYear"] = end
        result[i] = p, parts(shape, lambda _: True)

    def add(name, qid, start, end, shape):
        props = dict(rows[ids['Greek City-States', -480]][0], Name=name, Wikidata=qid,
                     SeshatID='', Wikipedia=name, MemberOf='', FromYear=start, ToYear=end)
        result.append((props, parts(shape, lambda _: True)))

    # A discrete Troad component belongs to the city region. The epic supplies
    # neither a date of political annexation nor an outline for a kingdom.
    mycenae = 'Mycenaean Greece'
    site = (26.239, 39.957)
    troad = parts(geom(mycenae, -1200), lambda p: s.contains_xy(p, *site))
    assert .27 < troad.area < .28
    for start in [-1240, -1220, -1200]:
        g = geom(mycenae, start)
        assert g.intersection(troad).area > .27
        update(mycenae, start, g.difference(troad))
    add('Troy', 'Q22647', -1300, -1151, troad)

    # Restore the areas left empty around Athens and Sparta. The regional
    # masks describe approximate alignments, not annual tribute rolls.
    cities, sparta, persia = 'Greek City-States', 'Peloponnesian League', 'Achaemenid Empire'
    athens = (23.73, 37.98)
    later = geom('Second Athenian League', -366)
    attica = parts(later, lambda p: s.contains_xy(p, *athens))
    islands = parts(later, lambda p: 24.1 < p.centroid.x < 27.6 and 36.5 < p.centroid.y < 39.5)
    euboea = parts(geom(cities, -404), lambda p: s.contains_xy(p, 23.85, 38.57))
    east = parts(geom(cities, -404), lambda p: 24 < p.centroid.x < 28.6 and 36 < p.centroid.y < 40.5)
    league = attica.union(islands).union(euboea)
    old_sparta = geom(sparta, -550)
    greek = geom(cities, -500)
    update(cities, -500, greek.difference(attica))
    add('Classical Athens', 'Q844930', -500, -479, attica.difference(old_sparta))
    add(sparta, 'Q208742', -480, -451, old_sparta)
    persian = geom(persia, -480)
    mainland = parts(greek, lambda p: 20 < p.centroid.x < 25 and 36 < p.centroid.y < 40)
    restored = geom(cities, -480).union(mainland).difference(old_sparta).difference(attica).difference(persian)
    update(cities, -480, restored, -479)
    update(persia, -480, persian, -479)
    add(cities, 'Q148837', -478, -451, restored.difference(league))
    add(persia, 'Q389688', -478, -451, persian.difference(league))
    add('Delian League', 'Q193235', -478, -451, league.difference(old_sparta))
    later_sparta = geom(sparta, -450)
    league = league.union(east).difference(later_sparta).difference(geom(persia,-450))
    add('Delian League', 'Q193235', -450, -405, league)
    update(cities, -450, geom(cities,-450).union(mainland).difference(league).difference(later_sparta))
    return result
