"""Reconcile the campaigns with late Warring States and Three Kingdoms maps.

See docs/unification.md. Preserve the source union. Inland partitions are
estimated regional masks around documented capitals, never surveyed borders.
"""
import shapely as s
from shapely import Polygon


def correct(rows):
    ref = {(p['Name'], p['FromYear']):(p,g) for p,g in rows}
    def at(name,year):
        return next((p,g) for p,g in rows if p['Name']==name and p['FromYear']<=year<=p['ToYear'])

    # The source mistakenly puts Wei north of Zhao. Partition the combined
    # footprints around Xinzheng, Daliang, Handan, Ji and the Dai basin.
    names = ['Qin','Han','Zhao','Wei','Chu','Yan']
    extent = s.union_all([at(n,-231)[1] for n in names])
    north = at('Wei',-231)[1].union(at('Zhao',-231)[1]).union(at('Yan',-231)[1])
    yan = north.intersection(Polygon([(115.35,40.8),(115.4,39.6),(115.9,39.05),(117.7,38.6),
                                   (125.5,38.2),(126,43),(115.35,43)]))
    zhao = north.difference(yan)
    dai = zhao.intersection(Polygon([(111.7,39.5),(113.2,39.1),(114.1,39.3),
                                    (115.7,39.1),(116,41),(111.7,41)]))
    liaodong = yan.intersection(Polygon([(119.6,39),(120,41),(120.3,43),(126,43),(126,38)]))
    han = extent.intersection(Polygon([(112.5,34.7),(112.7,34.1),(113.3,33.86),(113.9,33.94),
                                    (114.12,34.4),(113.93,34.86),(113.2,34.93)]))
    wei = extent.intersection(Polygon([(113.2,35.7),(113.95,35.36),(114,34.75),(113.94,34.3),
                                    (114.5,34.0),(115.6,34.16),(116.3,35.05),(115.4,35.9),
                                    (114.45,35.54),(113.76,35.89)])).difference(han).difference(north)
    chu = at('Chu',-231)[1].difference(wei).difference(han)
    def replace(name, start, a, b, g, identity=None):
        p = ref[identity or (name,start)][0]
        pair=({**p,'FromYear':a,'ToYear':b},g)
        if (name,start) in updates:
            extra.append(pair)
        else:
            updates[name,start]=pair

    updates, extra = {}, []
    for yr in [-247,-230,-228,-226,-225,-223]:
        residual = extent.difference(s.union_all([
            *([han] if yr < -230 else []),
            *([zhao] if yr < -228 else [dai]),
            *([wei] if yr < -225 else []),
            *([chu] if yr < -223 else []),
            yan if yr < -226 else liaodong]))
        a,b = {-247:(-277,-231),-230:(-230,-229),-228:(-230,-227),-226:(-230,-226),
               -225:(-225,-224),-223:(-223,-223)}[yr]
        if yr == -247:
            replace('Qin',a,a,-248,ref['Qin',a][1])
        replace('Qin',a,yr,b,residual)

    for name,year in [('Wei',-291),('Yan',-291)]:
        replace(name,year,year,-248,ref[name,year][1])
    replace('Wei',-225,-247,-231,wei)
    replace('Wei',-223,-230,-226,wei)
    replace('Yan',-291,-247,-227,yan)
    replace('Yan',-291,-226,-223,liaodong)
    replace('Han',-247,-247,-231,han)
    replace('Zhao',-247,-247,-231,zhao)
    replace('Zhao',-230,-230,-229,zhao)
    extra.append(({**at('Dai',-206)[0], 'Wikidata':'', 'Wikipedia':'Dai (Warring States period)',
                   'FromYear':-228,'ToYear':-223},dai))
    for a,b in [(-247,-231),(-230,-226),(-225,-224)]:
        replace('Chu',a,a,b,chu)
    for name in ('Qi','Qin'):
        replace(name,-222,-222,-222,ref[name,-222][1])
    replace('Qin Dynasty',-218,-221,-213,ref['Qin Dynasty',-218][1])

    # The southern Han remnant in 224–237 actually belongs to Sun Quan.
    # Retain the Wu label for his administration before the 229 imperial title.
    wei_mask = ref['Cao Wei',224][1]
    shu = ref['Shu Han',224][1]
    wu = ref['Eastern Wu',215][1].union(ref['Han Dynasty',224][1])
    replace('Han Dynasty',215,215,219,ref['Han Dynasty',215][1])
    replace('Han Dynasty',215,220,220,shu)
    replace('Cao Wei',224,220,237,wei_mask)
    replace('Shu Han',224,221,237,shu)
    replace('Eastern Wu',215,215,219,ref['Eastern Wu',215][1])
    replace('Han Dynasty',224,220,237,wu,('Eastern Wu',215))
    for name in ['Eastern Wu','Western Jin']:
        replace(name,265,265,279,ref[name,265][1])
    replace('Western Jin',283,280,286,ref['Western Jin',283][1])
    def clean(pair):
        p,g = pair
        g=s.set_precision(g,1e-5)
        return p,s.union_all([poly for poly in s.get_parts(g) if poly.area > .00001])
    return [clean(updates[p['Name'],p['FromYear']]) if (p['Name'],p['FromYear']) in updates else (p,g)
            for p,g in rows] + [clean(pair) for pair in extra]
