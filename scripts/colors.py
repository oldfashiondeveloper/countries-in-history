"""Assign one contrasting map color to each historical polity using baked boundaries.

Run with Python 3.10+, NumPy and Shapely 2.1+. This is an offline data build.
"""
import gzip
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as geo

ROOT = Path(__file__).resolve().parents[1]
BORDERS = ROOT / "public/data/borders"
OUT = ROOT / "src/colors.json"
# Include straits, small geometry gaps and enclaves. One degree of latitude is
# about 111 km. This is a visual proximity test, not a geodetic boundary claim.
GAP = 0.90


def decode(ring):
    deltas = np.asarray(ring, dtype=np.int64).reshape(-1, 2)
    return np.cumsum(deltas, axis=0) * 1e-5


def boundaries(rows):
    by_chunk = defaultdict(list)
    for i, row in enumerate(rows):
        by_chunk[row["chunk"]].append((i, row))
    pieces, owners = [], []
    for i, row in by_chunk.pop(-1, []):
        for shell, *holes in row['coordinates']:
            pieces.append(geo.Polygon(shell, holes))
            owners.append(i)
    for number, records in sorted(by_chunk.items()):
        # Later chunks can repeat an earlier polygon. Read only its own chunk.
        with gzip.open(BORDERS / f"{number}.bin") as fp:
            chunk = json.load(fp)
        for i, row in records:
            polygons = chunk[str(row["id"])]
            if not polygons:
                raise ValueError(f"Missing polygon for {row['name']} in {number}.bin")
            for polygon in polygons:
                shell, *holes = map(decode, polygon)
                pieces.append(geo.Polygon(shell, holes))
                owners.append(i)
    return np.asarray(pieces), np.asarray(owners)


def adjacent(rows, shapes, owners):
    """Return unique coexisting record pairs close enough to need contrast."""
    starts = np.array([r["from"] for r in rows])[owners]
    ends = np.array([r["to"] for r in rows])[owners]
    lo, bottom, hi, top = geo.bounds(shapes).T
    # Conservatively expand longitude according to latitude. Round poleward
    # to 5 degree bands so that distance tests share a projection in each band.
    bands = np.minimum(89.9, np.ceil((np.maximum(-bottom, top) + GAP) / 5) * 5)
    margin = np.minimum(360, GAP / np.cos(np.deg2rad(bands)))
    result = set()
    for year in np.unique(starts):
        active = np.flatnonzero((starts <= year) & (year <= ends))
        tree = geo.STRtree(shapes[active])
        arriving = np.flatnonzero(starts == year)
        # Every coexistence interval begins when the later of its two rows
        # appears. Query that row against all active polygons exactly then.
        for shift in (0, -360, 360):
            new = arriving
            if shift < 0:
                new = new[hi[new] + margin[new] >= 180]
            if shift > 0:
                new = new[lo[new] - margin[new] <= -180]
            if not len(new):
                continue
            windows = geo.box(lo[new] - margin[new] + shift, bottom[new] - GAP,
                              hi[new] + margin[new] + shift, top[new] + GAP)
            i, j = tree.query(windows)
            a, b = new[i], active[j]
            keep = (owners[a] != owners[b]) & ((starts[a] > starts[b]) | (a < b))
            a, b = a[keep], b[keep]
            common = np.minimum(bands[a], bands[b])
            for band in np.unique(common):
                x, y = a[common == band], b[common == band]
                scale = np.cos(np.deg2rad(band))
                # Apply the identical local metric to both sides of the gap.
                first = geo.transform(shapes[x], lambda p: (p + [shift, 0]) * [scale, 1])
                second = geo.transform(shapes[y], lambda p: p * [scale, 1])
                valid = geo.dwithin(first, second, GAP)
                result.update(zip(owners[x[valid]], owners[y[valid]]))
    return sorted((int(x), int(y)) for x, y in result)


def build_graph(rows, shapes, owners):
    names = sorted({r["name"] for r in rows})
    index = {name: i for i, name in enumerate(names)}
    neighbors = [set() for name in names]
    pairs = defaultdict(list)
    for a, b in adjacent(rows, shapes, owners):
        x, y = rows[a], rows[b]
        i, j = sorted((index[x["name"]], index[y["name"]]))
        if i == j:
            continue
        neighbors[i].add(j)
        neighbors[j].add(i)
        pairs[i, j].append((max(x["from"], y["from"]), min(x["to"], y["to"])))
    return names, neighbors, pairs


# Existing landmarks are soft preferences. The three dominant 1942 colors and
# the longstanding terracotta for Han are particularly useful reference points.
PREFERRED = {
    "Union of Soviet Socialist Republics": "#bd6958",
    "Republic of China": "#d5a14e",
    "Nazi Germany": "#8493ae",
    "Han Dynasty": "#c18061",
    "United States of America": "#60969a",
    "Northern New Spain": "#9b78c6",
    "Spanish Louisiana": "#f5b546",
    "French Louisiana": "#5597e0",
    "Empire of Japan": "#e6a7ba",
    "British Raj": "#669d81",
    "British Africa": "#87a285",
    "French Africa": "#347382",
    "Italian Africa": "#d7a45c",
    "Free French": "#bc8365",
    "Mongolian People's Republic": "#85a684",
    "Kingdom of Saudi Arabia": "#c79262",
    "Pahlavi Dynasty": "#9580ab",
    "Commonwealth of Australia": "#789c89",
    "Golden Horde": "#a18db4",
    "Yuan Dynasty": "#d6a855",
    "Qing Dynasty": "#dcaa55",
    "Russian Empire": "#7d9e89",
    "First French Empire": "#688eb2",
    "Ottoman Empire": "#c67858",
    "Mongol Empire": "#c88a5d",
    "Roman Empire": "#c0705a",
    "Ming Dynasty": "#bf6956",
    "Tang Dynasty": "#df9555",
    "Russian Federation": "#73a194",
    "People's Republic of China": "#8f4257",
    "Xianbei": "#469fb4",
}

# OKLab transforms for D65 sRGB.
LMS = np.array([[.4122214708, .5363325363, .0514459929],
                [.2119034982, .6806995451, .1073969566],
                [.0883024619, .2817188376, .6299787005]])
LAB = np.array([[.2104542553, .7936177850, -.0040720468],
                [1.9779984951, -2.4285922050, .4505937099],
                [.0259040371, .7827717662, -.8086757660]])


def oklab(hexes):
    srgb = np.array([list(bytes.fromhex(s[1:])) for s in hexes]) / 255
    linear = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055) ** 2.4)
    return np.cbrt(linear @ LMS.T) @ LAB.T


def palette():
    # Bound chroma and lightness to leave room for the renderer's terrain tint.
    candidates = []
    for light in [.545, .595, .645, .695, .745, .795, .486, .846]:
        for chroma in [.076, .098, .121, .143]:
            for h in np.deg2rad(np.arange(0, 360, 8)):
                candidates.append([light, chroma * np.cos(h), chroma * np.sin(h)])
    linear = (np.array(candidates) @ np.linalg.inv(LAB).T) ** 3 @ np.linalg.inv(LMS).T
    srgb = np.where(linear <= .0031308, 12.92 * linear,
                    1.055 * np.maximum(linear, 0) ** (1 / 2.4) - .055)
    rgb = np.rint(np.clip(srgb * 255, 61, 230)).astype(int)
    hexes = ["#%02x%02x%02x" % tuple(row) for row in rgb]
    return list(dict.fromkeys([*PREFERRED.values(), *hexes]))


TARGET = .133


def assign(names, neighbors, palette_hex, seed):
    lab = oklab(palette_hex)
    diff = lab[:, None] - lab[None, :]
    distances = np.linalg.norm(diff, axis=2)
    # Favor contrast that also survives a reduction of the red/green component.
    other = np.linalg.norm(diff[:, :, [0, 2]], axis=2)
    separation = np.minimum(distances, .65 * distances + .65 * other)
    rng = np.random.default_rng(seed)
    count = len(names)
    choices = np.full(count, -1, int)
    nearest = np.ones((count, len(lab)))
    degree = np.array(list(map(len, neighbors)))
    neighbor_ids = [np.asarray(sorted(n), dtype=int) for n in neighbors]
    preferences = {names.index(n): palette_hex.index(h) for n, h in PREFERRED.items() if n in names}
    fixed = {names.index(n) for n in list(PREFERRED)[:5] if n in names}
    # Prefer the middle of the tonal range when a map has few constraints.
    cost = .33 * np.abs(lab[:, 0] - .673) + .41 * np.abs(np.linalg.norm(lab[:, 1:], axis=1) - .086)
    # A few extra dark or light accents relieve genuinely crowded regions.
    cost += .14 * ((lab[:, 0] < .538) | (lab[:, 0] > .806))
    variation = rng.uniform(-.010, .010, nearest.shape)
    soft = variation - cost
    for node, c in preferences.items():
        soft[node] = -.78 * distances[c]
        soft[node, c] += .07

    def select(node, close):
        quality = np.minimum(close, .182) * .78 + np.minimum(close, .222) * .22
        floor = min(TARGET, close.max())
        return np.argmax(np.where(close >= floor, quality + soft[node], -np.inf))

    # DSATUR variant: prioritize the vertex with the fewest remaining colors
    # at target distance, rather than counting only identical colors.
    priority = degree + rng.random(count)
    for node in preferences:
        choices[node] = select(node, nearest[node])
        ids = neighbor_ids[node]
        nearest[ids] = np.minimum(nearest[ids], separation[choices[node]])
    saturation = (nearest < TARGET).sum(axis=1)
    for _ in range(count - len(preferences)):
        scores = np.where(choices < 0, saturation + priority * .47, -np.inf)
        node = int(np.argmax(scores))
        choices[node] = select(node, nearest[node])
        ids = neighbor_ids[node]
        nearest[ids] = np.minimum(nearest[ids], separation[choices[node]])
        saturation[ids] = (nearest[ids] < TARGET).sum(axis=1)

    # Reconsider early choices once their full neighborhood is known.
    for _ in range(8):
        changes = 0
        for node in rng.permutation(count):
            ids = neighbor_ids[node]
            if node in preferences or not len(ids):
                continue
            nearest_here = separation[choices[ids]].min(axis=0)
            c = select(node, nearest_here)
            if choices[node] != c:
                choices[node] = c
                changes += 1
        if not changes:
            break

    # Minimize aggregate shortfall on crowded subgraphs. This permits moving
    # a bottleneck away from one pair across several better separated pairs.
    edges = np.array([(i, j) for i in range(count) for j in neighbor_ids[i] if i < j])
    left, right = edges.T
    for threshold in (.135, .132, .128, .125):
        loss = np.maximum(threshold - distances, 0) ** 2
        loss += .10 * np.maximum(threshold - .010 - separation, 0) ** 2
        for _ in range(10):
            bad = edges[loss[choices[left], choices[right]] > 0]
            changes = 0
            for node in rng.permutation(np.unique(bad)):
                if node in fixed:
                    continue
                touching = choices[neighbor_ids[node]]
                penalty = loss[touching].sum(axis=0)
                old = choices[node]
                if penalty[old] <= penalty.min() + 1e-9:
                    continue
                candidates = np.where(penalty <= penalty.min() + 1e-9)[0]
                merit = soft[node, candidates] + separation[touching][:, candidates].min(axis=0)
                choices[node] = candidates[np.argmax(merit)]
                changes += 1
            if not changes:
                break
    return {n: palette_hex[choices[i]] for i, n in enumerate(names)}


def measure(names, pairs, colors):
    lab = oklab([colors[n] for n in names])
    left, right = np.array(list(pairs)).T
    return np.linalg.norm(lab[left] - lab[right], axis=1)


def audit(rows, names, pairs, colors, shapes, owners):
    """Cross-check the temporal graph with direct polygon queries by year."""
    indices = {n: i for i, n in enumerate(names)}
    owner_ids = np.array([indices[r["name"]] for r in rows])[owners]
    starts = np.array([r["from"] for r in rows])[owners]
    ends = np.array([r["to"] for r in rows])[owners]
    years = np.unique(starts)
    distances = measure(names, pairs, colors)
    edges = np.asarray(list(pairs))
    lookup = dict(zip(pairs, distances))
    if set(colors) != set(names):
        raise ValueError("Incomplete assignment")
    if min(distances) < .110:
        i, j = edges[np.argmin(distances)]
        raise ValueError(f"Low contrast: {names[i]} and {names[j]}")
    total = 0
    for year in years:
        selected = (starts <= year) & (year <= ends)
        subset = shapes[selected]
        # Independent brute snapshot check in raw coordinates. The graph's
        # latitude-aware and antimeridian checks can only add more neighbors.
        tree = geo.STRtree(subset)
        i, j = tree.query(subset, predicate="dwithin", distance=GAP)
        ids = owner_ids[selected]
        a, b = ids[i], ids[j]
        forward = a < b
        nearby = set(zip(a[forward], b[forward]))
        total += len(nearby)
        for pair in nearby:
            if pair not in pairs or not any(lo <= year <= hi for lo, hi in pairs[pair]):
                x, y = pair
                raise ValueError(f"Missed proximity in {year}: {names[x]} and {names[y]}")
    print(f"{len(years)} map start years, {total:,} snapshot contacts cross-checked")
    print(f"{len(names):,} names, {len(edges):,} unique edges, {len(set(colors.values()))} colors")
    print(f"OKLab minimum {min(distances):.4f}, median {np.median(distances):.4f}")
    print(f"Pairs below 0.110: {np.count_nonzero(distances < .110)}")

    def sample(year, first, second):
        if first not in indices or second not in indices:
            return
        pair = tuple(sorted([indices[first], indices[second]]))
        if any(start <= year <= end for start, end in pairs.get(pair, [])):
            print(f"{year} {first} {colors[first]} / {second} {colors[second]}: {lookup[pair]:.4f}")

    sample(63, "Han Dynasty", "Xianbei")
    sample(1942, "Union of Soviet Socialist Republics", "Nazi Germany")
    sample(1942, "Republic of China", "Empire of Japan")
    sample(2024, "French Fifth Republic", "Federated Republic of Germany")
    sample(2024, "Federated Republic of Germany", "Republic of Poland")
    sample(2024, "United Kingdom", "French Fifth Republic")
    sample(2024, "Kingdom of Belgium", "Netherlands")


def main():
    rows = sorted(json.loads((BORDERS / "index.json").read_text()), key=lambda x: x["id"])
    # Colonial areas need separate colors even when the parent is the same.
    claims = json.loads((BORDERS.parent / 'claims.json').read_text())
    rows.extend(row for row in claims if 'parties' not in row)
    shapes, owners = boundaries(rows)
    names, neighbors, pairs = build_graph(rows, shapes, owners)
    swatches = palette()
    print(len(swatches), 'candidate colors')
    best = None
    quality = -1
    # Alternate tie breaks are useful when a map revision adds crowded regions.
    for seed in range(1942, 1948):
        colors = assign(names, neighbors, swatches, seed)
        score = min(measure(names, pairs, colors))
        if score > quality:
            best, quality = colors, score
        if quality >= .120:
            break
    audit(rows, names, pairs, best, shapes, owners)
    assert best["Spanish Louisiana"] != best["Northern New Spain"]
    OUT.write_text(json.dumps(best, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
