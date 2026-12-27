"""Clip the Connecticut OpenStreetMap extract for the New London walk."""
import argparse
from collections import Counter
import gzip
from hashlib import file_digest
import json
from pathlib import Path
from world_streets import read

SOURCE = 'https://download.geofabrik.de/north-america/us/connecticut/connecticut-261225.osm.pbf'
SHA256 = '5073f3f0d0786499823ef3454d7b7ea4a2615404c6b30412bc745955832cce11'
GRID = dict(frame='new-london-streets-v1', projection='tangent', x=-72.1, z=41.35, east=83700, south=111070)


def inside(n):
    return n.location.valid() and -72.158 <= n.lon <= -72.044 and 41.28 <= n.lat <= 41.407


def xy(n):
    return round((n.lon+72.1)*8370000), round((41.35-n.lat)*11107000)


def coast(source):
    import osmium as osm
    ways = (osm.FileProcessor(source).with_locations('sparse_file_array')
            .with_filter(osm.filter.EntityFilter(osm.osm.WAY))
            .with_filter(osm.filter.TagFilter(('natural', 'coastline'))))
    for way in ways:
        if any(inside(n) for n in way.nodes):
            yield 'coast', way.id, [xy(n) for n in way.nodes]


def cover(source, path):
    """Only parking finishes and woodland identifiers needed by the art layer."""
    import osmium as osm
    from shapely import Polygon
    lots, woods, clearings = [], [], []

    def outline(p):
        return [int(c) for q in p.simplify(55).exterior.coords[:-1] for c in q]

    # Use the same assembled outer rings as SGC2, including relations.
    areas = (osm.FileProcessor(source).with_locations('sparse_file_array').with_areas()
             .with_filter(osm.filter.EntityFilter(osm.osm.AREA))
             .with_filter(osm.filter.KeyFilter('natural', 'landuse', 'amenity')))
    for area in areas:
        t = area.tags
        forest = t.get('natural') == 'wood' or t.get('landuse') == 'forest'
        parking = (t.get('amenity') == 'parking' and t.get('parking', 'surface') == 'surface'
                   and 'building' not in t and t.get('surface') not in ('grass', 'dirt', 'sand'))
        if not (forest or parking):
            continue
        for outer in area.outer_rings():
            if not inside(outer[0]):
                continue
            ring = Polygon([xy(n) for n in outer])
            x, z = ring.centroid.coords[0]
            if not (-285000 < x < 110000 and -490000 < z < 520000) or not ring.is_valid:
                continue
            if forest:
                woods.append([*xy(outer[0]), *xy(outer[1])])
                for inner in area.inner_rings(outer):
                    clearings.append(outline(Polygon([xy(n) for n in inner])))
            elif ring.area > 1000000 and not any(area.inner_rings(outer)):
                lots.append(outline(ring))
    data = dict(credit='© OpenStreetMap contributors, ODbL 1.0, Connecticut 2026-12-25',
                frame=GRID['frame'], units='cm', parking=lots, woodlandStarts=woods, clearings=clearings)
    with path.open('x', encoding='utf-8') as f:
        print(json.dumps(data, ensure_ascii=False, separators=(',', ':')), file=f)
    print(len(lots), 'parking finishes;', len(woods), 'woodland way starts')


def extract(source, dest, surfaces=None):
    with source.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != SHA256:
            raise ValueError('Expected Connecticut 2026-12-25')
    counts = Counter()
    with dest.open('xb') as out, gzip.GzipFile('', 'wb', compresslevel=3, fileobj=out, mtime=0) as db:
        for row in read(source, inside, xy):
            counts[row[0]] += 1
            db.write((json.dumps(row, ensure_ascii=False, separators=(',', ':')) + '\n').encode())
        for row in coast(source):
            counts[row[0]] += 1
            db.write((json.dumps(row, separators=(',', ':')) + '\n').encode())
    print(counts)
    if surfaces:
        cover(source, surfaces)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'dest'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--surfaces', type=Path)
    extract(**vars(parser.parse_args()))
