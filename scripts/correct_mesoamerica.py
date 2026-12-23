"""Model selected political centers using conservative, dated core areas.

See docs/mesoamerica.md for the chronological evidence and the different
meanings of the display windows. Coordinates are approximate lon/lat.
"""

import shapely as s

from correct_america import records


# Name, inclusive years, reference article, Wikidata reference, core outline.
# The article and identifier can refer to the capital site itself.
CORES = (
    ("Tikal", 292, 869, "Tikal", "Q181172", [
        (-89.84, 17.24), (-89.73, 17.43), (-89.5, 17.39), (-89.42, 17.27),
        (-89.47, 17.12), (-89.63, 17.04), (-89.79, 17.11)]),
    ("Caracol", 331, 883, "Caracol", "Q1035336", [
        (-89.29, 16.79), (-89.19, 16.91), (-89.04, 16.92), (-88.93, 16.82),
        (-88.99, 16.66), (-89.16, 16.58), (-89.24, 16.68)]),
    ("Yaxchilán", 359, 808, "Yaxchilan", "Q662263", [
        (-91.16, 16.94), (-91.02, 17.02), (-90.85, 16.98), (-90.79, 16.85),
        (-90.96, 16.77), (-91.11, 16.81)]),
    ("Palenque", 431, 799, "Palenque", "Q181427", [
        (-92.25, 17.47), (-92.13, 17.59), (-91.97, 17.6), (-91.82, 17.48),
        (-91.9, 17.35), (-92.09, 17.31), (-92.22, 17.38)]),
    ("Copán", 435, 821, "Copán", "Q214827", [
        (-89.36, 14.81), (-89.25, 14.94), (-89.11, 14.99), (-88.95, 14.91),
        (-88.99, 14.77), (-89.17, 14.71), (-89.28, 14.74)]),
    ("Piedras Negras", 518, 807, "Piedras Negras (Maya site)", "Q2031261", [
        (-91.45, 17.21), (-91.32, 17.32), (-91.14, 17.29), (-91.08, 17.13),
        (-91.22, 17.02), (-91.39, 17.1)]),
    ("Naranjo", 593, 820, "Naranjo", "Q2662467", [
        (-89.38, 17.15), (-89.3, 17.27), (-89.17, 17.32), (-89.05, 17.21),
        (-89.09, 17.07), (-89.26, 17.01)]),
    ("Calakmul", 636, 810, "Calakmul", "Q272771", [
        (-90.07, 18.11), (-89.96, 18.29), (-89.71, 18.32), (-89.56, 18.17),
        (-89.62, 17.98), (-89.83, 17.9), (-90.01, 17.96)]),
    ("Dos Pilas", 648, 760, "Dos Pilas", "Q909286", [
        (-90.43, 16.41), (-90.38, 16.54), (-90.24, 16.57), (-90.16, 16.46),
        (-90.21, 16.37), (-90.36, 16.34)]),
    ("Xochicalco", 650, 899, "Xochicalco", "Q797120", [
        (-99.48, 18.78), (-99.35, 18.93), (-99.22, 18.92), (-99.14, 18.81),
        (-99.23, 18.68), (-99.39, 18.67)]),
    ("Quiriguá", 738, 810, "Quiriguá", "Q318422", [
        (-89.25, 15.21), (-89.12, 15.35), (-88.9, 15.42), (-88.83, 15.33),
        (-89.01, 15.22), (-89.19, 15.15)]),
    ("Chichén Itzá", 832, 997, "Chichen Itza", "Q5859", [
        (-88.8, 20.67), (-88.73, 20.85), (-88.52, 20.89), (-88.38, 20.79),
        (-88.34, 20.6), (-88.48, 20.5), (-88.7, 20.53)]),
    ("Uxmal", 750, 904, "Uxmal", "Q213232", [
        (-89.94, 20.36), (-89.84, 20.49), (-89.68, 20.5), (-89.57, 20.36),
        (-89.62, 20.21), (-89.78, 20.17), (-89.91, 20.25)]),
    ("Tututepec", 1100, 1521, "Tututepec", "Q1189077", [
        (-98.02, 16.05), (-97.91, 16.29), (-97.68, 16.36), (-97.42, 16.25),
        (-97.24, 16.09), (-97.26, 15.84), (-97.84, 15.84)]),
    ("Mayapán", 1250, 1449, "Mayapan", "Q567966", [
        (-89.7, 20.65), (-89.54, 20.81), (-89.32, 20.8), (-89.2, 20.67),
        (-89.29, 20.5), (-89.52, 20.43), (-89.64, 20.51)]),
    ("Tlaxcala", 1300, 1520, "Tlaxcala (Nahua state)", "Q614072", [
        (-98.48, 19.4), (-98.36, 19.57), (-98.13, 19.6), (-97.93, 19.51),
        (-97.93, 19.32), (-98.06, 19.19), (-98.31, 19.16), (-98.46, 19.24)]),
    ("Kʼicheʼ kingdom", 1400, 1523, "Kʼicheʼ kingdom of Qʼumarkaj", "Q2121220", [
        (-91.45, 15.05), (-91.34, 15.22), (-91.08, 15.24), (-90.91, 15.09),
        (-90.98, 14.94), (-91.23, 14.88), (-91.4, 14.92)]),
    ("Kaqchikel kingdom", 1470, 1523, "Iximche", "Q263509", [
        (-91.16, 14.75), (-91.07, 14.87), (-90.9, 14.86), (-90.78, 14.76),
        (-90.84, 14.62), (-91.02, 14.61), (-91.12, 14.66)]),
    ("Natá chiefdom", 1515, 1521, "", "", [
        (-80.72, 8.34), (-80.6, 8.51), (-80.42, 8.48), (-80.31, 8.32),
        (-80.43, 8.17), (-80.63, 8.2)]),
    ("Nicoya chiefdom", 1522, 1523, "Kingdom of Nicoya", "Q16624774", [
        (-85.62, 10.22), (-85.5, 10.36), (-85.3, 10.3), (-85.2, 10.14),
        (-85.32, 10.01), (-85.52, 10.04)]),
    ("Cuzcatlan", 1524, 1524, "Cuzcatlan", "Q1146786", [
        (-89.41, 13.73), (-89.32, 13.84), (-89.13, 13.84), (-89.04, 13.68),
        (-89.12, 13.55), (-89.3, 13.56), (-89.39, 13.62)]),
)


def correct(atlas):
    # Place each capital on its own side of the former Lake Texcoco. The
    # archive has the two on reversed sides and misses both city centers.
    tenochtitlan = s.Polygon([
        (-99.19, 19.47), (-99.12, 19.51), (-99.06, 19.48),
        (-99.03, 19.40), (-99.11, 19.34), (-99.17, 19.38)])
    texcoco = s.Polygon([
        (-98.98, 19.55), (-98.92, 19.65), (-98.77, 19.67),
        (-98.69, 19.51), (-98.81, 19.39), (-98.96, 19.43)])
    atlas.edit("Texcoco", 1202, 1428, lambda g, year: texcoco)
    atlas.edit("Tenochtitlan", 1326, 1428, lambda g, year: tenochtitlan)
    atlas.edit("Aztec Triple Alliance", 1440, 1449,
               lambda g, year: g.union(tenochtitlan))

    frame = s.box(-106, 7, -78, 26)
    land = s.set_precision(s.union_all([
        shape.intersection(frame) for _, shape in records("ne_50m_land")
        if shape.intersects(frame)
    ]), 1e-5)

    for name, start, end, wiki, qid, outline in CORES:
        core = land.intersection(s.Polygon(outline))

        # Cut only the active interval out of the broader regional layer.
        def exclude(g, year):
            return g.difference(core) if g.intersects(core) else g

        if name == "Tlaxcala":
            atlas.edit("Aztec Triple Alliance", start, end, exclude)
        elif name in {"Tikal", "Caracol", "Yaxchilán", "Palenque", "Copán",
                      "Piedras Negras", "Naranjo", "Calakmul", "Dos Pilas",
                      "Quiriguá", "Chichén Itzá", "Uxmal", "Mayapán"}:
            for layer in ("Mayan City-States", "Later Mayan City-States"):
                atlas.edit(layer, start, end, exclude)

        atlas.add(name, start, end, core, wiki, qid, region='core', notes='mesoamerica')
