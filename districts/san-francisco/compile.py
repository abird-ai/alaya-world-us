"""San Francisco street packs. Adapted from Ālaya's MIT street writer."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import struct

import numpy as np
import osmium as osm
from PIL import Image
import shapely as geom

SOURCE = '1f8bceb78b5d9c0ef7c1ce9053f0b87a886675cd47041b2a83cb22974e3aedfd'
DEM = '73c9935d3b750c01f19b292760547b8c2db0a1c8beb3ee0aaea375425b713538'
ORIGIN = (-122.44, 37.77)
KINDS = ('motorway motorway_link trunk trunk_link primary primary_link secondary '
         'secondary_link tertiary tertiary_link residential unclassified living_street '
         'road residential_link service busway track pedestrian cycleway footway path steps bridleway raceway').split()
NOTICE = dict(credit='© OpenStreetMap contributors', license='https://opendatacommons.org/licenses/odbl/1-0/',
              source='https://download.bbbike.org/osm/bbbike/SanFrancisco/SanFrancisco.osm.pbf',
              sha256=SOURCE, timestamp='2026-12-12T00:00:00Z', boundary=111968,
              frame='sf-streets-v1', origin=ORIGIN, axes='east,south', units='cm')


def project(lon, lat):
    return round((lon - ORIGIN[0]) * 8810000), round((ORIGIN[1] - lat) * 11100000)


def boundary(pbf):
    # Close the mainland portion of the county against the extract's
    # offshore margins, not the remote Farallon Islands. Include bridge end.
    box = geom.box(-122.53, 37.70, -122.332, 37.837)
    ids = [164960228, 404822064, 211532183, 211541668, 211439308, 211439303,
           802431668, 770706077, 770932673, 720421139, 770806798, 211100070]
    edges = [geom.LineString([(n.lon, n.lat) for n in w.nodes])
             for w in osm.FileProcessor(pbf).with_locations().with_filter(osm.filter.IdFilter(ids))
             .with_filter(osm.filter.EntityFilter(osm.osm.WAY))]
    rings = geom.polygonize(geom.node(geom.MultiLineString([box.exterior, *edges])).geoms)
    city = next(s for s in rings.geoms if s.contains(geom.Point(*ORIGIN)))
    assert len(edges) == len(ids) and 37.708 < city.bounds[1] < 37.709 and city.area < .026
    region = city.union(geom.box(-122.482, 37.826, -122.477, 37.833))
    geom.prepare(region)
    print('extent', region.bounds, region.area)
    return region


def terrain(dem, dest):
    # Grid nodes in local metres. Bilinear sampling of the pixel centres.
    Image.MAX_IMAGE_PIXELS = 10812**2
    with Image.open(dem) as image:
        dx, dy, _ = image.tag_v2[33550]
        lon, lat = image.tag_v2[33922][3:5]
        west, north, step = -8000, -7600, 20
        xs = np.arange(west, 9801, step)
        zs = np.arange(north, 7201, step)
        u = (ORIGIN[0] + xs / 88100 - lon) / dx - .5
        v = (lat - ORIGIN[1] + zs[:, None] / 111000) / dy - .5
        x, y = u.astype(int), v.astype(int)
        a = np.asarray(image.crop((x.min(), y.min(), x.max()+2, y.max()+2)))
        u -= x
        v -= y
        x -= x.min()
        y -= y.min()
        low = a[y,x]*(1-u) + a[y,x+1]*u
        high = a[y+1,x]*(1-u) + a[y+1,x+1]*u
        h = low*(1-v) + high*v
        assert np.isfinite(h).all() and 275 < h.max() < 500
        print('grid', h.shape, 'max', h.max())
        data = struct.pack('<4siiIII', b'SFE1', west, north, step, len(xs), len(zs))
        part = dest/'relief.bin'
        part.write_bytes(data + np.rint(np.clip(h, 0, 500)*10).astype('<i2').tobytes())
        print(part.name, part.stat().st_size, sha256(part.read_bytes()).hexdigest())


def save(dest, magic, info, *parts):
    header = json.dumps(dict(NOTICE, **info), separators=(',', ':'), ensure_ascii=False).encode()
    header += b' ' * (-len(header) % 4)
    with dest.open('xb') as f:
        f.write(struct.pack('<4sI', magic, len(header)))
        f.write(header)
        for part in parts:
            f.write(part)
    print(dest.name, dest.stat().st_size, sha256(dest.read_bytes()).hexdigest(), flush=True)


def number(text, factor=1, maximum=255):
    try:
        return max(0, min(maximum, round(float(text.removesuffix(' m')) * factor)))
    except (ValueError, OverflowError):
        return 0


def active(tag):
    return tag not in (None, 'no', '0', 'false')


def markings(t, forward, reverse):
    # Keep lane order as seen by the driver. An unqualified turn:lanes
    # on a two-way road doesn't tell us which approach to paint.
    result = {}
    for direction, one in [('forward', forward), ('backward', reverse)]:
        turns = t.get('turn:lanes:' + direction, t.get('turn:lanes') if one else None)
        if turns:
            result[direction] = turns
    if t.get('lane_markings') == 'no':
        result['unlined'] = True
    if t.get('surface') in ('paving_stones', 'sett', 'concrete', 'wood', 'gravel', 'unpaved', 'dirt', 'sand'):
        result['surface'] = t['surface']
    if forward and t.get('destination'):
        result['destination'] = t['destination']
        if t.get('destination:ref'):
            result['route'] = t['destination:ref']
    return tuple(result.items())


def roads(pbf, country, dest):
    ids, names, marks = {}, {'': 0}, {}
    nodes, ways, refs = bytearray(), bytearray(), bytearray()
    classes, omitted, lengths, counts = Counter(), Counter(), Counter(), Counter()
    styles, crossings, stops, paint = {}, {}, [], bytearray()
    for n in osm.FileProcessor(pbf, osm.osm.NODE).with_filter(osm.filter.KeyFilter('highway', 'barrier')):
        hw, barrier = n.tags.get('highway'), n.tags.get('barrier')
        flags = (hw == 'traffic_signals' or n.tags.get('crossing') == 'traffic_signals') | (
            (hw == 'crossing') << 1) | (active(barrier) << 2)
        if flags:
            marks[n.id] = flags
        if hw == 'bus_stop':
            ref, name = n.tags.get('ref', ''), n.tags.get('name')
            if name and 0 < len(ref) <= 6 and ref.isdecimal() and geom.intersects_xy(country, n.lon, n.lat):
                stops.append([n.id, *project(n.lon, n.lat), ref, name, n.tags.get('shelter') == 'yes'])
        crossing, pattern = n.tags.get('crossing'), n.tags.get('crossing:markings')
        if crossing == 'no':
            crossings[n.id] = 64
        elif crossing in ('unmarked', 'informal') or pattern == 'no':
            crossings[n.id] = 8
        elif crossing == 'zebra' or pattern in ('zebra', 'zebra:piano'):
            crossings[n.id] = 16
        elif pattern in ('dots', 'dashes', 'lines'):
            crossings[n.id] = 32
        if barrier == 'kerb':
            crossings[n.id] = crossings.get(n.id, 0) | 128
    for w in osm.FileProcessor(pbf).with_locations().with_filter(osm.filter.EntityFilter(osm.osm.WAY)).with_filter(osm.filter.KeyFilter('highway')):
        t = dict(w.tags)
        kind = t['highway']
        # The city extract also includes partial foreign relation members.
        # Treat every missing node as a break, never a shortcut.
        points = [(n.ref, n.lon, n.lat) if n.location.valid() else (0, 0, 0) for n in w.nodes]
        inside = geom.intersects_xy(country, [p[1] for p in points], [p[2] for p in points])
        if not inside.any():
            counts['outside'] += 1
            continue
        if any(not p[0] for p in points):
            raise ValueError(f'Incomplete SF way {w.id}')
        if kind not in KINDS or active(t.get('area')) or active(t.get('indoor')):
            omitted['area' if active(t.get('area')) else 'indoor' if active(t.get('indoor')) else kind] += 1
            continue
        if not inside.all():
            counts['border'] += 1
        oneway = t.get('oneway')
        forward = oneway in ('yes', '1', 'true') or (oneway is None and
                  (kind == 'motorway' or t.get('junction') in ('roundabout', 'circular')))
        reverse = oneway == '-1'
        closed = t.get('access', 'yes') not in ('yes', 'public', 'permissive', 'designated')
        foot = t.get('foot', 'yes') not in ('yes', 'designated', 'permissive', 'official', 'allowed')
        motor = t.get('motorcar', t.get('motor_vehicle', t.get('vehicle', 'yes'))) not in ('yes', 'designated', 'permissive')
        bridge = active(t.get('bridge'))
        tunnel = active(t.get('tunnel')) and t['tunnel'] not in ('building_passage', 'covered')
        layer = t.get('layer', '0')
        grade = int(layer) if layer.lstrip('-').isdigit() else 0
        flags = sum(int(flag) << i for i, flag in enumerate((forward, reverse, closed, foot, motor,
                     bridge, tunnel, t.get('footway') == 'crossing')))
        name = t.get('name', t.get('ref', ''))
        lanes = number(t.get('lanes', ''), maximum=15) + 16 * number(t.get('lanes:forward', ''), maximum=15)
        width = number(t.get('width', ''), 10)
        speed = t.get('maxspeed', '')
        speed = number(speed[:-4], 1.609344) if speed.endswith(' mph') else number(speed)
        start, last = len(refs) // 4, None
        for i, (ref, lon, lat) in enumerate(points):
            if inside[i]:
                if ref not in ids:
                    x, z = project(lon, lat)
                    ids[ref] = len(ids)
                    nodes.extend(struct.pack('<iiIBB', x, z, ref & 0xffffffff, ref >> 32, marks.get(ref, 0)))
                idx = ids[ref]
                refs.extend(struct.pack('<I', idx))
                xy = struct.unpack_from('<ii', nodes, 14 * idx)
                if last:
                    lengths[kind] += ((xy[0]-last[0])**2 + (xy[1]-last[1])**2)**.5 / 100
                last = xy
            if not inside[i] or i == len(points)-1:
                end = len(refs) // 4
                if end-start >= 2:
                    ways.extend(struct.pack('<IIHHHBBbBBB', w.id, start, end-start, w.version,
                                names.setdefault(name, len(names)), KINDS.index(kind), flags,
                                grade, lanes, speed, width))
                    style = markings(t, forward, reverse)
                    paint.extend(struct.pack('<H', styles.setdefault(style, len(styles))))
                    classes[kind] += 1
                    counts['bridge'] += bridge
                    counts['tunnel'] += tunnel
                    counts['lanes'] += bool(lanes % 16)
                    counts['oneway'] += forward or reverse
                    counts['width'] += bool(width)
                else:
                    del refs[start*4:]
                start, last = len(refs) // 4, None
    print('ways', classes, 'omitted', omitted, 'inventory', counts)
    print('metres', {k: round(v, 2) for k,v in lengths.items()}, 'total', sum(lengths.values()))
    print('nodes', len(ids), 'refs', len(refs)//4, 'ways', len(ways)//20, 'names', len(names))
    save(dest/'roads.bin', b'SGR1', dict(names=list(names), kinds=KINDS, nodes=len(ids), ways=len(ways)//20,
         refs=len(refs)//4, metres=round(sum(lengths.values()))), ways, refs, nodes)
    patterns = bytes(crossings.get(node, 0) for node in ids)
    info = dict(roads=sha256((dest/'roads.bin').read_bytes()).hexdigest(), ways=len(ways)//20,
                nodes=len(ids), styles=[dict(s) for s in styles], stops=len(stops))
    print('styles', len(styles), 'crossings', Counter(patterns), 'bus stops', len(stops))
    save(dest/'detail.bin', b'SGD1', info, paint, patterns,
         json.dumps(stops, separators=(',', ':'), ensure_ascii=False).encode())


def building(tags, way):
    # Descriptive attributes only, not address, tenant or contact tags.
    result = {'use': tags['building']}
    for key, prop in [('building:material', 'material'), ('building:colour', 'colour'),
                      ('roof:shape', 'roof'), ('roof:colour', 'tile')]:
        if tags.get(key):
            result[prop] = tags[key]
    if way in (24222973, 28824850, 288371295, 431972186, 558731934, 579646390, 30675038,
               29902626, 28695389, 41692824, 32946942):
        result['way'] = way
    return tuple(result.items())


def towers(footprints, parts):
    # Select upper volumes, never a second ground footprint. Prefer the
    # smallest enclosing building where mapping includes a larger podium.
    spatial = geom.STRtree([part[0] for part in parts])
    selected = {}
    for index, points, base in footprints:
        ring = geom.Polygon(points)
        candidates = spatial.query(ring)
        if not len(candidates) or not ring.is_valid:
            continue
        for i in candidates:
            poly, data = parts[i]
            if data['height'] <= base + 30 or data['low'] > (base or 60):
                continue
            if i in selected and selected[i][0] <= ring.area:
                continue
            if ring.covers(poly):
                selected[i] = (ring.area, dict(data, parent=index))
    return [selected[i][1] for i in sorted(selected)]


def plants(pbf, country):
    trees, counts = bytearray(), Counter()
    for n in osm.FileProcessor(pbf).with_filter(osm.filter.EntityFilter(osm.osm.NODE)).with_filter(
            osm.filter.TagFilter(('natural', 'tree'))):
        if not geom.intersects_xy(country, n.lon, n.lat):
            continue
        t = n.tags
        genus = (t.get('genus') or t.get('species') or '').lower().split(' ')[0]
        palm = t.get('leaf_type') == 'palm' or genus in ('washingtonia', 'phoenix', 'palm')
        form = 1 if palm else 2 if genus in ('ficus', 'platanus') else 0
        height = number(t.get('height', ''), 10, 600)
        trees.extend(struct.pack('<iiQBH', *project(n.lon, n.lat), n.id, form, height))
        counts[form] += 1
    print('trees', counts)
    return trees


def context(pbf, country, dest):
    # Exterior massing for orientation only. No address/occupant data.
    index, vertices, counts = bytearray(), bytearray(), Counter()

    forms, footprints, parts = {(): 0}, [], []

    def add(kind, points, height=0, levels=0, form=()):
        if len(points) < 3:
            return
        if kind == 3:
            footprints.append((len(index)//12, points, height))
        index.extend(struct.pack('<IHBBHH', len(vertices)//8, len(points), kind, levels,
                                 forms.setdefault(form, len(forms)), height))
        for x, z in points:
            vertices.extend(struct.pack('<ii', x, z))
        counts[kind] += 1

    coast = []
    for w in osm.FileProcessor(pbf).with_locations().with_filter(osm.filter.EntityFilter(osm.osm.WAY)).with_filter(osm.filter.TagFilter(('natural', 'coastline'))):
        if all(n.location.valid() for n in w.nodes):
            coast.append(geom.LineString([(n.lon, n.lat) for n in w.nodes]))
    # A continental coastline does not close on itself. Join at the
    # boundary before polygonizing, excluding the connected ocean face. Piers join the land outline, not separate walls.
    shores = geom.polygonize(geom.node(geom.MultiLineString([country.exterior, *coast])).geoms)
    land = []
    for poly in shores.geoms:
        q = poly.representative_point()
        if country.contains(q) and not poly.contains(geom.Point(-122.522, 37.765)):
            land.append(poly)
    assert any(p.contains(geom.Point(*ORIGIN)) for p in land)
    assert not any(p.contains(geom.Point(-122.395, 37.815)) for p in land)
    for area in osm.FileProcessor(pbf).with_locations().with_areas().with_filter(
            osm.filter.EntityFilter(osm.osm.AREA)).with_filter(osm.filter.TagFilter(('man_made', 'pier'))):
        if area.tags.get('access') in ('no', 'private', 'restricted'):
            continue
        for ring in area.outer_rings():
            pier = geom.Polygon([(n.lon, n.lat) for n in ring])
            if pier.is_valid and country.contains(pier):
                land.append(pier)
    for island in geom.get_parts(geom.union_all(land)):
        add(0, [project(*p) for p in list(island.exterior.coords)[:-1]])

    for area in osm.FileProcessor(pbf).with_locations().with_areas().with_filter(
            osm.filter.EntityFilter(osm.osm.AREA)).with_filter(
                osm.filter.KeyFilter('building', 'building:part', 'natural', 'landuse', 'leisure')):
        tags = area.tags
        if active(tags.get('building:part')) and 'building' not in tags:
            high = number(tags.get('height', ''), 10, 4000)
            low = number(tags.get('min_height', ''), 10, 4000)
            if high >= 350 and low < high and tags.get('location') != 'underground':
                for ring in area.outer_rings():
                    points = [project(n.lon, n.lat) for n in ring][:-1]
                    polygon = geom.Polygon(points)
                    if polygon.is_valid:
                        parts.append((polygon, dict(id=area.id, points=points, height=high, low=low,
                                                   levels=number(tags.get('building:levels', '')))))
        if tags.get('natural') == 'water' or tags.get('landuse') in ('reservoir', 'basin'):
            kind = 1
        elif tags.get('natural') in ('wood', 'grassland', 'scrub') or tags.get('landuse') in ('forest', 'grass') or tags.get('leisure') in ('park', 'garden'):
            kind = 2
        elif tags.get('building') not in (None, 'no', 'roof', 'construction', 'bridge', 'carport') and tags.get('location') != 'underground':
            kind = 3
        else:
            continue
        height = number(tags.get('height', ''), 10, 4000) or number(tags.get('building:levels', ''), 31, 4000)
        for ring in area.outer_rings():
            if not geom.intersects_xy(country, ring[0].lon, ring[0].lat):
                continue
            points = [project(n.lon, n.lat) for n in ring][:-1]
            if kind == 3:
                add(kind, points, height, number(tags.get('building:levels', '')),
                    building(tags, area.orig_id() if area.from_way() else None))
            else:
                add(kind, points)
    raised = towers(footprints, parts)
    trees = plants(pbf, country)
    print('context', counts, 'forms', len(forms), 'towers', len(raised))
    info = dict(features=len(index)//12, points=len(vertices)//8, forms=[dict(s) for s in forms],
                towers=raised, trees=len(trees)//19)
    save(dest/'context.bin', b'SGC2', info, index, vertices, trees)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pbf', type=Path)
    parser.add_argument('dem', type=Path)
    parser.add_argument('dest', type=Path)
    args = parser.parse_args()
    if sha256(args.pbf.read_bytes()).hexdigest() != SOURCE or sha256(args.dem.read_bytes()).hexdigest() != DEM:
        raise ValueError('Expected reviewed SF extract and DEM')
    args.dest.mkdir(parents=True, exist_ok=False)
    region = boundary(args.pbf)
    terrain(args.dem, args.dest)
    roads(args.pbf, region, args.dest)
    context(args.pbf, region, args.dest)
