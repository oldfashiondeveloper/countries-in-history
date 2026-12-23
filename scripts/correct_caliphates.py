"""Refine the western Asian and African transitions of 622–665 CE.

Use the original snapshots for land, shorelines and regional envelopes.
The control lines inside those envelopes are editorial approximations.
See docs/islam-expansion.md for dates, sources and limitations.
"""
from functools import lru_cache

import shapely as s


MEDINA = 'Polity of Medina'
RASHIDUN = 'Rashidun Caliphate'
UMAYYAD = 'Umayyad Caliphate'
SYRIA = "Muawiya's Syrian faction"
PERSIA = 'Sasanian Empire'
BYZANTIUM = 'Byzantine Empire'
GHASSAN = 'Ghassanids'
LAKHM = 'Lakhmid Kingdom'


def region(*points):
    return s.set_precision(s.Polygon(points), 1e-5)


def correct(atlas):
    original = lru_cache(None)(atlas.get)

    def take(name, start, end, shape):
        atlas.edit(name, start, end, lambda g, year: g.difference(shape))

    def give(name, start, end, shape):
        atlas.edit(name, start, end, lambda g, year: g.union(shape))

    def transfer(donor, recipient, start, end, shape):
        if not shape.is_empty:
            take(donor, start, end, shape)
            give(recipient, start, end, shape)

    # The first footprint represents the oasis. A series of inland settlements
    # precedes Mecca's surrender. Do not infer sovereignty from caravan raids.
    oasis = region((39.41, 24.54), (39.56, 24.69), (39.82, 24.57),
                   (39.77, 24.35), (39.55, 24.29), (39.39, 24.42))
    northern_oases = region(
        (39.39, 24.42), (39.11, 24.79), (38.98, 25.36), (38.72, 25.76),
        (37.75, 26.48), (37.92, 26.88), (39.12, 26.18), (40.51, 26.23),
        (40.76, 25.97), (40.36, 25.73), (39.68, 25.42), (39.82, 24.57),
        (39.77, 24.35), (39.55, 24.29))
    atlas.add(MEDINA, 622, 627, oasis, 'First Islamic state', 'Q76821846')
    atlas.add(MEDINA, 628, 629, northern_oases, 'First Islamic state', 'Q76821846')

    # Project the later Arabian coastline back onto the alliance network.
    # The large inland gaps have no securely reconstructed tribal boundary.
    arabia = original(RASHIDUN, 633)
    northern = original(GHASSAN, 633).intersection(region(
        (34.2, 26), (34.7, 29.43), (35.26, 29.63), (36.44, 29.05),
        (38.51, 28.94), (39.75, 29.98), (40.55, 29.23), (40.3, 26)))
    west = arabia.intersection(region(
        (33, 30.5), (40.14, 30.5), (41.16, 28.04), (41.29, 25.68),
        (40.89, 23.12), (40.72, 21.04), (40.12, 20.46), (38, 20.8)))
    yemen = original(PERSIA, 630).intersection(s.box(39, 11, 53, 18))
    coast = original(PERSIA, 630).intersection(arabia)
    first = west.union(northern).union(yemen.intersection(region(
        (39, 12), (45.75, 12.4), (45.36, 14.39), (45.61, 15.38),
        (45.08, 16.18), (44.95, 17.85), (39, 18.7))))
    second = arabia.union(northern).difference(region(
        (43.4, 30.1), (46.96, 26.88), (48.12, 24.41), (47.68, 23.52),
        (46.76, 23.13), (45.2, 23.94), (44.36, 25.44), (44.01, 27.09)))
    atlas.add(MEDINA, 630, 630, first, 'First Islamic state', 'Q76821846')
    atlas.add(MEDINA, 631, 631, second, 'First Islamic state', 'Q76821846')
    take(PERSIA, 630, 630, first)
    take(PERSIA, 631, 632, coast.union(yemen))
    for neighbor in (GHASSAN, LAKHM):
        take(neighbor, 630, 630, first)
        take(neighbor, 631, 631, second)
    take(GHASSAN, 633, 633, northern)

    # Use a late-year convention. By the close of 632 the main Najdi
    # resistance had been defeated. Hadramawt and eastern Arabia remain
    # outside the main area until the final campaigns early in 633.
    holdouts = region((45.38, 16.29), (45.91, 14.92), (46.17, 12),
                      (54.17, 12), (53.46, 16.61), (50, 17.89), (47.89, 17.28))
    gulf = region((48.71, 24.56), (48.32, 26.05), (48.74, 27.85),
                  (52.15, 28.11), (52.26, 24.56), (50.22, 23.88))
    ridda = arabia.union(northern).difference(holdouts.union(gulf))
    for neighbor in (GHASSAN, LAKHM):
        take(neighbor, 632, 632, ridda)
    atlas.add(RASHIDUN, 632, 632, ridda, RASHIDUN, 'Q12490507')
    give(RASHIDUN, 633, 633, northern)

    # Hira and the western Euphrates in 633, followed by the Syrian front.
    hira = original(LAKHM, 633).intersection(region(
        (40.01, 30.58), (41.28, 31.69), (43.53, 32.87), (44.37, 32.32),
        (45.25, 31.32), (47.93, 30.51), (48.32, 27.48), (41, 27.23)))
    transfer(LAKHM, RASHIDUN, 633, 633, hira)
    future = original(RASHIDUN, 638)
    levant = original(BYZANTIUM, 636).intersection(future)
    homs = levant.intersection(region(
        (35.68, 33.51), (36.06, 34.69), (36.62, 35.23), (38.04, 34.97),
        (38.56, 34.14), (37.45, 33.21)))
    transfer(BYZANTIUM, RASHIDUN, 636, 636, homs)
    syria = levant.intersection(region(
        (33.38, 30.28), (35.29, 37.08), (37.64, 37.15), (39.43, 35.85),
        (38.31, 33.96), (36.81, 31.12)))
    transfer(BYZANTIUM, RASHIDUN, 637, 637, syria)
    # Caesarea's harbor continued to receive Byzantine support by sea.
    caesarea = syria.intersection(region(
        (34.62, 32.76), (35.06, 32.66), (35.04, 32.37), (34.61, 32.31)))
    transfer(RASHIDUN, BYZANTIUM, 637, 640, caesarea)
    iraq = original(PERSIA, 637).intersection(future)
    tigris = iraq.intersection(region(
        (40.31, 31.21), (42.61, 33.43), (44.25, 34.29), (45.29, 34.78),
        (46.65, 33.74), (48.27, 30.49), (47.98, 29.26), (45.15, 28.51)))
    transfer(PERSIA, RASHIDUN, 637, 637, tigris)

    # The Persian campaign moved from the Tigris to the Zagros. Preserve
    # the Sasanian court's contracting eastern territory until 651.
    iran = original(PERSIA, 641).intersection(original(RASHIDUN, 644))
    khuzestan = iran.intersection(region(
        (46.33, 29.54), (46.47, 33.32), (48.45, 32.97), (49.87, 31.41),
        (50.19, 30.08), (49.31, 29.43)))
    zagros = iran.intersection(region(
        (43.14, 35.02), (45, 36.06), (48.05, 35.93), (49.53, 34.98),
        (50.11, 32.94), (49.87, 31.41), (48.1, 31.28), (45.78, 32.06)))
    transfer(PERSIA, RASHIDUN, 641, 643, khuzestan)
    transfer(PERSIA, RASHIDUN, 642, 643, zagros)
    east = original(RASHIDUN, 644).intersection(region(
        (50.15, 29.87), (50.77, 31.22), (52.43, 32.16), (54.4, 33.07),
        (55.35, 35.93), (56.15, 38.45), (63.52, 40.62), (69.97, 37.84),
        (69.98, 24.03), (53.68, 23.86)))
    last = east.intersection(region(
        (55.23, 35.21), (56.54, 32.96), (60.15, 30.87), (61.49, 30.25),
        (64.37, 30.44), (68.54, 32.62), (68.42, 40.94), (55, 39.72)))
    for start, end, remnant in ((644, 649, east), (650, 650, last)):
        take(RASHIDUN, start, end, remnant)
        atlas.add(PERSIA, start, end, remnant, PERSIA, 'Q83891')

    # Egypt's conquest was gradual. The evacuation of Alexandria postdates
    # the surrender agreement. The Byzantine fleet regained it briefly.
    egypt = original(BYZANTIUM, 638).intersection(original(RASHIDUN, 641))
    sinai = egypt.intersection(region(
        (32.11, 31.56), (32.47, 30.56), (32.84, 29.76), (33.39, 28.98),
        (34.18, 27.26), (36.61, 28.37), (35.74, 32.35)))
    transfer(BYZANTIUM, RASHIDUN, 639, 640, sinai)
    delta = egypt.intersection(region(
        (32.78, 29.87), (31.53, 30.01), (31.21, 30.11), (31.33, 30.49),
        (31.88, 30.71), (32.39, 31.47), (33.83, 30.94)))
    transfer(BYZANTIUM, RASHIDUN, 640, 640, delta)
    alexandria = egypt.intersection(region(
        (29.21, 31.54), (29.51, 30.95), (29.94, 30.93), (30.55, 31.26),
        (30.44, 31.72)))
    for year in (641, 645):
        transfer(RASHIDUN, BYZANTIUM, year, year, alexandria)

    # Hold the line west of Cyrenaica after the first Maghreb expeditions.
    # The raid at Sufetula did not eliminate the exarchate at Carthage.
    africa = next(g for g in s.get_parts(original(BYZANTIUM, 644))
                  if s.contains_xy(g, 10.16, 36.79))
    cyrenaica = africa.intersection(original(UMAYYAD, 666))
    tripoli = africa.intersection(region(
        (11.93, 33.36), (12.21, 32.53), (13.27, 32.39), (14.62, 32.47),
        (15.24, 32.86), (14.16, 33.52)))
    transfer(BYZANTIUM, RASHIDUN, 642, 646, cyrenaica)
    transfer(BYZANTIUM, RASHIDUN, 643, 643, tripoli)
    strait = original(BYZANTIUM, 644).intersection(s.box(-7, 34, -4, 36))
    west_africa = africa.difference(cyrenaica).union(strait)
    take(RASHIDUN, 647, 655, s.box(0, 24, 18.8, 36.01))
    take(RASHIDUN, 647, 655, west_africa)
    give(BYZANTIUM, 647, 655, west_africa)
    transfer(BYZANTIUM, RASHIDUN, 656, 660, cyrenaica)
    transfer(BYZANTIUM, UMAYYAD, 661, 665, cyrenaica)

    # Separate the Syrian opposition from the post-661 dynasty.
    # Egypt passed to Amr on Muawiya's behalf in 658.
    bloc = original(UMAYYAD, 656)
    nile = next(g for g in s.get_parts(original(RASHIDUN, 656))
                if s.contains_xy(g, 31.24, 30.04))
    take(UMAYYAD, 656, 660, bloc)
    take(RASHIDUN, 658, 660, nile.union(cyrenaica))
    atlas.add(SYRIA, 656, 657, bloc, 'First Fitna')
    atlas.add(SYRIA, 658, 660, bloc.union(nile).union(cyrenaica), 'First Fitna')
    rest = original(RASHIDUN, 661)
    transfer(RASHIDUN, UMAYYAD, 661, 665, rest)
