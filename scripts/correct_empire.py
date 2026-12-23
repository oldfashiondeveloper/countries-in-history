"""Annual territorial corrections for the early Roman Empire.

All dated snapshots come from the atlas. See docs/rome-empire.md for sources
and the distinction between temporary occupation and provincial authority.
"""
import shapely as s


ROME = 'Roman Empire'
EGYPT = 'Ptolemaic Kingdom'
PARTHIA = 'Parthian Empire'
ARMENIA = 'Kingdom of Armenia'
GORDYENE = 'Kingdom of Gordyene'
OSROENE = 'Kingdom of Osroene'


def _main(geom):
    """Select the contiguous change, excluding slivers from different coastlines."""
    return max(s.get_parts(geom), key=lambda p: p.area)


def _transfer(atlas, donor, recipient, start, end, area, *, new=None):
    """Assign the same land to both sides of an exchange over a closed interval."""
    atlas.edit(donor, start, end, lambda g, y: g - area)
    if new:
        atlas.add(recipient, start, end, area, *new)
    else:
        atlas.edit(recipient, start, end, lambda g, y: g | area)


def _augustus(atlas):
    get = atlas.get

    # At Actium the source labels Antony's entire eastern command as Egypt.
    # Recover the Egyptian core and the reunited pre-annexation Roman outline.
    egypt = get(EGYPT, -30)
    republic = get(ROME, -30)
    atlas.edit(EGYPT, -31, -31, lambda g, y: egypt)
    atlas.edit(EGYPT, -30, -28, lambda g, y: s.Polygon())
    atlas.edit(ROME, -31, -28, lambda g, y: s.Polygon())
    for lo, hi, shape in [(-31, -31, republic), (-30, -28, republic | egypt)]:
        atlas.add('Roman Republic', lo, hi, shape, 'Roman Republic', 'Q17167')

    # Aelius Gallus did not establish a Roman province in Arabia. The source
    # depicts the expedition route all the way south to the Yemeni highlands.
    march = _main(get(ROME, -25) - get(ROME, -19))
    atlas.edit(ROME, -25, -20, lambda g, y: g - march)
    atlas.add('Nabataeans', -25, -20, get('Nabataeans', -27) & march,
              'Nabataeans', 'Q220594')
    for name in ['Sabaeans', 'Himyarite Kingdom']:
        restored = get(name, -27) & march
        atlas.edit(name, -25, -20, lambda g, y: g | restored)

    # Aosta was taken before the rest of the western Alps. Use the northern
    # valley only, bounded by the adjoining source snapshots and a ridge mask.
    western_alps = _main(get(ROME, -19) - get(ROME, -25))
    aosta = western_alps & s.Polygon([
        (6.78, 45.85), (7.1, 45.52), (7.83, 45.49), (8.18, 45.72),
        (8.15, 46.2), (6.9, 46.2),
    ])
    atlas.edit(ROME, -25, -20, lambda g, y: g | aosta)
    alps = _main(get(ROME, -14) - get(ROME, -19))
    atlas.edit(ROME, -15, -15, lambda g, y: g | alps)

    # The Danube south bank after the Pannonian revolt, separate from the
    # much larger North African acquisition in the same source transition.
    pannonian = _main((get(ROME, 43) - get(ROME, 23)) & s.box(14, 45, 21, 49))
    atlas.edit(ROME, 9, 42, lambda g, y: g | pannonian)


def _provinces(atlas):
    get = atlas.get
    # Bring client-state transitions forward from the coarse snapshot dates.
    for name, start, end in [
        ('Kingdom of Cappadocia', 17, 22),
        ('Mauretania', 42, 42),
        ('Thracian Kingdom', 46, 50),
        ('Kingdom of Pontus', 64, 67),
    ]:
        _transfer(atlas, name, ROME, start, end, get(name, start))

    # Agrippa's restored kingdom covered the former Herodian core.
    _transfer(atlas, ROME, 'Judea', 41, 43, _main(get('Judea', 5) & get(ROME, 41)),
              new=('Judea', 'Q104028'))


def _britannia(atlas):
    # Select complete island polygons, never the nearby coast of Gaul.
    window = s.box(-7, 49.5, 2, 60)

    def island(geom):
        return s.union_all([p for p in s.get_parts(geom) if window.covers(p)])

    def replace(lo, hi, shape):
        atlas.edit(ROME, lo, hi, lambda g, y: (g - island(g)) | shape)

    def britain(y):
        return island(atlas.get(ROME, y))

    # Use the southern footprint before the northward advance of Cerialis.
    # Distinguish the conquest of Wales from the advance beyond York.
    south = britain(68)
    north = britain(51)
    replace(51, 67, south)
    replace(71, 76, north)
    replace(77, 79, north | britain(78))
    replace(80, 83, britain(154))
    replace(87, 90, britain(91))
    replace(142, 153, britain(154))
    replace(162, 183, britain(184))
    replace(207, 207, britain(184))
    replace(211, 214, britain(215))


def _east(atlas):
    get = atlas.get
    armenian = ('Kingdom of Armenia (antiquity)', 'Q208404')
    osroene = ('Osroene', 'Q237234')

    # Imperial recognition of a king did not make Armenia a Roman province.
    _transfer(atlas, ROME, ARMENIA, 60, 67, _main(get(ROME, 60) & get(ARMENIA, 68)))

    # Trajan reached the Tigris in 116. Preserve the peak campaign footprint
    # through 117, the year of his death and Hadrian's decision to withdraw.
    lower = _main(get(ROME, 117) & get(PARTHIA, 114))
    _transfer(atlas, PARTHIA, ROME, 116, 116, lower)
    # Return the eastern salient to the local kingdoms and Parthia. Isolate
    # the east to avoid including the independent change in the Dacian border.
    salient = _main(get(ROME, 117) - get(ROME, 154))
    for name, year, meta in [(ARMENIA, 154, armenian),
                             (OSROENE, 127, osroene),
                             (GORDYENE, 127, ('Corduene', 'Q29237'))]:
        restored = _main(salient & get(name, year))
        _transfer(atlas, ROME, name, 118, 126, restored, new=meta)
        salient = salient - restored
    _transfer(atlas, ROME, PARTHIA, 118, 126, salient)

    for lo, hi in [(127, 153), (163, 164)]:
        restored = _main(get(PARTHIA, lo) & get(ARMENIA, 154))
        _transfer(atlas, PARTHIA, ARMENIA, lo, hi, restored, new=armenian)

    # Sackings of the Parthian capital did not transfer lower Mesopotamia.
    for lo, hi, after in [(165, 183, 184), (197, 206, 207)]:
        raid = _main(get(ROME, lo) & get(PARTHIA, after))
        _transfer(atlas, ROME, PARTHIA, lo, hi, raid)

    # Under Severus the client kingdom shrank to Edessa and its hinterland.
    # The western and northern edges follow the inherited Osroene outline.
    kingdom = get(OSROENE, 195)
    core = kingdom & s.Polygon([
        (38.12, 37.19), (38.55, 36.72), (39.08, 36.73),
        (39.48, 37.18), (39.43, 37.95), (38.05, 37.91),
    ])
    _transfer(atlas, OSROENE, ROME, 195, 212, kingdom - core)
    _transfer(atlas, OSROENE, ROME, 213, 214, kingdom)


def correct(atlas):
    _augustus(atlas)
    _provinces(atlas)
    _britannia(atlas)
    _east(atlas)

    # Continue the Republican shoreline through the last full snapshot of
    # this study. Its shapes come from the same source as the earlier work.
    from correct_punic import roman_coast
    for name, start, end in [('Roman Republic', -31, -28), (ROME, -27, 235)]:
        atlas.edit(name, start, end, lambda g, y: roman_coast(g))
