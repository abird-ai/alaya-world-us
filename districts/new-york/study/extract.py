"""Outer NYC survey, © OpenStreetMap contributors, ODbL 1.0.

Use the BBBike input pinned in districts/new-york/SOURCES.md, pyosmium
4.3.1 and Shapely 2.1.2. Append the output with prepare.py, not by replacing
the regional Manhattan survey.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

import osmium as osm
import shapely as geo

# Street survey windows (west, north, east, south), nyc-streets-v1 metres.
# These cut street runs, never coastlines. Keep the intervening neighbourhoods.
WINDOWS = [
    (-3800, 8500, 2100, 14600),  # Brooklyn Heights to Prospect Park
    (-900, 6200, 2700, 10000),   # Williamsburg
    (200, 3200, 3700, 7300),     # Greenpoint and Long Island City
    (1700, -400, 6200, 4500),    # Astoria
    (5100, 2100, 14300, 6200),   # Jackson Heights to Flushing
    (10500, 1300, 14300, 3000),
    (2000, -10500, 9400, -2900),  # Bronx, Stadium to Botanical Garden
    (-12700, 14600, -7000, 18200),  # North Shore
    (-10500, 17800, -6500, 24500),  # Fort Wadsworth and South Beach
    (-11500, 21900, -9000, 24500),
]


def shores(pbf, xy):
    # Node the OSM shore against the *outside* of the elevation grid. In the
    # south-positive frame, OSM's land-left means clockwise land exteriors.
    frame = geo.box(-1300000, -1200000, 1550000, 2500000)
    ways = (osm.FileProcessor(pbf).with_locations()
            .with_filter(osm.filter.EntityFilter(osm.osm.WAY))
            .with_filter(osm.filter.TagFilter(('natural', 'coastline'))))
    lines = [geo.LineString([xy(n) for n in w.nodes]) for w in ways
             if w.nodes[0].location.valid() and w.nodes[-1].location.valid()]
    edges = geo.get_parts(geo.intersection(lines, frame))
    directed = {(a, b) for edge in edges for a, b in zip(edge.coords, edge.coords[1:])}
    network = geo.union_all([frame.exterior, *edges])
    faces, cuts, dangles, invalid = geo.polygonize_full(geo.get_parts(network))
    if not all(p.is_empty for p in (cuts, dangles, invalid)):
        raise ValueError('Incomplete NYC coastline')
    land = []
    for face in faces.geoms:
        ring = geo.orient_polygons(face, exterior_cw=True).exterior.coords
        sides = {(a, b) in directed for a, b in zip(ring, ring[1:])
                 if (a, b) in directed or (b, a) in directed}
        if len(sides) != 1:
            raise ValueError('Ambiguous coastline')
        if True in sides:
            land.append(face)
    # Manhattan and its piers are already supplied by the regional database.
    island, = [p for p in land if geo.contains_xy(p, 0, 0)]
    land.remove(island)
    areas = (osm.FileProcessor(pbf).with_locations().with_areas()
             .with_filter(osm.filter.EntityFilter(osm.osm.AREA))
             .with_filter(osm.filter.TagFilter(('man_made', 'pier'))))
    for area in areas:
        if area.tags.get('access') in ('no', 'private', 'restricted'):
            continue
        for ring in area.outer_rings():
            pier = geo.Polygon([xy(n) for n in ring])
            if pier.is_valid and frame.covers(pier) and island.distance(pier) >= 3000:
                land.append(pier)
    return geo.union_all(land, grid_size=1)


def extract(region, pbf, dest):
    # Use the regional feature policy, including part-to-wall associations,
    # split road runs, tag allowlists, tree order and water clipping.
    path = region/'districts/new-york/streets/extract.py'
    spec = importlib.util.spec_from_file_location('manhattan', path)
    source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    with pbf.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != source.PBF:
            raise ValueError('Expected NewYork.osm.pbf 2026-12-19')
    land = shores(pbf, source.xy)
    print('Outer shore:', len(land.geoms), 'rings', flush=True)

    def nearby(n):
        if not n.location.valid():
            return False
        x, z = (n.lon-source.LON)*source.EAST, (source.LAT-n.lat)*source.SOUTH
        return any(w <= x <= e and t <= z <= b for w, t, e, b in WINDOWS)

    # This private module instance uses the same 35 m coastal margin. The
    # empty priority park leaves Central Park to the original survey.
    source.nearby = nearby
    with dest.open('xb') as f, gzip.GzipFile('', 'wb', compresslevel=5, fileobj=f, mtime=0) as out:
        def emit(kind, uid, *args):
            # Composite coasts are not Manhattan relation 3954665.
            row = [kind, 0 if kind == 'land' else uid, *args]
            out.write((json.dumps(row, ensure_ascii=False, separators=(',', ':'))+'\n').encode())
        source.extract(pbf, land, geo.Polygon(), emit)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('region', type=Path, help='alaya-world-us source root')
    parser.add_argument('pbf', type=Path, help='NewYork.osm.pbf')
    parser.add_argument('dest', type=Path, help='unused path for outer.jsonl.gz')
    extract(**vars(parser.parse_args()))
