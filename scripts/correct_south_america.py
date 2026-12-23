"""Indigenous cores in South America and the Caribbean. See docs/south-america.md."""

import shapely as s

from correct_america import records


def correct(atlas):
    """Append dated archaeological and political cores without moving existing borders."""
    region = s.box(-83, -35, -47, 21)
    land = s.union_all([g.intersection(region) for _, g in records('ne_50m_land')
                        if g.area > .05 and g.intersects(region)])
    lakes = s.union_all([g for _, g in records('ne_50m_lakes')
                         if g.area > .03 and g.intersects(region)])
    land = s.set_precision(land - lakes, 1e-5)

    def core(name, start, end, points, wiki, qid=''):
        # Hand-drawn coordinates bracket settlement clusters, in longitude, latitude.
        # Exclude the entire swept footprint of any earlier layer in the interval.
        zone = s.Polygon(points)
        assert zone.is_valid, name
        zone = s.set_precision(zone, 1e-5).intersection(land)
        for _, p, g in atlas.rows:
            if p['FromYear'] <= end and start <= p['ToYear'] and zone.intersects(g):
                zone = zone.difference(s.set_precision(g, 1e-5))
        zone = s.union_all([g for g in s.get_parts(zone)
                            if g.geom_type == 'Polygon' and g.area > .003])
        kind = 'culture' if any(w in name for w in ('culture','civilization','settlements')) else 'core'
        atlas.add(name, start, end, zone, wiki, qid, region=kind, notes='south-america')

    # Pacific valleys, the central highlands and the Titicaca basin.
    core('Chinchorro culture', -3400, -890, [
        (-70.6, -18.25), (-70.18, -18.25), (-70.16, -18.53), (-70.25, -18.81),
        (-70.1, -19.24), (-70.18, -19.36), (-70.68, -19.32)
    ], 'Chinchorro culture', 'Q775089')
    core('Caral–Supe civilization', -3000, -1800, [
        (-78.04, -10.52), (-77.66, -10.5), (-77.45, -10.62), (-77.23, -10.88),
        (-77.39, -11.06), (-77.65, -11.11), (-78.02, -10.97)
    ], 'Caral–Supe civilization', 'Q153836')
    core('Chavín culture', -1500, -300, [
        (-77.54, -9.3), (-77.18, -9.03), (-76.93, -9.2), (-77.04, -9.55),
        (-77.02, -9.88), (-77.25, -9.9), (-77.32, -9.61)
    ], 'Chavín culture', 'Q13341477')
    core('Paracas culture', -700, -100, [
        (-76.55, -13.5), (-76.03, -13.57), (-75.86, -13.78), (-75.62, -13.95),
        (-75.68, -14.31), (-76.03, -14.43), (-76.54, -14.13)
    ], 'Paracas culture', 'Q1127723')
    core('Pukara culture', -200, 400, [
        (-70.76, -14.89), (-70.35, -14.67), (-69.87, -14.84), (-69.91, -15.36),
        (-70.18, -15.54), (-70.48, -15.32), (-70.52, -15.09)
    ], 'Pukara culture', 'Q4357480')
    core('Nazca culture', 100, 700, [
        (-75.98, -13.95), (-75.59, -13.86), (-75.37, -14.27), (-75.06, -14.4),
        (-74.79, -14.7), (-74.75, -15.12), (-75.1, -15.36), (-75.82, -14.9),
        (-75.69, -14.54)
    ], 'Nazca culture', 'Q210570')
    core('Moche culture', 200, 850, [
        (-80.24, -6.32), (-79.73, -6.31), (-79.35, -6.57), (-79.31, -6.96),
        (-79.05, -7.23), (-79.01, -7.66), (-78.73, -7.88), (-78.59, -8.37),
        (-78.39, -8.65), (-78.51, -8.89), (-79.19, -8.73), (-80.31, -7.05)
    ], 'Moche culture', 'Q208188')
    core('Recuay culture', 200, 700, [
        (-78.12, -8.88), (-77.99, -8.64), (-77.74, -8.8), (-77.45, -9.21),
        (-77.19, -9.55), (-77.26, -9.92), (-77.61, -9.68), (-77.8, -9.33)
    ], 'Recuay culture', 'Q2658710')
    core('Tiwanaku state', 500, 1000, [
        (-69.29, -16.02), (-68.63, -15.89), (-68.31, -16.16), (-68.35, -16.64),
        (-68.13, -17.12), (-68.36, -17.37), (-68.89, -17.18), (-69.18, -16.68),
        (-69.5, -16.51)
    ], 'Tiwanaku polity', 'Q1307407')
    core('Wari Empire', 600, 1000, [
        (-74.82, -12.97), (-74.55, -12.51), (-74.16, -12.39), (-73.8, -12.71),
        (-73.97, -13.11), (-73.59, -13.58), (-73.68, -14.05), (-74.19, -14.25),
        (-74.53, -13.93), (-74.48, -13.56)
    ], 'Wari Empire', 'Q923516')
    core('Chachapoya culture', 800, 1470, [
        (-78.08, -6.03), (-77.77, -5.91), (-77.61, -6.21), (-77.66, -6.54),
        (-77.4, -6.82), (-77.59, -7.02), (-77.92, -6.82), (-78.04, -6.52)
    ], 'Chachapoya culture', 'Q752688')
    core('Sicán culture', 900, 1374, [
        (-80.37, -6.13), (-79.99, -6.04), (-79.58, -6.2), (-79.43, -6.62),
        (-79.59, -6.9), (-79.91, -6.91), (-80.4, -6.72)
    ], 'Sican culture', 'Q175801')
    core('Chincha Kingdom', 1000, 1400, [
        (-76.38, -13.27), (-76.08, -13.26), (-75.85, -13.36), (-75.99, -13.51),
        (-76.19, -13.61), (-76.4, -13.5)
    ], 'Chincha culture', 'Q2460357')
    core('Ichma culture', 1000, 1469, [
        (-77.32, -11.91), (-77.05, -11.86), (-76.8, -11.96), (-76.61, -12.15),
        (-76.75, -12.37), (-77.12, -12.45)
    ], 'Ichma culture', 'Q5986345')
    core('Diaguita culture', 1000, 1400, [
        (-71.65, -29.67), (-71.07, -29.63), (-70.54, -29.87), (-70.42, -30.21),
        (-70.76, -30.48), (-70.65, -30.82), (-70.98, -31.12), (-71.39, -30.95),
        (-71.94, -31.02)
    ], 'Diaguita', 'Q278944')

    # Western Ecuador and the Colombian river valleys.
    core('Valdivia culture', -3300, -1500, [
        (-81.2, -1.69), (-80.57, -1.69), (-80.48, -1.96), (-80.53, -2.16),
        (-80.4, -2.51), (-80.85, -2.58), (-81.24, -2.22)
    ], 'Valdivia culture', 'Q1755426')
    core('Tumaco–La Tolita culture', -400, 400, [
        (-79.43, 1.1), (-79.04, .99), (-78.81, 1.19), (-78.65, 1.42),
        (-78.36, 1.61), (-78.46, 1.96), (-79.07, 2.01), (-79.49, 1.49)
    ], 'Tumaco-La Tolita culture', 'Q2658318')
    core('Salangome chiefdom', 800, 1474, [
        (-81.06, -1.29), (-80.62, -1.27), (-80.55, -1.46), (-80.62, -1.63),
        (-80.86, -1.74), (-81.1, -1.54)
    ], 'Manteño-Huancavilca culture')
    core('Zenú chiefdoms', -200, 1000, [
        (-75.94, 9.32), (-75.43, 9.16), (-74.94, 9.29), (-74.63, 9.01),
        (-74.54, 8.47), (-74.96, 8.2), (-75.36, 8.45), (-75.56, 8.72),
        (-75.9, 8.66)
    ], 'Zenú', 'Q191322')
    core('San Agustín culture', 1, 800, [
        (-76.52, 2.02), (-76.31, 2.12), (-76.07, 1.95), (-76.12, 1.75),
        (-76.33, 1.7), (-76.5, 1.83)
    ], 'San Agustín culture', 'Q1932509')
    core('Early Quimbaya culture', 1, 900, [
        (-75.89, 5.17), (-75.59, 5.22), (-75.42, 4.96), (-75.55, 4.55),
        (-75.84, 4.31), (-76.04, 4.53), (-75.99, 4.84)
    ], 'Quimbaya', 'Q958351')
    core('Calima culture', 1, 800, [
        (-76.89, 3.99), (-76.59, 4.11), (-76.32, 3.96), (-76.16, 3.66),
        (-76.26, 3.46), (-76.51, 3.57), (-76.67, 3.84)
    ], 'Calima culture', 'Q580167')
    core('Tierradentro culture', 500, 1000, [
        (-76.26, 2.67), (-76.09, 2.81), (-75.94, 2.69), (-75.99, 2.46),
        (-76.19, 2.45)
    ], 'Tierradentro')
    core('Tairona culture', 900, 1525, [
        (-74.33, 11.38), (-74.46, 11.13), (-74.1, 10.91), (-73.73, 11.01),
        (-73.42, 11.26), (-73.59, 11.51)
    ], 'Tairona', 'Q1645057')
    core('Muisca culture', 900, 1489, [
        (-74.47, 4.77), (-74.13, 5.16), (-73.96, 5.25), (-73.74, 5.59),
        (-73.44, 5.78), (-73.18, 5.76), (-73.22, 5.38), (-73.54, 5.22),
        (-73.78, 4.88), (-73.93, 4.63), (-74.24, 4.49)
    ], 'Muisca')
    core('Bacatá chiefdom', 1490, 1536, [
        (-74.47, 4.77), (-74.13, 5.16), (-73.88, 5.24), (-73.78, 4.88),
        (-73.93, 4.63), (-74.24, 4.49)
    ], 'Bacatá', 'Q5716022')
    core('Hunza chiefdom', 1490, 1536, [
        (-73.74, 5.59), (-73.44, 5.78), (-73.18, 5.76), (-73.22, 5.38),
        (-73.54, 5.22), (-73.7, 5.32)
    ], 'Muisca confederations')

    # Mound and settlement systems in the Amazon basin.
    core('Marajoara culture', 400, 1300, [
        (-50.02, -.45), (-49.49, -.37), (-49.05, -.15), (-48.48, -.47),
        (-48.72, -1.03), (-49.28, -1.13), (-49.7, -.86), (-50.04, -.88)
    ], 'Marajoara culture', 'Q2624476')
    core('Casarabe culture', 500, 1400, [
        (-64.83, -14.91), (-64.63, -14.64), (-64.32, -14.7), (-64.07, -14.91),
        (-64.19, -15.29), (-64.46, -15.4), (-64.72, -15.24)
    ], 'Llanos de Moxos (archaeology)')
    core('Upper Xingu settlements', 1250, 1650, [
        (-53.31, -12.35), (-53.18, -12.24), (-53.04, -12.42),
        (-53.01, -12.56), (-53.13, -12.64), (-53.27, -12.51)
    ], 'Kuhikugu')

    # Taíno political and ceremonial centres. The five contact-era names refer
    # to separate clusters, with no attempt to partition the whole of Hispaniola.
    core('Taíno culture of Borikén', 1200, 1500, [
        (-67.01, 18.36), (-66.76, 18.46), (-66.48, 18.37), (-66.39, 18.21),
        (-66.55, 18.09), (-66.86, 18.12)
    ], 'Caguana Ceremonial Ball Courts Site')
    for name, points in [
        ('Marién', [(-72.81, 20.14), (-71.68, 19.99), (-71.46, 19.7),
                    (-71.92, 19.46), (-72.36, 19.45), (-72.63, 19.62)]),
        ('Maguá', [(-71.32, 19.62), (-70.81, 19.73), (-70.34, 19.59),
                   (-69.83, 19.32), (-69.98, 19.07), (-70.55, 19.11), (-70.95, 19.34)]),
        ('Maguana', [(-71.7, 18.99), (-71.26, 19.12), (-70.95, 18.97),
                     (-70.65, 18.71), (-70.92, 18.51), (-71.29, 18.59), (-71.59, 18.68)]),
        ('Jaragua', [(-73.11, 18.64), (-72.46, 18.88), (-71.86, 18.7), (-71.42, 18.45),
                     (-71.36, 18.14), (-71.59, 17.93), (-72.07, 18.17), (-72.79, 18.28)]),
        ('Higüey', [(-69.39, 18.75), (-69.09, 18.94), (-68.47, 18.95),
                    (-68.15, 18.6), (-68.62, 18.06), (-69.12, 18.21)])
    ]:
        core(f'{name} chiefdom', 1490, 1494, points, 'Chiefdoms of Hispaniola')
