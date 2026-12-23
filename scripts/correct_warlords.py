"""Regional military control in Republican China. See docs/warlords.md."""
from collections import defaultdict
import shapely as s
from correct_america import records
from correct_expansion import polygons

ROC = 'Republic of China'
JAPAN = 'Empire of Japan'
SHENG = 'Xinjiang (Sheng Shicai)'
COALITION = 'Anti-Kuomintang Coalition'
MANCHU = 'Manchukuo'
NOTES = 'https://github.com/oldfashiondeveloper/countries-in-history/blob/main/docs/warlords.md'


def outline(*coords):
    return s.set_precision(s.Polygon(coords), .00001)


def province_masks():
    # Simplify a shared coverage to preserve seams, then adjust for historical provinces.
    data = {p['iso_3166_2'][3:]: g for p, g in records('states50') if p['iso_3166_2'].startswith('CN-')}
    areas = s.coverage_simplify(list(data.values()), .054)
    m = {k: s.set_precision(g, .00001) for k, g in zip(data, areas)}
    m['GD'] |= m['HI']
    m['JS'] |= m['SH']
    m['SC'] |= m['CQ']
    m['HE'] |= m['TJ'] | m['BJ']
    # Extend external provinces to the atlas coast and border, never past the parent mask.
    def extend(key, distance, others=''):
        m[key] = m[key].buffer(distance, quad_segs=2).simplify(.03) - s.union_all(
            [m[k] for k in others.split()])
    extend('XJ', 1.25, 'GS QH XZ')
    extend('YN', .4, 'SC XZ GZ GX')
    extend('GX', .28, 'GD HN GZ YN')
    extend('GD', .26, 'GX HN JX FJ')
    extend('FJ', .3, 'GD JX ZJ')
    extend('ZJ', .25, 'FJ JX AH JS')
    extend('JS', .3, 'ZJ AH SD')
    extend('SD', .35, 'JS AH HA HE')
    extend('HE', .32, 'SD HA SX NM LN')
    # Suiyuan, Chahar and Rehe were separate commands. Ningxia included the western banners.
    west = m['NM'] & outline((95,37),(106,37),(106.8,39),(106.4,40),(105,42.7),(95,45))
    m['NX'] |= west
    m['Sui'] = (m['NM'] - west) & s.box(95,35,113.7,47)
    m['Cha'] = (m['NM'] & s.box(113.7,40,116.8,47)) | (m['HE'] & s.box(113,40.35,116.05,43))
    m['Re'] = (m['NM'] | m['HE'] | m['LN']) & outline(
        (116.55,40.64),(118.35,40.27),(119.73,40.35),(121.35,41.3),(122,43.5),(120,45.5),(116.8,45.8))
    m['HE'] -= m['Cha'] | m['Re']
    m['NE'] = (m['HL'] | m['JL'] | m['LN'] | (m['NM'] & s.box(116.8,38,125,56))).buffer(
        .62, quad_segs=2).simplify(.03) - m['Re'] - m['HE'] - m['Cha']
    return m


def commands(m):
    """Rows in priority order. Earlier local zones take priority over enclosing coalitions."""
    sc, sd, gd, nx = (m[k] for k in ('SC', 'SD', 'GD', 'NX'))
    borderlands = outline((96,27),(101,26.4),(103.3,26),(103.5,28.4),(103,29.5),
                          (103.45,30.38),(102.8,31.3),(100,32.9),(96,32))
    xikang = borderlands & (sc | m['XZ'])
    khotan = outline((76.8,36.2),(77.6,38.55),(80.8,38.85),(84.4,38.4),(86,37.4),
                     (84.7,36.2),(81.2,35.7),(78,35.4))
    hexi = m['GS'] & outline((90,37.2),(100,36.8),(103.55,36.95),(104.3,39),(101,43),(90,43))
    qinghai = m['QH'] & outline((97.3,35.2),(100.5,34.45),(104,35.3),(104,38),(99,38.8),(96.6,37.2))
    ningxia = nx & s.box(103,37,108,40.15)
    yield 1912,1927,'Xinjiang (Yang Zengxin)',m['XJ']
    yield 1928,1932,'Xinjiang (Jin Shuren)',m['XJ']
    yield 1933,1933,'36th Division (Ma Zhongying)',outline(
        (91.4,42.35),(92.4,41.3),(95.8,41.75),(95.2,43.9),(93,44.1),(91.3,43.25))
    yield 1934,1936,'Khotan (Ma Hushan)',khotan
    yield 1933,1936,SHENG,m['XJ'] - outline((73,34),(83,34),(88,38),(82,40.8),(76,41),(73,40))
    yield 1937,1943,SHENG,m['XJ']
    yield 1913,1920,'Ningxia (Ma Fuxiang)',ningxia
    yield 1921,1925,'Ningxia (Ma Hongbin)',ningxia
    yield 1930,1932,'Ningxia (Ma Hongbin)',nx
    yield 1933,1948,'Ningxia (Ma Hongkui)',nx
    yield 1912,1930,'Ninghai Army (Ma Qi)',qinghai
    yield 1931,1935,'Qinghai (Ma Lin)',m['QH']
    yield 1936,1948,'Qinghai (Ma Bufang)',m['QH']
    yield 1931,1941,'Hexi Corridor (Ma Buqing)',hexi
    yield 1913,1920,'Yunnan clique (Tang Jiyao)',m['YN']
    yield 1921,1921,'Yunnan clique (Gu Pinzhen)',m['YN']
    yield 1922,1926,'Yunnan clique (Tang Jiyao)',m['YN']
    yield 1927,1944,'Yunnan clique (Long Yun)',m['YN']
    yield 1945,1948,'Yunnan clique (Lu Han)',m['YN']
    yield 1913,1919,'Xingyi clique (Liu Xianshi)',m['GZ']
    yield 1920,1920,'Guizhou army (Wang Wenhua)',m['GZ']
    yield 1923,1925,'Guizhou army (Yuan Zuming)',m['GZ']
    yield 1926,1928,'Tongzi clique (Zhou Xicheng)',m['GZ']
    yield 1929,1931,'Tongzi clique (Mao Guangxiang)',m['GZ']
    yield 1932,1932,'Tongzi clique (You Guocai)',m['GZ']
    yield 1933,1934,'Tongzi clique (Wang Jialie)',m['GZ']
    old, new = 'Old Guangxi clique (Lu Rongting)', 'New Guangxi clique (Li Zongren and Bai Chongxi)'
    yield 1912,1920,old,m['GX']
    yield 1916,1919,old,gd
    yield 1923,1923,old,m['GX'] & s.box(105,22.6,110.6,26.6)
    yield 1924,1924,new,m['GX'] & s.box(106.9,20,113,24.45)
    yield 1925,1948,new,m['GX']
    yield 1927,1928,new,m['HB'] | m['HN']
    yield 1913,1915,'Guangdong (Long Jiguang)',gd
    chen = 'Guangdong army (Chen Jiongming)'
    yield 1918,1920,chen,m['FJ'] & s.box(116,23,118.4,25.25)
    yield 1920,1922,chen,gd
    yield 1923,1924,chen,gd & s.box(114,22.3,117.8,24.8)
    yield 1929,1935,'Guangdong (Chen Jitang)',gd
    yield 1916,1917,'Hunan (Tan Yankai)',m['HN']
    yield 1918,1919,'Hunan (Zhang Jingyao)',m['HN']
    yield 1920,1925,'Hunan (Zhao Hengti)',m['HN']
    yield 1926,1926,'Hunan (Tang Shengzhi)',m['HN']
    yield 1918,1919,'Sichuan (Xiong Kewu)',sc & s.box(101,30.1,108,34)
    yield 1920,1920,'Sichuan (Xiong Kewu)',sc
    yield 1921,1921,'Sichuan (Liu Xiang)',sc
    yield 1922,1922,'Sichuan (Liu Chengxun)',sc
    yield 1923,1923,'Sichuan (Yang Sen)',sc & s.box(105.55,28.8,110,32)
    yield 1924,1924,'Sichuan (Yang Sen)',sc & s.box(103.3,28.8,110,32)
    yield 1927,1948,'Xikang (Liu Wenhui)',xikang
    yield 1928,1932,'Sichuan (Yang Sen)',sc & outline((106.2,30.6),(106.75,29.95),
        (107.45,30.32),(107,31.3),(106.25,31.2))
    yield 1928,1932,'Sichuan (Tian Songyao)',sc & outline((104.5,33.8),(104.6,31.7),
        (105.9,30.9),(107.15,31.05),(108.2,32.8),(108.1,34.3))
    yield 1928,1932,'Sichuan (Deng Xihou)',sc & outline((101,34.5),(101,31.2),
        (103.6,30.7),(104.85,30.95),(105.35,32.25),(105.2,34.4))
    yield 1928,1932,'Sichuan (Liu Wenhui)',sc & s.box(101,26,105.5,31)
    yield 1928,1932,'Sichuan (Liu Xiang)',sc & s.box(105.45,26,111,32.45)
    yield 1933,1937,'Sichuan (Liu Xiang)',sc
    fengtian = 'Fengtian clique (Zhang Zuolin)'
    northeast = 'Northeastern Army (Zhang Xueliang)'
    zhili = 'Zhili clique (Cao Kun and Wu Peifu)'
    anhui = 'Anhui clique (Duan Qirui)'
    feng = 'Guominjun (Feng Yuxiang)'
    yan = 'Shanxi clique (Yan Xishan)'
    sun = 'Five Provinces (Sun Chuanfang)'
    yield 1916,1917,fengtian,m['LN'] - m['Re']
    yield 1918,1927,fengtian,m['NE']
    yield 1924,1927,fengtian,m['Re']
    yield 1928,1932,northeast,m['NE'] | m['Re']
    yield 1912,1936,yan,m['SX']
    yield 1937,1945,yan,m['SX'] & outline((110,34.5),(111.65,34.5),(111.45,36.45),
        (111,37.1),(110.2,37.25))
    yield 1946,1946,yan,m['SX']
    yield 1947,1948,yan,m['SX'] & s.box(111.87,37.1,113.3,38.3)
    yield 1928,1930,yan,m['Sui']
    yield 1931,1948,'Suiyuan (Fu Zuoyi)',m['Sui']
    yield 1928,1929,yan,m['HE'] | m['Cha']
    yield 1930,1932,northeast,m['HE']
    yield 1933,1935,'29th Army (Song Zheyuan)',m['Cha']
    yield 1935,1936,'29th Army (Song Zheyuan)',m['HE']
    yield 1925,1927,'Shandong (Zhang Zongchang)',sd
    yield 1929,1931,'Jiaodong (Liu Zhennian)',sd & outline(
        (119.6,37.9),(120.1,36.8),(121,36.45),(123.1,36.6),(123,38))
    yield 1930,1936,'Shandong (Han Fuju)',sd
    yield 1924,1925,feng,m['HE'] | m['Cha'] | m['Sui'] | m['HA'] | m['SN']
    yield 1925,1929,feng,m['GS'] | m['SN'] | m['NX']
    yield 1926,1927,feng,m['Sui']
    yield 1927,1929,feng,m['HA']
    yield 1926,1927,fengtian,m['HE'] | m['Cha']
    yield 1913,1921,'Fujian (Li Houji)',m['FJ']
    yield 1923,1925,sun,m['FJ']
    yield 1924,1926,sun,m['ZJ']
    yield 1925,1925,sun,m['JS'] | m['AH'] | m['JX']
    yield 1926,1926,sun,m['JS'] & s.box(117.6,30,123.5,33.5)
    yield 1919,1923,'Zhejiang (Lu Yongxiang)',m['ZJ']
    yield 1917,1919,anhui,m['ZJ'] | m['AH'] | sd | m['SN'] | m['Cha'] | m['Sui']
    yield 1920,1920,anhui,m['SN']
    # Keep the Beijing government visible separately from its military supporters.
    capital = m['BJ'] & s.box(115.95,39.6,116.85,40.25)
    yield 1917,1923,zhili,(m['HE'] - capital) | m['JS'] | m['HB'] | m['JX']
    yield 1920,1923,zhili,m['HA'] | m['AH'] | sd | m['Sui']
    yield 1921,1923,zhili,m['SN']
    yield 1924,1925,zhili,m['HB']
    yield 1926,1926,zhili,m['HA']


def substantial(geometry, minimum=.018):
    return polygons(s.union_all([g for g in s.get_parts(geometry) if g.area > minimum]))


def correct(atlas):
    m = province_masks()
    control = list(commands(m))
    base = atlas.get(ROC, 1929)
    # This edition places almost all of Fujian in Japan for 1920–23.
    fujian = substantial(atlas.get(JAPAN, 1920) & base & s.box(115,22,121,29), 1)
    atlas.edit(JAPAN,1920,1923,lambda g, _: g - fujian)
    # A 1930 alliance is not an additional layer of sovereign territory.
    # Retain its record slot for the Shanxi component in that year.
    coalition_id = next(i for i,p,g in atlas.rows if p['Name'] == COALITION)
    atlas.edit(COALITION,1930,1931,lambda *_: s.Polygon())
    # Keep the railway and treaty holdings separate from the mainland occupation.
    manchuria = substantial(atlas.get(JAPAN,1932) & base, 2)
    early = max(s.get_parts(manchuria - m['Re']),key=lambda part: part.area)
    occupied = early & outline((120.9,39),(122.2,41.5),(122,43.45),(124,45.45),
                               (123.3,47.6),(124.55,47.9),(125.6,45.1),(127,44.8),(127.8,42),(126,40))
    atlas.edit(JAPAN,1931,1931,lambda g, _: g | occupied)
    atlas.edit(JAPAN,1932,1932,lambda g, _: g - manchuria)
    atlas.edit(JAPAN,1933,1945,lambda g, _: g - manchuria)
    atlas.add(MANCHU,1932,1932,early,'Manchukuo','Q30623')
    atlas.add(MANCHU,1933,1944,manchuria,'Manchukuo','Q30623')
    # Reconcile discrepancies in the base before cutting the commands. Other
    # administrations, concessions and wartime fronts retain their own shapes.
    # Use the pre-invasion footprints for recovered mainland territory,
    # while preserving foreign leases outside the selected area.
    recovered = atlas.get(JAPAN,1945) & atlas.get(ROC,1946)
    atlas.edit(JAPAN,1945,1945,lambda g,_: g - recovered)
    # Retain the rest of the source front. Only bring forward the documented
    # northern railway corridor, Taiyuan and the lower Yangtze advance.
    north = outline((114.7,41.3),(115.5,39.5),(114.1,37.9),(114.7,36.1),
                    (117,36.35),(118.2,38.8),(120.15,40.3),(118.85,41.5))
    yangtze = outline((118.1,32.35),(118.7,31.4),(120.2,30.5),
                      (122.25,30.65),(122.4,32.1),(119.43,32.43))
    advance = (north | yangtze) & atlas.get(JAPAN,1938) & atlas.get(ROC,1937)
    taiyuan_front = outline((112.05,40.6),(113.9,40.4),(113.2,38.3),(112.95,37.68),
                             (112.31,37.59),(112.08,38.04),(112.5,39.15)) & m['SX']
    advance |= taiyuan_front
    atlas.edit(JAPAN,1937,1937,lambda g,_: g | advance)
    atlas.edit(JAPAN,1938,1938,lambda g,_: g | taiyuan_front)
    # Communist forces surrounded the Taiyuan garrison but did not enter until April 1949.
    taiyuan = outline((112.31,37.62),(112.66,37.55),(112.84,37.83),
                      (112.68,38.16),(112.39,38.03))
    cpc = 'Communist Party of China'
    atlas.edit(cpc,1947,1948,lambda g,_: g - taiyuan)
    slices = defaultdict(list)
    for y in range(1912,1949):
        parent = 'Empire of China' if y == 1916 else ROC
        domain = atlas.get(parent,y)
        if 1917 <= y <= 1928 or y in (1930,1931):
            domain |= base
        if 1933 <= y <= 1944:
            domain -= manchuria
        if y == 1937:
            domain -= advance
        if y == 1938:
            domain -= taiyuan_front
        if y == 1932:
            domain |= manchuria - early
        if y in (1946,1947):
            domain |= base & (m['Sui'] | m['Cha'])
        if 1938 <= y <= 1942:
            domain |= atlas.get(SHENG,y)
        if y == 1931:
            domain -= occupied
        if y in (1920,1921,1922,1923):
            domain |= fujian
        for p,g in atlas.original:
            if not p['FromYear'] <= y <= p['ToYear'] or p['Name'] in (parent,COALITION,SHENG):
                continue
            if not g.intersects(domain):
                continue
            other = s.set_precision(g,.00001)
            if p['Name'] == JAPAN:
                if 1920 <= y <= 1923:
                    other -= fujian
                if y == 1932:
                    other -= manchuria - early
            domain -= other
        if y == 1945:
            domain |= recovered
        if y in (1947,1948):
            domain |= taiyuan
        areas = defaultdict(list)
        for start,end,name,mask in control:
            if start <= y <= end:
                piece = substantial(domain & mask)
                if not piece.is_empty:
                    areas[name].append(piece)
                    domain -= piece
        # Fill tiny unassigned coastal fragments from the same geographic region.
        pieces = {n: polygons(s.union_all(gs)) for n,gs in areas.items()}
        remain = []
        for part in s.get_parts(domain):
            if part.area <= .08:
                neighbor = min(pieces,key=lambda n: pieces[n].distance(part))
                if pieces[neighbor].distance(part) < .22:
                    pieces[neighbor] |= part
                    continue
            remain.append(part)
        pieces[parent] = polygons(s.union_all(remain))
        for name,g in pieces.items():
            periods = slices[name]
            if periods and periods[-1][1]+1 == y and periods[-1][2].equals(g):
                periods[-1][1] = y
            else:
                periods.append([y,y,g])

    # Overwrite in place when possible so deep links to the republic survive.
    for name,ranges in slices.items():
        for lo,hi,g in ranges:
            if name in (ROC,'Empire of China'):
                atlas.edit(name,lo,hi,lambda *args:g)
            elif name == SHENG and 1938 <= lo and hi <= 1942:
                atlas.edit(name,lo,hi,lambda *args:g)
            else:
                if name == SHENG:
                    atlas.edit(name,lo,hi,lambda *args:g)
                    if lo < 1938:
                        atlas.add(name,lo,min(1937,hi),g)
                    if hi > 1942:
                        atlas.add(name,max(1943,lo),hi,g)
                else:
                    atlas.add(name,lo,hi,g)
    for j,(i,p,g) in enumerate(atlas.rows):
        if p['Name'] in slices and p['Name'] not in (ROC,'Empire of China'):
            if p['Name'].startswith('Shanxi clique') and p['FromYear'] <= 1930 <= p['ToYear']:
                i = coalition_id
            atlas.rows[j] = i,dict(p,MemberOf=ROC,region='warlord',reference=NOTES),g

    # Use a late-1949 mainland snapshot. Hainan and the Xichang area were
    # still held by Nationalist forces until 1950.
    prc = "People's Republic of China"
    domestic = atlas.get(ROC,1949) | atlas.get(cpc,1949) | atlas.get('East Turkestan Republic',1949)
    holdouts = outline((100.5,26.5),(101.8,26.4),(102.9,27.15),(102.74,28.5),
                       (102.24,29.25),(101.18,29.18),(100.5,28.3))
    mainland = (domestic & atlas.get(prc,1950)) - holdouts
    atlas.edit(ROC,1949,1949,lambda g,_: g - mainland)
    atlas.edit('East Turkestan Republic',1949,1949,lambda *_:s.Polygon())
    for j,(i,p,g) in enumerate(atlas.rows):
        if p['Name'] == cpc and p['FromYear'] == 1949:
            atlas.rows[j] = i,dict(p,Name=prc,Wikidata='Q148',Wikipedia='China'),polygons(mainland)
