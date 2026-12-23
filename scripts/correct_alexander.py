"""Year-end approximations of Macedonian expansion. See docs/alexander.md."""
import shapely as s
from shapely import Polygon, box


def correct(rows):
    refs = {(p['Name'], p['FromYear']): (p, g) for p, g in rows}
    mac, persia, nanda = 'Macedonian Empire', 'Achaemenid Empire', 'Nanda Empire'

    def shape(name, year):
        return refs[name, year][1]

    updates, extra = {}, []

    def interval(name, original, start, end, geom):
        key = name, original
        g = s.set_precision(geom, .00001)
        g = s.union_all([part for part in s.get_parts(g) if part.area > .00001])
        assert g.is_valid and not g.is_empty
        pair = {**refs[key][0], 'FromYear': start, 'ToYear': end}, g
        if key in updates:
            extra.append(pair)
        else:
            updates[key] = pair

    def split(original, start, end, gains):
        base = shape(persia, original)
        interval(mac, original, start, end, shape(mac, original).union(base.intersection(gains)))
        interval(persia, original, start, end, base.difference(gains))

    # Granicus, western coastal satrapies and the siege of Halicarnassus.
    for name in (mac, persia):
        interval(name, -337, -337, -335, shape(name, -337))
    west = Polygon([(25,41),(29.2,41.1),(29.4,39.2),(29.1,38.1),(28.8,36.9),(28,36.2),(25,36.1)])
    split(-337, -334, -334, west)
    for name in (mac, persia):
        interval(name, -333, -333, -333, shape(name, -333))
    # The eastern Mediterranean and Nile. The next reference already covers Egypt.
    split(-333, -332, -332, shape(mac,-331).union(box(20,20,36.4,35.4)))
    # The Zagros is a broad limit here, not a survey of marching columns.
    mesopotamia = Polygon([(29,25),(49.8,29),(49.6,32.6),(46.9,34),(44.8,36.8),
                           (42.5,37.5),(39.4,36.9),(34.2,36.2),(29,35)])
    split(-331,-331,-331,mesopotamia)
    # The Darius III state disappears in 330. Leave unassigned regions uncolored.
    peak = shape(mac,-326)
    iran = Polygon([(13,45),(46,44),(55,41),(62,37.5),(63.1,35.4),(62.6,30.1),
                    (59,28),(56,25),(54,19),(13,19)])
    interval(mac,-331,-330,-330,peak.intersection(iran))
    central = Polygon([(13,46),(76,46),(73,37.4),(69.6,34.1),(68.8,31),(65,28.7),
                       (59,27.7),(56,25),(54,19),(13,19)])
    interval(mac,-331,-329,-328,peak.intersection(central))
    interval(mac,-331,-327,-327,peak.intersection(central.union(box(68,32.8,72.1,36))))
    interval(mac,-326,-326,-326,peak.difference(box(62,20,79,29.7)))
    # Use only the Indus portion of the posthumous reference. Keep Egypt and Babylon.
    lower = shape(mac,-323).intersection(box(60,20,75,30.5))
    interval(mac,-326,-325,-324,peak.union(lower))
    interval(nanda,-326,-326,-326,shape(nanda,-326))
    interval(nanda,-326,-325,-324,shape(nanda,-326).difference(lower))
    return [updates.get((p['Name'],p['FromYear']), (p,g)) for p,g in rows] + extra
