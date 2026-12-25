"""Offline Manhattan City 1 encoder, adapted from the MIT Chennai street writer."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from struct import pack
import sys

HERE = Path(__file__).parent
NOTICE = dict(credit='© OpenStreetMap contributors', license='https://opendatacommons.org/licenses/odbl/1-0/',
              source='https://download.bbbike.org/osm/bbbike/NewYork/NewYork.osm.pbf',
              sha256='2d8dc18478c318922a77ad9185508117b2759dfb4a6989a406bfb7fd80adf16c',
              timestamp='2026-12-19T00:00:00Z', frame='nyc-streets-v1', origin=[-73.97, 40.79],
              axes='east,south', units='cm', east=84400, south=111050)
KINDS = ('motorway motorway_link trunk trunk_link primary primary_link secondary secondary_link '
         'tertiary tertiary_link residential unclassified living_street road service busway track '
         'pedestrian cycleway footway path steps bridleway raceway').split()
# Only selected way identities need distinct SGC2 forms. Other buildings keep
# their dimensions, materials and uses without carrying identifiers per draw.
LANDMARKS = {278363023, 269293207, 269308884, 269247841, 170149134, 260283692,
             636639123, 261509934, 261499924, 261504062, 265875648, 34633854, 264768896,
             487519790, 713565776, 264656626, 265947358, 166839381, 1240347246,
             261504064, 42500770, 75363809, 86121621, 150520452, 266149373}
# Single-plane walks at the two cut water rings and the elm promenade.
WIDTHS = {306771373: 4.2, 113049812: 5.3, 1315433305: 11, 39992020: 8,
          426502666: 6, 426502662: 6, 426502677: 6, 234241519: 6,
          477374247: 10, 997143658: 15, 179679714: 3.2}


def encode(value):
    return json.dumps(value, separators=(',', ':'), ensure_ascii=False).encode()


def database(magic, meta, *buffers):
    header = encode({**NOTICE, **meta})
    header += b' ' * (-len(header) % 4)
    if len(header) > 512*1024:
        raise ValueError(f'Header exceeds 512 KiB: {magic} {len(header)}')
    return b''.join([pack('<4sI', magic, len(header)), header, *buffers])


def number(t, key, scale=1, limit=255):
    try:
        return max(0, min(limit, round(float(t.get(key, '').removesuffix(' m')) * scale)))
    except (ValueError, OverflowError):
        return 0


def active(value):
    return value not in (None, 'no', '0', 'false')


def marker(t):
    h, c, b, m = (t.get(k) for k in ('highway', 'crossing', 'barrier', 'crossing:markings'))
    bits = (h == 'traffic_signals' or c == 'traffic_signals') | ((h == 'crossing') << 1) | (active(b) << 2)
    paint = 64 if c == 'no' else 8 if c in ('unmarked', 'informal') or m == 'no' else (
        16 if c == 'zebra' or m in ('zebra', 'zebra:piano') else 32 if m in ('dots', 'dashes', 'lines') else 0)
    return bits, paint | ((b == 'kerb') << 7)


def transport(roads, marks):
    names, nodes, styles = {'': 0}, {}, {}
    ways, refs, points, paint, crossing = (bytearray() for _ in range(5))
    length, grants = 0, []
    for uid, version, t, run in roads:
        if uid in WIDTHS:
            t = {**t, 'width': str(WIDTHS[uid])}
            if uid in (306771373, 113049812):
                t.pop('bridge')
                t.pop('layer')
        kind = t['highway']
        if kind not in KINDS:
            continue
        oneway = t.get('oneway')
        forward = oneway in ('yes', 'true', '1') or (oneway is None and
                  (kind == 'motorway' or t.get('junction') in ('circular', 'roundabout')))
        reverse = oneway == '-1'
        closed = t.get('access', 'yes') not in ('yes', 'public', 'permissive', 'designated')
        foot = t.get('foot', 'yes') not in ('yes', 'designated', 'official', 'allowed', 'permissive')
        motor = t.get('motorcar', t.get('motor_vehicle', t.get('vehicle', 'yes'))) not in ('yes', 'designated', 'permissive')
        bridge = active(t.get('bridge'))
        tunnel = active(t.get('tunnel')) and t['tunnel'] not in ('building_passage', 'covered')
        layer = t.get('layer', '0')
        grade = int(layer) if layer.lstrip('-').isdigit() else 0
        if closed and not (foot or grade or bridge or tunnel) and 'foot' in t and 'foot:conditional' not in t:
            grants.append(len(ways) // 20)
        flags = sum(int(value) << bit for bit, value in enumerate((forward, reverse, closed, foot, motor,
                    bridge, tunnel, t.get('footway') == 'crossing')))
        name = t.get('name:en') or t.get('name') or t.get('ref', '')
        lanes = number(t, 'lanes', limit=15) + 16 * number(t, 'lanes:forward', limit=15)
        mph = t.get('maxspeed', '').endswith(' mph')
        speed = number({'v': t['maxspeed'][:-4]}, 'v', 1.609344) if mph else number(t, 'maxspeed')
        ways.extend(pack('<IIHHHBBbBBB', uid, len(refs)//4, len(run), version, names.setdefault(name, len(names)),
                         KINDS.index(kind), flags, grade, lanes, speed, number(t, 'width', 10)))
        for node, x, z in run:
            if node not in nodes:
                nodes[node] = len(nodes)
                bits, pattern = marks.get(node, (0, 0))
                points.extend(pack('<iiIBB', x, z, node & 0xffffffff, node >> 32, bits))
                crossing.append(pattern)
            refs.extend(pack('<I', nodes[node]))
        length += sum(dist(a[1:], b[1:]) for a, b in zip(run, run[1:]))
        style = {}
        for direction, one in [('forward', forward), ('backward', reverse)]:
            turns = t.get('turn:lanes:' + direction, t.get('turn:lanes') if one else None)
            if turns:
                style[direction] = turns
        if t.get('lane_markings') == 'no':
            style['unlined'] = True
        if t.get('surface') in ('paving_stones', 'sett', 'concrete', 'wood', 'gravel', 'unpaved', 'dirt', 'sand'):
            style['surface'] = t['surface']
        if forward and t.get('destination'):
            style['destination'] = t['destination']
            if t.get('destination:ref'):
                style['route'] = t['destination:ref']
        paint.extend(pack('<H', styles.setdefault(tuple(style.items()), len(styles))))
    totals = dict(ways=len(ways)//20, nodes=len(nodes))
    print(totals, len(names)-1, 'labels;', round(length/100), 'metres')
    street = database(b'SGR1', dict(**totals, refs=len(refs)//4, names=list(names), kinds=KINDS,
                                   metres=round(length/100)), ways, refs, points)
    details = database(b'SGD1', dict(**totals, roads=sha256(street).hexdigest(), publicFoot=grants,
                                    styles=[dict(s) for s in styles], stops=0), paint, crossing, b'[]')
    return street, details


def mall(roads):
    # Four authored rows on the measured walk. Zero is not an OSM node.
    run, = [run for uid, _, _, run in roads if uid == 1315433305]
    _, x, z = run[0]
    _, u, v = run[2]
    length = dist((u, v), (x, z))
    dx, dz = (u-x)/length, (v-z)/length
    for side in (-1640, -747, 747, 1640):
        for i in range(24):
            d = 560+i*1090+(280 if abs(side) > 1000 else 0)
            a, b = round(x+d*dx-side*dz), round(z+d*dz+side*dx)
            yield 0, (a, b), {'genus': 'Ulmus', 'height': str(15+i%4)}


def context(rings, trees):
    index, vertices, plants = bytearray(), bytearray(), bytearray()
    forms, seen, towers = {(): 0}, set(), []
    counts = Counter()
    for kind, uid, points, t in rings:
        if len(points) < 3:
            continue
        form, levels, height = {}, 0, 0
        if kind == 'wall':
            identity = frozenset(map(tuple, points))
            if identity in seen:
                continue
            seen.add(identity)
            form['use'] = t['building']
            if uid in LANDMARKS:
                form['way'] = uid
            for key, slot in [('building:material', 'material'), ('building:colour', 'colour'),
                              ('roof:shape', 'roof'), ('roof:colour', 'tile')]:
                if t.get(key):
                    form[slot] = t[key]
            levels = number(t, 'building:levels')
            height = number(t, 'height', 10, 5000)
            if height:
                counts['height'] += 1
            elif 'partHeight' in t:
                counts['part'] += 1
                height = t['partHeight']
                if 'tower' in t and uid not in LANDMARKS:
                    part, upper, height, high = t['tower']
                    towers.append(dict(parent=len(index)//12, id=part, points=upper, height=high, low=height, levels=0))
            elif levels:
                counts['levels'] += 1
                height = number(t, 'building:levels', 31, 5000)
        code = ('land', 'water', 'park', 'wall').index(kind)
        index.extend(pack('<IHBBHH', len(vertices)//8, len(points), code, levels,
                          forms.setdefault(tuple(form.items()), len(forms)), height))
        for p in points:
            vertices.extend(pack('<ii', *p))
        counts[kind] += 1
    for uid, (x, z), t in trees:
        genus = (t.get('genus') or t.get('species') or '').lower().split(' ')[0]
        # Unknown crowns: deterministic mixes of smaller upright trees and
        # spreading shade trees. Preserve mapped heights and the Mall rows.
        seed = uid * 2654435761 & 0xffffffff
        wide = genus in ('platanus', 'ulmus', 'quercus', 'tilia') or (not genus and seed >> 30 == 0)
        low = genus in ('prunus', 'malus', 'syringa', 'cercis', 'magnolia')
        estimate = (47 if low else 101 if wide else 68) + (seed >> 8) % (36 if low else 78)
        plants.extend(pack('<iiQBH', x, z, uid, 2 if wide else 0, number(t, 'height', 10, 600) or estimate))
    print(counts, len(trees), 'trees;', len(towers), 'upper volumes')
    return database(b'SGC2', dict(features=len(index)//12, points=len(vertices)//8, trees=len(trees),
                                  forms=[dict(s) for s in forms], towers=towers), index, vertices, plants)


def relief():
    samples = gzip.decompress((HERE/'elevation.dm.gz').read_bytes())
    if len(samples) != 531*1056*2:
        raise ValueError('Invalid Manhattan elevation grid')
    return pack('<4siiIII', b'SFE1', -4900, -10400, 20, 531, 1056) + samples


def compile_packs():
    trees, roads, marks, rings = [], [], {}, []
    with gzip.open(HERE/'map.jsonl.gz', 'rt', encoding='utf-8') as f:
        for row in f:
            kind, uid, *args = json.loads(row)
            if kind == 'mark':
                marks[uid] = marker(args[0])
            elif kind == 'tree':
                trees.append((uid, *args))
            elif kind == 'road':
                roads.append((uid, *args))
            else:
                rings.append((kind, uid, *args))
    street, details = transport(roads, marks)
    elms = list(mall(roads))
    return dict(roads=street, detail=details, context=context(rings, trees[:12000-len(elms)] + elms), relief=relief())


if __name__ == '__main__':
    dest = Path(sys.argv[1])
    packs = compile_packs()
    refs = {role: dict(bytes=len(body), sha256=sha256(body).hexdigest()) for role, body in packs.items()}
    print(json.dumps(refs, indent=2))
    if refs != json.loads((HERE.parent/'city.json').read_text())['packs']:
        raise ValueError('Selection changed: review geography and update city.json before use')
    dest.mkdir(parents=True, exist_ok=False)
    for role, body in packs.items():
        (dest/(role + '.bin')).write_bytes(body)
