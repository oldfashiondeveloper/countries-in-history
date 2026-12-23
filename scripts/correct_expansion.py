"""Split only the affected dates. Keep unrelated public polity IDs stable."""
import shapely as s


def polygons(g):
    if g.is_empty:
        return s.Polygon()
    parts = [p for p in s.get_parts(g) if p.geom_type == 'Polygon' and p.area > 1e-6]
    return s.set_precision(s.union_all(parts), 1e-5) if parts else s.Polygon()


class Atlas:
    def __init__(self, rows):
        self.original = rows
        self.rows = [(i, p, g) for i, (p, g) in enumerate(rows)]

    def get(self, name, year):
        for p, g in self.original:
            if p['Name'] == name and p['FromYear'] <= year <= p['ToYear']:
                return s.set_precision(g, 1e-5)
        return s.Polygon()

    def add(self, name, start, end, geom, wiki='', qid='', *, region=None, notes=None):
        assert not geom.is_empty and start <= end
        profile = dict(Name=name, FromYear=start, ToYear=end, Wikipedia=wiki,
                       Wikidata=qid, MemberOf='', SeshatID='')
        if region:
            assert region in ('core','culture','warlord') and notes
            profile.update(region=region, reference=(
                'https://github.com/oldfashiondeveloper/countries-in-history/blob/main/docs/' + notes + '.md'))
        self.rows.append((None, profile, polygons(geom)))

    def edit(self, name, start, end, fn):
        result = []
        for i, p, g in self.rows:
            a, b = p['FromYear'], p['ToYear']
            if p['Name'] != name or b < start or a > end:
                result.append((i, p, g))
                continue
            lo, hi = max(a, start), min(b, end)
            changed = polygons(fn(s.set_precision(g, 1e-5), lo))
            if changed.equals(g):
                result.append((i, p, g))
                continue
            if a < lo:
                result.append((i, dict(p, ToYear=lo-1), g))
            if not changed.is_empty:
                result.append((i, dict(p, FromYear=lo, ToYear=hi), changed))
            if hi < b:
                result.append((i, dict(p, FromYear=hi+1), g))
        self.rows = result

    def finish(self):
        slots = [None] * len(self.original)
        extra = []
        for i, p, g in self.rows:
            assert not g.is_empty and g.is_valid, (p['Name'], p['FromYear'])
            if i is not None and slots[i] is None:
                slots[i] = p, g
            else:
                extra.append((p, g))
        for i, row in enumerate(slots):
            if row is None:
                previous = self.original[i][0]
                # Prefer another interval of the same polity for retired snapshots.
                if extra:
                    j = min(range(len(extra)), key=lambda k: (
                        previous['Name'] != extra[k][0]['Name'],
                        abs(previous['FromYear']-extra[k][0]['FromYear'])))
                    slots[i] = extra.pop(j)
        return [r for r in slots if r] + extra


def correct(rows):
    import correct_punic
    import correct_empire
    import correct_caliphates
    atlas = Atlas(rows)
    correct_punic.correct(atlas)
    republic(atlas)
    correct_empire.correct(atlas)
    correct_caliphates.correct(atlas)
    umayyads(atlas)
    return atlas.finish()


def transfer(atlas, donor, recipient, begin, end, area):
    """Transfer the same footprint on both sides of a frontier."""
    assert area.area > .001, (donor, recipient, begin)
    atlas.edit(donor, begin, end, lambda g, _: g - area)
    atlas.edit(recipient, begin, end, lambda g, _: g | area)


def republic(atlas):
    """See docs/rome-gaul.md for the limits of these control zones."""
    rome = 'Roman Republic'
    greek = 'Greek City-States'
    get = atlas.get
    macedonia = get(rome, -144) & get(greek, -164)
    transfer(atlas, greek, rome, -148, -145, macedonia & s.box(19, 39.6, 25, 42.5))
    transfer(atlas, greek, rome, -146, -145, macedonia & s.box(19, 36, 25, 39.6))
    transfer(atlas, 'Achaean League', rome, -146, -145, get('Achaean League', -164))
    for donor, start, template in [('Kingdom of Pergamon', -129, -126),
                                   ('Kingdom of Bithynia', -74, -66),
                                   ('Seleucid Empire', -64, -63)]:
        # In Asia Minor Rome distributed some districts to allied kings.
        for recipient in [rome, 'Kingdom of Pontus', 'Kingdom of Cappadocia', 'Galatia', greek]:
            part = get(donor, start) & get(recipient, template)
            if part.area > .01:
                transfer(atlas, donor, recipient, start, template-1, part)
        atlas.edit(donor, start, template-1, lambda g, _: s.Polygon())
    transfer(atlas, greek, rome, -67, -67,
             get(greek, -67) & get(rome, -66) & s.box(23.3, 34.6, 26.4, 35.8))
    transfer(atlas, 'Nabataeans', rome, -64, -64,
             get('Nabataeans', -64) & get(rome, -63) & s.box(35, 32.4, 40, 35))
    transfer(atlas, 'Ptolemaic Kingdom', rome, -58, -51,
             get('Ptolemaic Kingdom', -58) & s.box(32.2, 34.4, 34.8, 35.8))

    # Preserve the Mediterranean province before Caesar's campaigns. Use
    # only the later Gallic land envelope, excluding Britain and the Alps.
    envelope = s.Polygon([(-5.7, 48.9), (-2.1, 43.5), (1.5, 42.7), (7, 42.8),
                          (6.25, 45.05), (6.3, 46.4), (8.4, 47.7), (7, 52.5),
                          (2, 51.3), (1.3, 50.5), (-1, 49.99)])
    gaul = get(rome, -50) & envelope
    province = get(rome, -110) & envelope
    transfer(atlas, greek, rome, -121, -111, province)
    toulouse = s.Polygon([(1, 43.18), (1.08, 43.77), (1.76, 43.94),
                          (2.69, 43.59), (3.15, 43.11), (2, 42.88)]) & gaul
    atlas.edit(rome, -106, -51, lambda g, _: g | toulouse)
    # Regional estimates based on the campaigns in Caesar and Hirtius.
    east = s.Polygon([(3.8, 45.65), (3.71, 47.01), (5.18, 47.34),
                      (6.18, 48.18), (8.3, 48.2), (6.4, 45), (4.9, 44.27)])
    belgica = s.Polygon([(.3, 49.4), (2.55, 48.85), (4.15, 48.56),
                         (5.66, 47.23), (8, 47.65), (8, 52.5), (1, 51.8)])
    atlantic = s.Polygon([(-6, 49.6), (1.55, 50), (1.63, 47.26), (.25, 45.86),
                          (1.4, 44.52), (2, 43.02), (-2, 43), (-6, 48.3)])
    eburones = s.Polygon([(4.55, 51.75), (4.97, 50.47), (6.18, 49.95),
                          (7.24, 51.08), (6.4, 52.4)])
    uxello = s.Point(1.68, 44.95).buffer(.29, quad_segs=4)
    for lo, hi, control in [(-58, -58, east), (-57, -57, east | belgica),
                            (-56, -55, east | belgica | atlantic),
                            (-54, -54, (east | belgica | atlantic) - eburones),
                            (-53, -53, east | belgica | atlantic),
                            (-52, -52, gaul - uxello), (-51, -51, gaul)]:
        atlas.edit(rome, lo, hi, lambda g, _: g | (gaul & control))


def umayyads(atlas):
    """Limit changes to regional envelopes in the reference snapshots."""
    get = atlas.get
    caliphate, byzantium = 'Umayyad Caliphate', 'Byzantine Empire'
    goths, abbasids = 'Visigothic Kingdom', 'Abbasid Caliphate'
    # The source leaves the Hejaz, Iraq and Egypt empty during the civil war.
    # Distinguish Ibn al-Zubayr's main bases from Syria and the rest of the east.
    east = (get(caliphate, 674) & s.box(24, 9, 50, 39)) - get(byzantium, 682)
    hejaz = east & s.Polygon([(33, 28), (39, 28.7), (43.72, 26), (44, 19),
                              (41.4, 17), (37, 20)])
    iraq = east & s.Polygon([(39.5, 33.8), (42.2, 37), (44, 37),
                             (48.5, 31), (48.85, 29.6), (43, 29.9)])
    for lo, hi, area in [(682, 682, s.Polygon()), (683, 683, hejaz),
                         (684, 690, hejaz | iraq), (691, 691, hejaz)]:
        atlas.edit(caliphate, lo, hi, lambda g, _: (g | east) - area)
        if not area.is_empty:
            atlas.add('Zubayrid Caliphate', lo, hi, area, 'Abd Allah ibn al-Zubayr')

    # From the garrison at Kairouan to the fall of Byzantine Carthage.
    coast = get(caliphate, 674) & get(byzantium, 666) & s.box(9, 31, 20, 36)
    transfer(atlas, byzantium, caliphate, 670, 673, coast)
    kairouan = s.Polygon([(8.65, 35.9), (10.39, 36.01), (10.67, 35.3),
                          (9.96, 34.94), (8.46, 35.23)]) & get(caliphate, 682)
    atlas.edit(caliphate, 683, 687, lambda g, _: g - kairouan)
    atlas.add("Kusaila's coalition", 683, 687, kairouan, 'Kusaila')
    transfer(atlas, byzantium, caliphate, 698, 704,
             get(byzantium, 692) & get(caliphate, 705) & s.box(8, 35, 12, 37.6))
    transfer(atlas, byzantium, caliphate, 708, 709,
             get(byzantium, 705) & get(caliphate, 710) & s.box(-6.5, 35, -5, 36))

    # Southern and central corridors in 711. Keep the eastern and northern
    # regions separate until the later surrenders and campaigning seasons.
    peninsula = get(goths, 710) & get(caliphate, 718) & s.box(-10, 35.9, 4, 42.9)
    first = s.Polygon([(-6.48, 36.55), (-5.4, 37.79), (-4.92, 38.75),
                       (-4.58, 40.15), (-3.45, 40.34), (-3.18, 38.52),
                       (-4.32, 37.36), (-5.2, 35.9), (-6.48, 35.99)])
    second = first | s.Polygon([(-6.38, 36.58), (-6.21, 38.13), (-5.32, 38.63),
                                  (-3.6, 40.4), (-2.75, 39.05), (-3.85, 37.27), (-5.1, 36)])
    third = s.Polygon([(-9.7, 35.9), (-9.64, 39.45), (-5.2, 40.41),
                       (-2, 40.63), (.46, 39.1), (-.54, 35.9)])
    for lo, hi, mask in [(711, 711, first), (712, 712, second), (713, 713, third),
                         (714, 717, s.box(-10, 35, 4, 42.9))]:
        transfer(atlas, goths, caliphate, lo, hi, peninsula & mask)
    transfer(atlas, goths, caliphate, 719, 723,
             get(goths, 718) & get(caliphate, 724) & s.box(2.57, 42.3, 3.33, 43.27))

    # Track the irrigated oases and lower Indus separately from expedition
    # routes. The Türgesh counteroffensive interrupted control of Bukhara.
    bukhara = s.Polygon([(63.95, 39.19), (63.9, 40.12), (64.77, 40.27),
                          (65.26, 39.69), (64.52, 39.21)])
    samarkand = s.Polygon([(64.4, 39.4), (65.56, 40.16), (67.36, 39.95),
                            (67.46, 39.36), (65.1, 39.22)])
    for lo, hi, mask in [(709, 711, bukhara), (712, 727, bukhara | samarkand),
                         (728, 728, samarkand), (729, 749, bukhara | samarkand)]:
        transfer(atlas, 'Türgesh', caliphate, lo, hi, mask)
    sindh = get(caliphate, 718) & s.Polygon([(66.6, 23.4), (68.1, 28.62),
                                             (69.51, 28.18), (70.35, 23.45)])
    atlas.edit(caliphate, 712, 717, lambda g, _: g | sindh)
    atlas.edit(caliphate, 741, 749, lambda g, _: g | sindh)
    # The Abbasids took Damascus in 750. The Córdoba branch remained separate.
    core = get(caliphate, 750) & get(abbasids, 751)
    transfer(atlas, caliphate, abbasids, 750, 750, core)
    atlas.edit(abbasids, 750, 750, lambda g, _: g | bukhara | samarkand)
    atlas.edit(abbasids, 750, 756, lambda g, _: g | sindh)
