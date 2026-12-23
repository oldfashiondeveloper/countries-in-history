"""Western Mediterranean corrections for 264–133 BCE.

The dates mark durable changes in allegiance or administration. The fronts are
approximate, especially in Iberia and on the Numidian frontier. Regional edits
bridge the gap to the next change of the affected geometry in the source.
"""
import shapely as s


ROME = 'Roman Republic'
PUNIC = 'Carthage'
NUMIDIA = 'Kingdom of Numidia'
SYRACUSE = 'Syracuse'
EMPTY = s.Polygon()


# The original connects northeastern Sicily to Calabria. Use a common
# shoreline for each phase and leave the strait open. Coastal vertices
# include the harbors at Lilybaeum, Panormus, Messana and Syracuse.
sicily_region = s.box(12, 36.45, 15.62, 38.48)
island = s.Polygon([
    (12.41, 37.8), (12.5, 38.04), (12.75, 38.18), (12.96, 38.06),
    (13.29, 38.21), (13.54, 38.11), (13.72, 37.99), (14.31, 38.04),
    (14.75, 38.17), (15.1, 38.15), (15.61, 38.27), (15.56, 38.12),
    (15.29, 37.83), (15.11, 37.52), (15.12, 37.34), (15.26, 37.23),
    (15.34, 37.04), (15.16, 36.85), (15.1, 36.65), (14.51, 36.79),
    (14.22, 37.05), (13.61, 37.23), (13.04, 37.49), (12.58, 37.57)
])
tarraco = s.Polygon([(0.94, 41.13), (1.18, 41.05), (1.47, 41.16),
                     (1.76, 41.39), (1.29, 41.33)])
saguntum = s.Polygon([(-0.47, 39.44), (-0.27, 39.48), (-0.19, 39.84),
                      (0.22, 40.24), (0.2, 40.42), (-0.44, 40.04)])
gades = s.Polygon([(-6.43, 36.66), (-6.32, 36.5), (-6.11, 36.25),
                   (-5.92, 36.3), (-6.18, 36.86)])
cap = s.Polygon([(10.16, 36.75), (10.35, 36.81), (10.36, 36.93),
                 (10.23, 37.08), (10.16, 37.03)])


def roman_coast(g):
    """Retain these coasts when all five areas belong to Rome."""
    return g.difference(sicily_region).union(island).union(cap).union(tarraco).union(gades).union(saguntum)


def patch(atlas, name, first, last, region, replacement=EMPTY):
    """Limit replacement to one regional mask and retain other theatres."""
    atlas.edit(name, first, last,
               lambda g, _: g.difference(region).union(replacement))


def sicily(atlas):
    region = sicily_region
    # Hieron's kingdom included Tauromenium, separated by the Catania plain.
    # The western reach to Camarina and Morgantina follows Currie (2020).
    kingdom = island.intersection(s.Polygon([
        (14.33, 36.6), (14.46, 37.1), (14.41, 37.48), (14.64, 37.5),
        (15.12, 37.38), (15.44, 37.25), (15.41, 36.52)
    ]).union(s.box(15.06, 37.78, 15.37, 37.92)))
    mamertines = island.intersection(s.box(15.03, 37.92, 15.62, 38.4))
    early = island.intersection(s.box(14.43, 36.5, 15.62, 37.92)).union(kingdom)
    for name in ('Greek Colonies', 'Greek City-States'):
        patch(atlas, name, -264, -213, region)
    atlas.edit('Mamertines', -264, -264, lambda g, _: mamertines)
    atlas.edit('Mamertines', -263, -257, lambda g, _: EMPTY)
    for start, end, extent in [(-264, -264, early), (-263, -213, kingdom)]:
        atlas.add(SYRACUSE, start, end, extent, 'Syracuse, Sicily', 'Q3979194')

    # Show coastal strongholds instead of shading the entire west as Roman
    # after the first capture of Agrigentum. The last two ports held to 241.
    western = s.Polygon([(12, 37.2), (13.33, 37.15), (13.41, 37.59),
                         (14.13, 37.91), (14.2, 38.36), (12, 38.36)])
    ports = s.Polygon([(12, 37.57), (12.56, 37.66), (12.76, 38.18),
                       (12.77, 38.4), (12, 38.4)])
    agrigentum = s.Polygon([(13.31, 37.22), (13.45, 37.47), (13.77, 37.43),
                            (13.86, 37.12), (13.49, 37.1)])
    for start, end, holdings in [
        (-264, -264, atlas.get(PUNIC, -264).union(ports).difference(mamertines)),
        (-263, -263, western.union(agrigentum)),
        (-262, -255, western),
        (-254, -251, s.box(12, 37.45, 13.04, 38.4)),
        (-250, -242, ports),
        (-241, -214, EMPTY),
        (-213, -213, agrigentum),
        (-212, -211, agrigentum),
        (-210, -32, EMPTY)
    ]:
        ally = early if start == -264 else kingdom if start < -212 else EMPTY
        carthage = island.intersection(holdings).difference(ally)
        roman = island.difference(carthage).difference(ally) if start > -264 else EMPTY
        patch(atlas, PUNIC, start, end, region, carthage)
        patch(atlas, ROME, start, end, region, roman)

    # Sardinia and Corsica passed to Rome in 238/237, before the province
    # was organized in 227. Malta surrendered in the first season of 218.
    for first, last, islands in [(-238, -231, s.box(7.95, 38.6, 10, 43.2)),
                                 (-218, -217, s.box(14, 35.5, 15, 36.3))]:
        patch(atlas, ROME, first, last, islands, atlas.get(PUNIC, first).intersection(islands))
        patch(atlas, PUNIC, first, last, islands)


def hispania(atlas):
    # Exclude Africa and the Balearics. The large 218 Carthaginian footprint
    # confuses the route of Hannibal's expedition with permanent occupation.
    mainland = s.Polygon([(-10, 35.94), (-2.1, 35.94), (-1.65, 37.06),
                          (3.25, 37.55), (3.25, 43.08), (-10, 43.08)])
    mainland = mainland.difference(s.box(1, 38.3, 4.5, 40.3))

    def territory(name, date):
        return atlas.get(name, date).intersection(mainland)

    south = territory(PUNIC, -230)
    for start, end, limit in [
        (-237, -235, [(-8, 37.8), (-5.1, 37.95), (-4.2, 37.65), (-3.7, 36.5)]),
        (-234, -231, [(-8, 38.25), (-6, 38.5), (-3.3, 38.25), (-1.8, 37.23)])
    ]:
        region = s.Polygon(limit + [(limit[-1][0], 35), (-8, 35)])
        holdings = territory(PUNIC, -264).union(south.intersection(region))
        patch(atlas, PUNIC, start, end, mainland, holdings)

    empuries = territory('Greek City-States', -216)
    patch(atlas, 'Greek City-States', -219, -219, mainland, empuries)
    east = territory(PUNIC, -216).union(saguntum).union(gades)
    for start, end, roman_date, punic_date in [
        (-219, -219, None, -216), (-218, -213, -216, -216),
        (-212, -212, -212, -212), (-211, -210, -216, -216),
        (-209, -207, -208, -208), (-206, -204, -203, None)
    ]:
        roman = territory(ROME, roman_date).union(tarraco) if roman_date else EMPTY
        punic = territory(PUNIC, punic_date).union(gades) if punic_date else EMPTY
        if punic_date == -216:
            punic = east
        else:
            roman = roman.union(saguntum)
        if not punic_date:
            roman = roman.union(gades)
        roman = roman.difference(empuries)
        patch(atlas, PUNIC, start, end, mainland, punic.difference(roman))
        patch(atlas, ROME, start, end, mainland, roman)

    atlas.edit(ROME, -203, -32, lambda g, _: g.union(tarraco).union(gades).union(saguntum))
    atlas.edit(PUNIC, -264, -220, lambda g, _: g.union(gades))

    # Follow the Tagus approach to Toletum and the extension of Roman
    # influence after Gracchus's treaties, without claiming the upper Douro.
    carpetania = s.Polygon([(-4.86, 38.76), (-4.34, 39.94), (-3.87, 40.08),
                            (-3.16, 39.27), (-3.03, 38.41), (-4.16, 38.31)])
    atlas.edit(ROME, -192, -127, lambda g, _: g.union(carpetania))
    atlas.edit(ROME, -179, -171, lambda g, _: g.union(territory(ROME, -170)))

    # The Arevaci's upper Douro heartland around Numantia fell in 133.
    # Leave the rest of the later Roman advance into the Meseta unchanged.
    upper_douro = s.Polygon([(-1.23, 41.2), (-1.63, 41.99), (-2.15, 42.11),
                             (-2.73, 41.96), (-2.96, 41.51), (-2.26, 40.7),
                             (-1.76, 40.74)])
    atlas.edit(ROME, -133, -127, lambda g, _: g.union(upper_douro))


def africa(atlas):
    # Ally and opponent colors in the source incorrectly turn Syphax's
    # and Masinissa's lands into a Roman province, even before Scipio landed.
    coast = s.Polygon([(-9, 28), (-9, 35.94), (-2.1, 35.94), (-1.65, 37.06),
                       (5, 37.45), (12, 37.45), (12, 35), (19, 34), (19, 28)])
    # Regulus's 256 expedition ended in defeat and evacuation in 255.
    atlas.edit(ROME, -256, -256, lambda g, _: g.difference(cap))
    patch(atlas, ROME, -255, -248, coast)
    patch(atlas, PUNIC, -255, -248, coast, atlas.get(PUNIC, -264).intersection(coast))
    patch(atlas, ROME, -212, -198, coast)
    before = atlas.get(PUNIC, -216).intersection(coast)
    west = atlas.get('Mauretania', -212)
    patch(atlas, PUNIC, -212, -203, coast, before.difference(west))

    # The united kingdom is dated to 202. Retain the Carthaginian Emporia
    # until the territorial losses reported by Polybius for the 160s.
    core = atlas.get(PUNIC, -197)
    emporia = before.intersection(s.box(9.63, 29, 19, 34.85)).difference(core)
    kingdom = atlas.get(NUMIDIA, -197).difference(emporia)
    patch(atlas, 'Mauretania', -202, -198, coast, atlas.get('Mauretania', -197))
    atlas.add(NUMIDIA, -202, -198, kingdom, 'Numidia', 'Q102679')
    patch(atlas, PUNIC, -202, -198, coast, core.union(emporia))
    atlas.edit(NUMIDIA, -197, -163, lambda g, _: g.difference(emporia))
    atlas.edit(PUNIC, -197, -163, lambda g, _: g.union(emporia))

    # The fall of Carthage in 146 left Rome in possession of the old
    # Carthaginian heartland. Restore the cape omitted by the coarse coast.
    atlas.edit(PUNIC, -264, -147, lambda g, _: g.union(cap))
    # Utica offered its port to Rome in 149, before the fall of Carthage.
    utica = s.Polygon([(9.91, 37.13), (10.12, 37.16), (10.21, 37.04),
                       (10.12, 36.98), (9.96, 37.0)])
    atlas.edit(PUNIC, -149, -147, lambda g, _: g.difference(utica))
    atlas.edit(ROME, -149, -147, lambda g, _: g.union(utica))
    patch(atlas, PUNIC, -146, -145, coast)
    atlas.edit(ROME, -146, -145, lambda g, _: g.union(core))
    atlas.edit(ROME, -146, -32, lambda g, _: g.union(cap))
    # The original link led to an individual king, Jugurtha.
    for _, profile, _ in atlas.rows:
        if profile['Name'] == NUMIDIA:
            profile.update(Wikipedia='Numidia', Wikidata='Q102679')


def correct(atlas):
    sicily(atlas)
    hispania(atlas)
    africa(atlas)
