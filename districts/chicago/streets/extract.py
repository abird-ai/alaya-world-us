"""Optional Chicago source refresh. Geofabrik Illinois → clipped working rows (ODbL).

Based on Ālaya World India's Chennai extractor. This pass includes geometry
for inspecting joins and siting drawings; only the selected clip ships.
"""
import hashlib
import json
from pathlib import Path
import sys

import osmium as osm

DIGEST = '237f11a3d8c26e4cfffaf3cff3ce11465e0c2f8f8c5f0f6065a1c3ca8c5b4d51'
ROAD = '''highway name name:en ref junction oneway lanes lanes:forward maxspeed width
          layer bridge tunnel footway access foot foot:conditional vehicle motor_vehicle
          motorcar turn:lanes turn:lanes:forward turn:lanes:backward surface lane_markings
          destination destination:ref'''.split()
WALL = '''name building height building:levels building:material building:colour roof:shape roof:colour
          building:part min_height building:min_level'''.split()


def within(n):
    return n.location.valid() and -87.70 <= n.lon <= -87.54 and 41.75 <= n.lat <= 41.98


def xy(n):
    return round((n.lon + 87.63) * 8300000), round((41.88 - n.lat) * 11108000)


def select(t, keys):
    return {k: t[k] for k in keys if k in t}


def extract(pbf, emit):
    # Keep constituent shore lines for inspection. The reviewed PBF also
    # resolves the complete lake polygon, including Chicago's harbor walls.
    lake = set()
    for r in osm.FileProcessor(pbf, osm.osm.RELATION).with_filter(osm.filter.IdFilter([1205149])):
        lake.update(m.ref for m in r.members if m.type == 'w')
    nodes = osm.FileProcessor(pbf, osm.osm.NODE).with_filter(osm.filter.KeyFilter(
        'highway', 'barrier', 'natural', 'crossing', 'tourism', 'historic', 'attraction', 'amenity'))
    for n in nodes:
        if not within(n):
            continue
        t = n.tags
        if t.get('natural') == 'tree':
            emit('tree', n.id, xy(n), select(t, ('height',)))
        flags = select(t, ('highway', 'barrier', 'crossing', 'crossing:markings'))
        if flags:
            emit('mark', n.id, xy(n), flags)
        if 'name' in t and ('tourism' in t or 'historic' in t or 'attraction' in t or t.get('amenity') == 'fountain'):
            emit('poi', n.id, xy(n), t['name'])

    objects = (osm.FileProcessor(pbf).with_locations('sparse_mem_array').with_areas()
               .with_filter(osm.filter.EntityFilter(osm.osm.WAY | osm.osm.AREA)))
    for obj in objects:
        t = obj.tags
        if obj.is_way():
            if obj.id in lake:
                if any(map(within, obj.nodes)):
                    emit('shore', obj.id, [xy(n) for n in obj.nodes])
                continue
            if 'highway' in t and t.get('area') != 'yes' and t.get('indoor') != 'yes':
                kind = 'road'
            elif t.get('railway') in ('subway', 'light_rail', 'rail'):
                kind = 'rail'
            elif t.get('man_made') in ('pier', 'breakwater'):
                kind = 'pier'
            else:
                continue
            run = []
            for n in obj.nodes:
                if within(n):
                    run.append([n.ref, *xy(n)])
                else:
                    if len(run) > 1:
                        emit(kind, obj.id, obj.version, select(t, ROAD + ['railway', 'man_made']), run)
                    run = []
            if len(run) > 1:
                emit(kind, obj.id, obj.version, select(t, ROAD + ['railway', 'man_made']), run)
            continue
        if t.get('natural') == 'water' or t.get('landuse') in ('reservoir', 'basin') or t.get('waterway') == 'riverbank':
            kind = 'water'
        elif t.get('natural') == 'wood' or t.get('landuse') in ('forest', 'grass') or t.get('leisure') in ('garden', 'park'):
            kind = 'park'
        elif t.get('building') not in (None, 'no', 'roof', 'construction', 'bridge', 'carport') and t.get('location') != 'underground':
            kind = 'wall'
        elif 'building:part' in t:
            kind = 'part'
        elif t.get('natural') == 'beach' or t.get('amenity') == 'fountain' or 'attraction' in t or 'tourism' in t:
            kind = 'site'
        else:
            continue
        for ring in obj.outer_rings():
            if not within(ring[0]) and not (kind in ('water', 'park') and any(map(within, ring))):
                continue
            uid = obj.orig_id() * (1 if obj.from_way() else -1)
            fields = select(t, WALL if kind in ('wall', 'part') else ('name', 'water', 'natural', 'leisure', 'attraction'))
            if kind == 'water':
                holes = [[xy(n) for n in hole][:-1] for hole in obj.inner_rings(ring)]
                if holes:
                    fields['holes'] = holes
            emit(kind, uid, [xy(n) for n in ring][:-1], fields)


if __name__ == '__main__':
    source, dest = map(Path, sys.argv[1:])
    with source.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != DIGEST:
            raise ValueError('Expected Illinois 2026-12-24')
    with dest.open('x', encoding='utf-8') as db:
        def row(*fields):
            db.write(json.dumps(fields, ensure_ascii=False, separators=(',', ':')) + '\n')
        extract(source, row)
