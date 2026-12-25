"""Offline Chicago City 1 encoder (Python 3.13). Adapted from Chennai's MIT writer."""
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
              source='https://download.geofabrik.de/north-america/us/illinois/illinois-261224.osm.pbf',
              sha256='237f11a3d8c26e4cfffaf3cff3ce11465e0c2f8f8c5f0f6065a1c3ca8c5b4d51',
              timestamp='2026-12-24T21:21:14Z', frame='chicago-streets-v1', origin=[-87.63, 41.88],
              axes='east,south', units='cm', east=83000, south=111080)
KINDS = ('motorway motorway_link trunk trunk_link primary primary_link secondary secondary_link '
         'tertiary tertiary_link residential unclassified living_street road service busway track '
         'pedestrian cycleway footway path steps bridleway raceway').split()
# Only selected way identities need distinct SGC2 forms. Other buildings keep
# their dimensions, materials and uses without carrying identifiers per draw.
LANDMARKS = {
    380868216, 31064573, 64594680, 464802811, 150407241, 1177923716, 284822929,
    126978545, 686996484, 151989533, 124873919, 130147025, 28951633, 64388609,
    64388666, 127107034, 124865488, 147350208, 95486962, 64627674, 846476842,
    24825537, 24825591, 126945440, 126945441, 150408224, 210671717, 509026425,
    751165455, 751165456, 751165457, 28293211, 64391028, 116017092, 124865485,
    64888389, 64596068, 64391487, 64398410, 73706154, 203442440, 136662656,
    137127809, 144710192, 230613007, 839664090, 752899914, 752904676, 752904679,
    31064552, 143756601, 95486960, 143830547, 205221993, 24826230, 509032412,
    330879260, 144846547, 147399564, 124873924, 124865458, 73671128, 159959827,
}


def encode(value):
    return json.dumps(value, separators=(',', ':'), ensure_ascii=False).encode()


def database(magic, meta, *buffers):
    header = encode({**NOTICE, **meta})
    header += b' ' * (-len(header) % 4)
    return b''.join([pack('<4sI', magic, len(header)), header, *buffers])


def value(text, scale=1, limit=255):
    try:
        return max(0, min(limit, round(float(text.removesuffix(' m')) * scale)))
    except (ValueError, OverflowError):
        return 0


def number(tags, key, scale=1, limit=255):
    return value(tags.get(key, ''), scale, limit)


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
        speed = t.get('maxspeed', '')
        kph = value(speed[:-4], 1.609344) if speed.endswith(' mph') else value(speed)
        ways.extend(pack('<IIHHHBBbBBB', uid, len(refs)//4, len(run), version, names.setdefault(name, len(names)),
                         KINDS.index(kind), flags, grade, lanes, kph, number(t, 'width', 10)))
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


def context(rings, trees, parts):
    index, vertices, plants = bytearray(), bytearray(), bytearray()
    forms, seen = {(): 0}, set()
    counts = Counter()
    towers = []
    # Relation-owned Wrigley and Aqua walls also have authored upper floors.
    modeled = LANDMARKS | {-17460539, -15937049}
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
            height = number(t, 'height', 10, 5000) or number(t, 'building:levels', 32, 5000)
            counts['heights'] += bool(height)
            for part, ring, high, low in parts.get((uid, *points[0]), []):
                if uid not in modeled and high > max(150, height+30):
                    towers.append(dict(id=abs(part), parent=len(index)//12, points=ring, height=high, levels=0, low=low))
        code = ('land', 'water', 'park', 'wall').index(kind)
        index.extend(pack('<IHBBHH', len(vertices)//8, len(points), code, levels,
                          forms.setdefault(tuple(form.items()), len(forms)), height))
        for p in points:
            vertices.extend(pack('<ii', *p))
        counts[kind] += 1
    for uid, (x, z), t in trees:
        plants.extend(pack('<iiQBH', x, z, uid, 0, number(t, 'height', 10, 600)))
    print(counts, len(trees), 'trees;', len(towers), 'tower parts')
    return database(b'SGC2', dict(features=len(index)//12, points=len(vertices)//8, trees=len(trees),
                                  forms=[dict(s) for s in forms], towers=towers), index, vertices, plants)


def relief(rings):
    # Design datum above the lake, not a DEM. Scan the actual shore including
    # harbor walls and Navy Pier; offshore samples sink the distant land pass.
    west, north, pitch, columns, rows = -6200, -11200, 20, 641, 1201
    data = bytearray(pack('<4siiIII', b'SFE1', west, north, pitch, columns, rows))
    edges = []
    for kind, _, ps, _ in rings:
        if kind == 'land':
            edges.extend((a, b) for a, b in zip(ps, ps[1:]+ps[:1]) if a[1] != b[1])
    for z in range(north, north + pitch*rows, pitch):
        banks = sorted((x + (z*100-y)*(u-x)/(v-y))/100 for (x, y), (u, v) in edges
                       if min(y,v) <= z*100 < max(y,v))
        if len(banks) % 2:
            raise ValueError('Incomplete lakeshore')
        spans = list(zip(banks[::2], banks[1::2]))
        for x in range(west, west + pitch*columns, pitch):
            grade = 0
            for l, r in spans:
                if l <= x <= r:
                    grade = min(22, 8 + min(x-l, r-x)*.28) + max(0, -x-1200)*.009
                    break
            data.extend(pack('<h', round(grade)))
    return bytes(data)


def compile_packs():
    parts, trees, roads, marks, rings = {}, [], [], {}, []
    with gzip.open(HERE/'map.jsonl.gz', 'rt', encoding='utf-8') as f:
        for row in f:
            kind, uid, *args = json.loads(row)
            if kind == 'mark':
                marks[uid] = marker(args[0])
            elif kind == 'tower':
                parts.setdefault((uid, *args[0]), []).append(args[1:])
            elif kind == 'tree':
                trees.append((uid, *args))
            elif kind == 'road':
                roads.append((uid, *args))
            else:
                rings.append((kind, uid, *args))
    street, details = transport(roads, marks)
    return dict(roads=street, detail=details, context=context(rings, trees, parts), relief=relief(rings))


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
