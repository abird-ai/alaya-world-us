"""Optional refresh of the NYC authoring inputs. See SOURCES.md for rights and versions."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import osmium as osm
from PIL import Image
import shapely as geo

PBF = '2d8dc18478c318922a77ad9185508117b2759dfb4a6989a406bfb7fd80adf16c'
DEM = ['063663abd5757830910483f23f7f88fa4dc36dc33f9f07dd43180c7c2952eeb6',
       '76c761bf69ddea7e48805139cc6bc139df1e65e41aa66f4de19c7bb124fa2050']
ROAD = '''highway name name:en ref junction oneway lanes lanes:forward maxspeed width
          layer bridge tunnel footway access foot foot:conditional vehicle motor_vehicle
          motorcar turn:lanes turn:lanes:forward turn:lanes:backward surface lane_markings
          destination destination:ref'''.split()
WALL = 'building height building:levels building:material building:colour roof:shape roof:colour'.split()
LON, LAT, EAST, SOUTH = -73.97, 40.79, 84400, 111050


def xy(n):
    return round((n.lon-LON)*EAST*100), round((LAT-n.lat)*SOUTH*100)


def nearby(n):
    return n.location.valid() and -74.027 < n.lon < -73.905 and 40.695 < n.lat < 40.883


def select(t, keys):
    return {k: t[k] for k in keys if k in t}


def shores(pbf):
    # Ignore administrative waters and adjacent islands. Include accessible
    # pier decks close to the shore, not the entire length of a bridge.
    piers = []
    areas = (osm.FileProcessor(pbf).with_locations().with_areas()
             .with_filter(osm.filter.EntityFilter(osm.osm.AREA))
             .with_filter(osm.filter.KeyFilter('place', 'man_made', 'leisure')))
    for a in areas:
        pier = a.tags.get('man_made') == 'pier' and a.tags.get('access') not in ('no', 'private', 'restricted')
        if not pier and a.id not in (7909331, 855637072):
            continue
        for ring in a.outer_rings():
            if not nearby(ring[0]):
                continue
            poly = geo.Polygon([xy(n) for n in ring])
            if a.id == 7909331 and len(ring) > 3000:
                island = poly
            elif a.id == 855637072:
                park = poly
            elif pier and poly.is_valid:
                piers.append(poly)
    assert island.is_valid and island.contains(park) and 53 < island.area/1e10 < 57
    return geo.union_all([island, *(p for p in piers if island.distance(p) < 3000)]), park


def grid(tiles, land):
    # Bilinear interpolation at 20 m grid nodes, relative to GeoTIFF pixel centres.
    Image.MAX_IMAGE_PIXELS = 10812**2
    xs, zs = np.arange(-4900, 5701, 20), np.arange(-10400, 10701, 20)[:, None]
    heights = np.zeros((len(zs), len(xs)))
    for tile, west in zip(tiles, (True, False)):
        with Image.open(tile) as image:
            dx, dy, _ = image.tag_v2[33550]
            lon, lat = image.tag_v2[33922][3:5]
            use = (LON + xs/EAST < -74) == west
            a, b = (LON + xs[use]/EAST-lon)/dx-.5, (lat-LAT+zs/SOUTH)/dy-.5
            i, j = a.astype(int), b.astype(int)
            patch = np.asarray(image.crop((i.min(), j.min(), i.max()+2, j.max()+2)))
            a -= i
            b -= j
            i -= i.min()
            j -= j.min()
            top = patch[j, i]*(1-a) + patch[j, i+1]*a
            bottom = patch[j+1, i]*(1-a) + patch[j+1, i+1]*a
            heights[:, use] = top*(1-b) + bottom*b
    # Suppress unsurveyed distant blocks across the rivers in the horizon pass.
    heights[~geo.intersects_xy(land.buffer(1600), xs*100, zs*100)] = 0
    assert np.isfinite(heights).all() and 75 < heights.max() < 100
    return np.rint(np.maximum(heights, 0)*10).astype('<i2').tobytes()


def water(uid, points, land, emit):
    # The client has one dry surface. Reserve a strip through the lake and
    # pond matching Bow and Gapstow's public footways; no under-deck access.
    shape = geo.Polygon(points)
    if not shape.is_valid:
        return
    shape = geo.intersection(shape, land, grid_size=1)
    for a, b, half in [((-16099, 156242), (-13790, 160043), 203),
                       ((-33330, 256729), (-31328, 255708), 255)]:
        cut = geo.LineString([a, b]).buffer(half, cap_style='square')
        if shape.intersects(cut):
            shape = geo.difference(shape, cut, grid_size=1)
    for p in geo.get_parts(shape):
        if p.area > 10000:
            emit('water', uid, [(round(x), round(y)) for x, y in list(p.exterior.coords)[:-1]], {})


def buildings(walls, parts, emit):
    # A raised volume still needs an exterior for ground contact. Associate
    # parts by containment, not name or centroid proximity to a tall site.
    polygons = [geo.Polygon(p) for uid, p, t in walls]
    index = geo.STRtree(polygons)
    groups = {}
    for uid, points, tags in parts:
        poly = geo.Polygon(points)
        if not poly.is_valid or poly.area < 200000:
            continue
        try:
            h = round(float(tags['height'].removesuffix(' m'))*10)
        except (ValueError, OverflowError):
            continue
        if not 30 <= h <= 5000:
            continue
        parents = [k for k in index.query(poly) if polygons[k].is_valid and polygons[k].buffer(15).covers(poly)]
        if parents:
            k = min(parents, key=lambda k: polygons[k].area)
            groups.setdefault(k, []).append((h, poly.area, uid, points))
    caps = []
    for k, group in groups.items():
        tags = walls[k][2]
        highest = max(group)[0]
        if 'height' not in tags:
            tags['partHeight'] = highest
        # Only a clearly mapped, broader low podium may host a tower.
        bases = [h for h, area, *_ in group if area >= polygons[k].area*.6]
        if bases and highest >= 600 and highest > min(bases)+80 and 'height' not in tags:
            for h, area, uid, points in sorted(group, reverse=True):
                if h > min(bases)+80 and area > polygons[k].area*.08 and len(points) <= 50:
                    caps.append((h, k, uid, points, min(bases)))
                    break
    for h, k, uid, points, base in sorted(caps, reverse=True)[:800]:
        walls[k][2]['tower'] = [uid, points, base, h]
    for row in walls:
        emit('wall', *row)


def extract(pbf, land, park, emit):
    for p in sorted(geo.get_parts(land), key=lambda p: -p.area):
        emit('land', -3954665, [(round(x), round(y)) for x, y in list(p.exterior.coords)[:-1]], {})
    extent = land.buffer(3500)
    geo.prepare(extent)
    geo.prepare(park)
    trees, marks = [], {}
    nodes = osm.FileProcessor(pbf, osm.osm.NODE).with_filter(osm.filter.KeyFilter('highway', 'barrier', 'natural', 'crossing'))
    for n in nodes:
        if not nearby(n) or not geo.intersects_xy(extent, *xy(n)):
            continue
        t = n.tags
        if t.get('natural') == 'tree':
            trees.append((n.id, xy(n), select(t, ('height', 'genus', 'species'))))
        flags = select(t, ('highway', 'barrier', 'crossing', 'crossing:markings'))
        if flags:
            marks[n.id] = flags
    # Favour mapped Central Park trees; scatter remaining slots across the island.
    trees.sort(key=lambda p: (not geo.intersects_xy(park, *p[1]), (p[0]*2654435761) % 2**32))
    print(len(trees), 'tree candidates;', sum(geo.intersects_xy(park, *p[1]) for p in trees), 'in park')
    for row in trees[:12000]:
        emit('tree', *row)

    walls, parts = [], []
    objects = (osm.FileProcessor(pbf).with_locations().with_areas()
               .with_filter(osm.filter.EntityFilter(osm.osm.WAY | osm.osm.AREA))
               .with_filter(osm.filter.KeyFilter('highway', 'natural', 'building', 'building:part', 'landuse', 'leisure')))
    for obj in objects:
        t = obj.tags
        if obj.is_way():
            if 'highway' not in t or t.get('area') == 'yes' or t.get('indoor') == 'yes' or t.get('location') == 'underground':
                continue
            run = []
            for n in obj.nodes:
                if nearby(n) and geo.intersects_xy(extent, *xy(n)):
                    run.append([n.ref, *xy(n)])
                    if n.ref in marks:
                        emit('mark', n.ref, marks.pop(n.ref))
                else:
                    if len(run) > 1:
                        emit('road', obj.id, obj.version, select(t, ROAD), run)
                    run = []
            if len(run) > 1:
                emit('road', obj.id, obj.version, select(t, ROAD), run)
            continue
        if t.get('location') == 'underground':
            continue
        if t.get('natural') == 'water' or t.get('landuse') in ('reservoir', 'basin'):
            kind = 'water'
        elif t.get('building') not in (None, 'no', 'roof', 'construction', 'bridge', 'carport'):
            kind = 'wall'
        elif t.get('building:part') not in (None, 'no') and 'height' in t:
            kind = 'part'
        elif t.get('natural') in ('wood', 'grassland', 'scrub') or t.get('landuse') in ('forest', 'grass', 'meadow') or t.get('leisure') in ('garden', 'park'):
            kind = 'park'
        else:
            continue
        for ring in obj.outer_rings():
            if not nearby(ring[0]) or not geo.intersects_xy(extent, *xy(ring[0])):
                continue
            uid = obj.orig_id() * (1 if obj.from_way() else -1)
            attrs = select(t, WALL if kind == 'wall' else ('height', 'min_height', 'building:levels') if kind == 'part' else ())
            points = [xy(n) for n in ring][:-1]
            if kind == 'wall':
                walls.append((uid, points, attrs))
            elif kind == 'part':
                parts.append((uid, points, attrs))
            elif kind == 'water':
                water(uid, points, land, emit)
            else:
                emit(kind, uid, points, attrs)
    buildings(walls, parts, emit)


if __name__ == '__main__':
    pbf, west, east, dest = map(Path, sys.argv[1:])
    for path, digest in zip((pbf, west, east), (PBF, *DEM)):
        with path.open('rb') as source:
            if hashlib.file_digest(source, 'sha256').hexdigest() != digest:
                raise ValueError(f'Unexpected source: {path}')
    land, park = shores(pbf)
    dest.mkdir(exist_ok=False)
    with (dest/'elevation.dm.gz').open('xb') as f, gzip.GzipFile('', 'wb', fileobj=f, mtime=0) as out:
        out.write(grid((west, east), land))
    with (dest/'map.jsonl.gz').open('xb') as f, gzip.GzipFile('', 'wb', fileobj=f, mtime=0) as out:
        def row(*fields):
            out.write((json.dumps(fields, ensure_ascii=False, separators=(',', ':')) + '\n').encode())
        extract(pbf, land, park, row)
