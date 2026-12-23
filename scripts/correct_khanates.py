"""Separate four Mongol branches from 1272. See docs/comparison.md."""
import shapely


def correct(rows):
    names = ['Golden Horde', 'Ilkhanate', 'Chagatai Khanate', 'Yuan Dynasty']
    masks = {p['Name']: (p, shapely.set_precision(g, 1e-5)) for p, g in rows
             if p['FromYear'] == 1294 and p['Name'] in names}
    assert set(masks) == set(names)
    output = []
    for p, g in rows:
        if p['Name'] != 'Mongol Empire' or p['FromYear'] not in (1272, 1279, 1285):
            output.append((p, g))
            continue
        # Keep the earlier external extent and the Southern Song frontier.
        # Only internal separations are estimated from the 1294 reconstruction.
        original = shapely.set_precision(g, 1e-5)
        remaining = original
        pieces = {}
        for name in names[:-1]:
            mask = masks[name][1]
            pieces[name] = remaining.intersection(mask)
            assert pieces[name].area >= mask.area * .98
            remaining = remaining.difference(mask)
        # Rus' tributaries in the western section remain under the Golden Horde.
        # Reunite islands and tiny frontier slivers with the nearest branch.
        parts = sorted(shapely.get_parts(remaining), key=lambda r: -r.area)
        pieces[names[-1]] = parts[0]
        for piece in parts[1:]:
            nearest = min(names, key=lambda k: piece.representative_point().distance(masks[k][1]))
            pieces[nearest] = pieces[nearest].union(piece)
        for name, point in zip(names, [(47.4, 47.2), (46.3, 38.1), (66.96, 39.65), (116.4, 39.9)]):
            assert pieces[name].is_valid and shapely.contains_xy(pieces[name], *point), name
            entry = dict(masks[name][0], FromYear=p['FromYear'], ToYear=p['ToYear'], MemberOf='Mongol Empire')
            output.append((entry, pieces[name]))
        assert abs(original.area - sum(x.area for x in pieces.values())) < .001
        assert original.symmetric_difference(shapely.union_all(list(pieces.values()))).area < .001
    return output
