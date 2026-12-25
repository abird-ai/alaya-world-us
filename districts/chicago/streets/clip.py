"""Prepare the compact Chicago authoring database from extract.py rows (ODbL)."""
import gzip
import json
from pathlib import Path
import sys

import shapely as geo

# Centimetres; leave an apron outside the address window.
WEST, NORTH, EAST, SOUTH = -495000, -1010000, 580000, 1180000
CROP = geo.box(WEST-140000, NORTH-160000, EAST+100000, SOUTH+160000)
LAKE = -1205149
# Selected river crossings use one design grade, not separate decks.
# Half widths include sidewalks. Each pair is the axis from bank to bank.
# These are design clearances, not measured right-of-way widths.
DECKS = [
    ((-507, -858), (-458, -782), 11),  # Franklin / Orleans
    ((-333, -878), (-330, -787), 10),  # Wells
    ((-210, -878), (-208, -790), 13),  # LaSalle
    ((-87, -878), (-85, -787), 10),    # Clark
    ((37, -878), (39, -788), 13),      # Dearborn
    ((162, -881), (165, -794), 16),    # State
    ((244, -920), (282, -836), 13),    # Wabash
    ((475, -1037), (457, -929), 14),   # Michigan
    ((785, -1001), (775, -906), 17),   # Columbus
    ((-697, -495), (-625, -495), 10),  # Randolph
    ((-721, -212), (-642, -211), 11),  # Madison
    ((-721, -69), (-650, -69), 10),    # Monroe
    ((-712, 73), (-637, 74), 10),      # Adams
    ((-678, 214), (-606, 214), 10),    # Jackson
    ((-654, 354), (-575, 355), 11),    # Van Buren
]


def inside(x, z):
    return WEST < x < EAST and NORTH < z < SOUTH


def polygons(geometry):
    if geometry.is_empty:
        return
    if geometry.geom_type == 'Polygon':
        yield geometry
    elif hasattr(geometry, 'geoms'):
        for piece in geometry.geoms:
            yield from polygons(piece)


def exteriors(polygon):
    # SGC2 uses simple rings. Cut islands out of lagoons without filling
    # them. Internal cut edges stay in the water, never across a land mass.
    if not polygon.interiors:
        yield [[round(x), round(z)] for x, z in polygon.exterior.coords[:-1]]
        return
    left, top, right, bottom = polygon.bounds
    x = geo.Polygon(polygon.interiors[0]).representative_point().x
    for a, b in [(left, x), (x, right)]:
        for piece in polygons(polygon.intersection(geo.box(a, top, b, bottom))):
            yield from exteriors(piece)


def high_parts(source):
    # Upper volumes only. Keep their ground owner; no independent wall or
    # access at the base of an elevated tower, roof plant or spire.
    shapes, parts = [], []
    for line in source:
        if not line.startswith('["part",'):
            continue
        _, uid, points, tags = json.loads(line)
        try:
            height = float(tags.get('height', 0)) or 3.2 * float(tags.get('building:levels', 0))
            low = float(tags.get('min_height', 0))
        except ValueError:
            continue
        footprint = geo.Polygon(points)
        if height < 45 or not 0 <= low < height or footprint.area < 2000000 or len(points) > 96:
            continue
        shapes.append(footprint)
        parts.append([uid, points, round(height*10), round(low*10)])
    source.seek(0)
    return geo.STRtree(shapes), parts


def clip(source, emit):
    index, parts = high_parts(source)
    owners = {}
    decks = geo.union_all([geo.LineString([(100*x, 100*z) for x, z in (a, b)]).buffer(100*r, cap_style='flat')
                           for a, b, r in DECKS])
    trees, waters, riverside = [], [], []
    lake = None
    for line in source:
        kind, uid, *args = json.loads(line)
        if kind in ('tree', 'mark'):
            p, tags = args
            if inside(*p):
                if kind == 'tree':
                    trees.append((uid, p, tags))
                else:
                    emit(kind, uid, tags)
        elif kind == 'road':
            version, tags, nodes = args
            run = []
            for node in [*nodes, None]:
                if node and inside(*node[1:]):
                    if not run or node[1:] != run[-1][1:]:
                        run.append(node)
                    continue
                if len(run) > 1:
                    if tags.get('bridge') == 'movable' and tags.get('layer') != '-1':
                        axis = geo.LineString([p[1:] for p in run])
                        if decks.covers(axis.interpolate(.5, normalized=True)):
                            if tags.get('name') == 'North Lower Michigan Avenue':
                                run = []
                                continue
                            tags.pop('bridge')
                            tags.pop('layer', None)
                    if tags.get('name') == 'Chicago Riverwalk' and tags['highway'] == 'footway' and 'bridge' not in tags:
                        riverside.append(geo.LineString([p[1:] for p in run]).buffer(195, quad_segs=3))
                    emit(kind, uid, version, tags, run)
                run = []
        elif kind in ('park', 'wall'):
            points, tags = args
            if not inside(*points[0]) or tags.get('building') in ('demolished', 'gate'):
                continue
            # Raised railway platforms and the Chinatown arch are not solid
            # walls across the road; the latter has its own gateway contact.
            if tags.get('building') == 'train_station' and (tags.get('min_height') or tags.get('building:min_level')):
                continue
            if kind == 'park':
                tags = {}
            elif -200000 < points[0][0] < 180000 and -300000 < points[0][1] < 200000:
                wall = geo.Polygon(points)
                for i in index.query(wall, predicate='covers'):
                    owner = (wall.area, uid, points[0])
                    if i not in owners or owner < owners[i]:
                        owners[i] = owner
            tags.pop('name', None)
            emit(kind, uid, points, tags)
        elif kind == 'water':
            p, tags = args
            water = geo.Polygon(p, tags.get('holes', []))
            if uid == LAKE:
                lake = water
                for land in polygons(CROP.difference(lake)):
                    for ring in exteriors(land):
                        emit('land', uid, ring, {})
            else:
                waters.append((uid, water))
    if lake is None or not lake.contains(geo.Point(400000, 0)):
        raise ValueError('Incomplete Lake Michigan relation')
    for i in sorted(owners):
        _, parent, anchor = owners[i]
        emit('tower', parent, anchor, *parts[i])
    if not riverside:
        raise ValueError('Missing Chicago Riverwalk')
    walkway = geo.union_all(riverside)
    for uid, water in waters:
        surface = water.intersection(CROP).difference(decks).difference(walkway)
        for poly in polygons(geo.set_precision(surface, 1)):
            for points in exteriors(poly):
                if len(points) >= 3:
                    emit('water', uid, points, {})
    # Keep the core intact, thin the outer stands deterministically to fit
    # the tree budget. Mapped park polygons remain independent.
    def rank(tree):
        uid, (x, z), _ = tree
        return (not (-80000 < x < 170000 and -210000 < z < 170000), uid*2654435761 & 0xffffffff)
    for row in sorted(trees, key=rank)[:11900]:
        emit('tree', *row)


if __name__ == '__main__':
    source, dest = map(Path, sys.argv[1:])
    with source.open(encoding='utf-8') as rows, dest.open('xb') as out, gzip.GzipFile('', 'wb', fileobj=out, mtime=0) as db:
        def row(*fields):
            db.write((json.dumps(fields, ensure_ascii=False, separators=(',', ':')) + '\n').encode())
        clip(rows, row)
