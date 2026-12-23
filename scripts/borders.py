"""Build the static border index and chronological geometry packs. See docs/borders.md."""
from __future__ import annotations

from collections import Counter
import gzip
from hashlib import sha256
import json
from math import cos, radians
from pathlib import Path
import subprocess
from zipfile import ZipFile

import shapely
from pyproj import Transformer
import correct_china
import correct_world
import correct_khanates
import correct_america
import correct_unification
import correct_alexander
import correct_northeast
import correct_greece
import correct_expansion
import correct_warlords
import correct_africa
import correct_north_america
import correct_mesoamerica
import correct_south_america
import correct_arabia
import correct_south_arabia
from shapely.affinity import scale

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "public/data/borders"
ARCHIVE = ROOT / ".cache/borders/cliopatria.geojson.zip"
SOURCE = "https://raw.githubusercontent.com/Seshat-Global-History-Databank/cliopatria/v0.2.2/cliopatria.geojson.zip"
SHA = "20d8e38baf8ea958d149883bc9b8e10f72c703bfdc79cb655b4fe16534c2f003"
SCALE = 100_000
VERTICES_PER_PACK = 74_000


def records():
    if not ARCHIVE.exists():
        ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "--fail", "--location", "--retry", "3", SOURCE, "-o", ARCHIVE], check=True)
    if sha256(ARCHIVE.read_bytes()).hexdigest() != SHA:
        raise ValueError(f"Unexpected archive checksum. Check {ARCHIVE} against Cliopatria v0.2.2.")
    # This version writes one GeoJSON feature per line, so avoid loading the full 177 MB.
    counts = Counter()
    with ZipFile(ARCHIVE) as z, z.open("cliopatria.geojson") as f:
        for line in f:
            if b'"Feature"' not in line:
                continue
            record = json.loads(line.rstrip(b",\n\r"))
            p = record["properties"]
            counts[p["Type"], bool(p["Components"])] += 1
            if p["Type"] == "POLITY" and not p["Components"]:
                yield p, shapely.geometry.shape(record["geometry"])
    assert counts == {("POLITY", False): 11504, ("POLITY", True): 1365, ("RELATION", True): 377}


def label_point(geom):
    """Find a pole of inaccessibility on the largest island by approximate area."""
    def stretch(poly):
        return cos(radians(poly.centroid.y))

    largest = max(shapely.get_parts(geom), key=lambda p: p.area * stretch(p))
    ratio = stretch(largest)
    flat = scale(largest, xfact=ratio, origin=(0, 0))
    x1, y1, x2, y2 = flat.bounds
    tolerance = max(0.001, min(x2 - x1, y2 - y1) / 100)
    point = shapely.maximum_inscribed_circle(flat, tolerance=tolerance).coords[0]
    xy = round(point[0] / ratio, 5), round(point[1], 5)
    if not shapely.contains_xy(largest, *xy):
        xy = largest.representative_point().coords[0]
    assert shapely.contains_xy(largest, *xy)
    return xy


def encode(geom):
    # Preserve the original vertices and holes. Quantize coordinates only. This avoids
    # the gaps that arise when adjacent countries are simplified independently.
    # The raster follows straight lines in longitude/latitude. Bound the
    # spherical error when d3 interpolates long segments as great circles.
    # A single coast-to-coast arc would bow north of the 49th parallel.
    geom = geom.segmentize(.5)
    polys = []
    for polygon in shapely.get_parts(shapely.orient_polygons(geom, exterior_cw=True)):
        left, bottom, right, top = polygon.bounds
        assert -180 <= left < right <= 180 and -90 <= bottom < top <= 90
        assert right - left < 180  # Date line must already be split for flat textures.
        rings = []
        for ring in [polygon.exterior, *polygon.interiors]:
            x = y = 0
            deltas = []
            for lon, lat in ring.coords:
                nx, ny = round(lon * SCALE), round(lat * SCALE)
                deltas.extend((nx - x, ny - y))
                x, y = nx, ny
            rings.append(deltas)
        polys.append(rings)
    return polys


def collect():
    index, coordinates, sizes = [], [], []
    by_start = lambda item: (item[0]["FromYear"], item[0]["Name"])
    original = sorted(records(), key=by_start)
    corrected = correct_khanates.correct(correct_world.correct(correct_china.correct(original)))
    project = Transformer.from_crs(4326, 6933, always_xy=True)
    # Append additional date splits so public polity links keep their IDs.
    corrected, extra = correct_america.correct(sorted(corrected, key=by_start))
    reviewed = correct_unification.correct(corrected + extra)
    reviewed = correct_northeast.correct(correct_alexander.correct(reviewed))
    atlas = correct_expansion.Atlas(correct_expansion.correct(correct_greece.correct(reviewed)))
    correct_warlords.correct(atlas)
    correct_africa.correct(atlas)
    correct_north_america.correct(atlas)
    correct_mesoamerica.correct(atlas)
    correct_south_america.correct(atlas)
    correct_south_arabia.correct(atlas)
    correct_arabia.correct(atlas)
    for p, source in atlas.finish():
        assert source.is_valid and not source.is_empty
        # Keep every vertex except where grid rounding causes a self-intersection.
        geom = shapely.set_precision(source, 1 / SCALE, mode="pointwise")
        if not geom.is_valid:
            fixed = shapely.set_precision(source, 1 / SCALE, mode="valid_output")
            assert abs(fixed.area / geom.area - 1) < 1e-6
            geom = fixed
        assert geom.is_valid, (p["Name"], p["FromYear"], shapely.is_valid_reason(geom))
        lon, lat = label_point(geom)
        assert shapely.contains_xy(source, lon, lat)
        start, end = p["FromYear"], p["ToYear"] or -1
        assert -3400 <= start <= end <= 2024 and start and end
        index.append(dict(
            id=len(index), name=p["Name"], qid=p["Wikidata"], wiki=p["Wikipedia"],
            memberOf=p["MemberOf"].replace("(", "").replace(")", ""),
            area=round(shapely.transform(source, project.transform, interleaved=False).area / 1e6), lon=lon, lat=lat, **{"from": start, "to": end},
        ))
        if p.get('region'):
            index[-1].update(region=p['region'], reference=p['reference'])
        coordinates.append(encode(geom))
        sizes.append(sum(len(ring) // 2 for poly in coordinates[-1] for ring in poly))
    return index, coordinates, sizes


def partition(index, sizes):
    # Every pack is independent. Include long-lived records crossing the pack
    # boundary so any year takes just one network request beyond the index.
    starts = sorted({p["from"] for p in index})
    print("Snapshots",len(starts))
    assert len(starts) == 695 and len({p["name"] for p in index}) == 1822
    # An observation window may close without a successor. No new shapes
    # need loading on those dates. The surviving rows still share a pack.
    packs = []
    current = set()
    for year in starts:
        active = [p for p in index if p["from"] <= year <= p["to"]]
        assert active and len(active) == len({p["name"] for p in active})
        ids = {p["id"] for p in active}
        if current and sum(sizes[i] for i in (current | ids)) > VERTICES_PER_PACK:
            packs.append(sorted(current))
            current.clear()
        current.update(ids)
        for p in active:
            if p["from"] == year:
                p["chunk"] = len(packs)
        assert max(p["chunk"] for p in active) == len(packs)
    packs.append(sorted(current))
    return packs


def compress(name, data):
    # .bin extension prevents static servers from transparently decompressing .gz.
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    (DATA / f"{name}.bin").write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))
    return raw


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    index, coords, sizes = collect()
    packs = partition(index, sizes)
    for number, ids in enumerate(packs):
        compress(number, {i: coords[i] for i in ids})
    (DATA / "index.json").write_bytes(compress("index", index))
    print(f"{len(index)} records, {sum(sizes)} vertices, {len(packs)} packs")
    print("Largest pack (bytes)", max((DATA / f"{i}.bin").stat().st_size for i in range(len(packs))))


if __name__ == "__main__":
    main()
