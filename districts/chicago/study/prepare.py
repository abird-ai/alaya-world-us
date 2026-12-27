"""Prepare a local Chicago Solo selection without changing the regional input.

prepare.py REGION MAPS DEST [PLACES]         # MAPS contains outer.jsonl.gz
prepare.py --reuse REGION EDITION DEST [PLACES]   # previous edition's inputs
Map data © OpenStreetMap contributors, ODbL 1.0.
"""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import runpy
import shutil
from struct import pack, unpack_from

DISTRICT = Path('districts/chicago')
FRAME = 'chicago/walk-v2'
GRID = dict(west=-9500, north=-14300, pitch=20, columns=806, rows=1356)


def terrain(rings):
    # Continue the regional design datum from Lake Michigan, in decimetres.
    # The expanded cut keeps the old samples inland of the 50 m shore falloff.
    west, north, pitch, columns, rows = GRID.values()
    lines = [[] for _ in range(rows)]
    for kind, _, points, _ in rings:
        if kind != 'land':
            continue
        for (x, y), (u, v) in zip(points, points[1:]+points[:1]):
            lo = (min(y, v)-north*100+pitch*100-1)//(pitch*100)
            hi = (max(y, v)-north*100+pitch*100-1)//(pitch*100)
            for j in range(max(0, lo), min(rows, hi)):
                z = north+j*pitch
                lines[j].append((x + (z*100-y)*(u-x)/(v-y))/100)
    data = bytearray(pack('<4siiIII', b'SFE1', *GRID.values()))
    for banks in lines:
        if len(banks) % 2:
            raise ValueError('Incomplete Chicago shoreline')
        banks.sort()
        spans = list(zip(banks[::2], banks[1::2]))
        for x in range(west, west+columns*pitch, pitch):
            grade = 0
            for left, right in spans:
                if left <= x <= right:
                    grade = min(22, 8+min(x-left, right-x)*.28) + max(0, -x-1200)*.009
                    break
            data.extend(pack('<h', round(grade)))
    return bytes(data)


def geography(streets, maps):
    compiler = runpy.run_path(str(streets/'compile.py'))
    roads, marks, parts, rings, trees, outer = [], {}, {}, [], [], []
    for path, plants in [(streets/'map.jsonl.gz', trees), (maps/'outer.jsonl.gz', outer)]:
        with gzip.open(path, 'rt', encoding='utf8') as stream:
            for line in stream:
                kind, uid, *args = json.loads(line)
                if kind == 'mark':
                    marks[uid] = compiler['marker'](args[0])
                elif kind == 'road':
                    roads.append((uid, *args))
                elif kind == 'tower':
                    parts.setdefault((uid, *args[0]), []).append(args[1:])
                elif kind == 'tree':
                    plants.append((uid, *args))
                elif kind in ('wall', 'park') or plants is outer:
                    rings.append((kind, uid, *args))
    street, detail = compiler['transport'](roads, marks)
    del roads, marks
    # The regional ordering prioritises central planting. Share the
    # remaining outer tree slots with the new strips in the same survey.
    context = compiler['context'](rings, trees[:12000-len(outer)]+outer, parts)
    return dict(roads=street, detail=detail, context=context, relief=terrain(rings))


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf8')


def add_riverwalk(region, workspace, details, area):
    sites = read(workspace/DISTRICT/'stands.json')['sites']
    library = Path('library/riverwalk')
    (workspace/library).mkdir(parents=True)
    for stand, key, count in [('quay-seat', 'quay-slats', 12), ('wacker-lamp', 'wacker-finial', 10),
                              ('river-cafe', 'cafe-ribs', 5)]:
        # All 27 stands are on the 2.2 m promenade of this survey.
        instances = [dict(x=s['center']['x'], y=2.2, z=s['center']['z'], angle=s['angle'], range=104)
                     for s in sites if s['model'] == stand]
        if len(instances) != count:
            raise ValueError('Unexpected Chicago stands: '+stand)
        model = library/(key+'.json')
        if key == 'cafe-ribs':
            # Only run our own generator, never a program from the input workspace.
            generator = Path(__file__).resolve().parents[3]/library/'cafe_ribs.py'
            write(workspace/model, runpy.run_path(str(generator))['cafe_ribs']())
        else:
            shutil.copyfile(region/model, workspace/model)
        details[key] = dict(place='chicago-riverwalk', model=model.as_posix(), instances=instances)
        area.append('art.details.'+key)


def prepare(region, maps, dest, places=None, reuse=False):
    district = region/DISTRICT
    city, layout = read(district/'city.json'), read(district/'layout.json')
    if city['walkFrame'] != 'chicago/walk-v1' or city['grid']['frame'] != 'chicago-streets-v1':
        raise ValueError('Expected regional Chicago v1')
    if reuse:
        packs = {role: (maps/'inputs'/(role+'.bin')).read_bytes() for role in city['packs']}
    else:
        packs = geography(district/'streets', maps)
    refs = {role: dict(bytes=len(data), sha256=sha256(data).hexdigest()) for role, data in packs.items()}
    context = packs['context']
    header = json.loads(context[8:8+unpack_from('<I', context, 4)[0]])
    if header['features'] > 335000 or header['trees'] > 12000 or any(len(p) > 32*1024**2 for p in packs.values()):
        raise ValueError('Chicago survey exceeds reader limits')
    if reuse:
        prior = read(maps/'source'/DISTRICT/'city.json')
        if prior['walkFrame'] != FRAME or prior['grid'] != city['grid'] or prior['packs'] != refs:
            raise ValueError('Expected an intact Chicago study edition')
    city.update(walkFrame=FRAME, packs=refs, bounds=dict(south=41.777, north=41.996, west=-87.728, east=-87.565))
    city['chart'].update(x=-1200, z=-700, width=14100, height=25100)
    layout['elevation']['grid'] = GRID
    guide = read(district/'places.json')
    guide.extend(read(places or Path(__file__).with_name('places.json')))
    dest.mkdir()
    inputs, workspace = dest/'inputs', dest/'source'
    inputs.mkdir()
    for role, data in packs.items():
        (inputs/(role+'.bin')).write_bytes(data)
    source = workspace/DISTRICT
    source.mkdir(parents=True)
    shutil.copyfile(region/'region.json', workspace/'region.json')
    for path in district.glob('*.json'):
        if path.name not in ('layout.json', 'city.json', 'places.json', 'details.json'):
            shutil.copyfile(path, source/path.name)
    # Fitted steelwork takes over the old generic bridge and elevated
    # drawings. Leave the mounts, contacts, street and pedestrian data alone.
    details = read(district/'details.json')
    area = city['areas']['river-and-parks']
    for key, count in [('elevated', 32), ('rail-car', 9), ('bascule', 22), ('michigan-span', 4)]:
        if len(details.pop(key)['instances']) != count:
            raise ValueError('Unexpected Chicago display: '+key)
        area.remove('art.details.'+key)
    add_riverwalk(region, workspace, details, area)
    write(source/'details.json', details)
    write(source/'layout.json', layout)
    shutil.copyfile(Path(__file__).with_name('exposition.json'), source/'exposition.json')
    city['art']['exposition'] = 'exposition.json'
    city['art']['streetLife'] = json.loads(Path(__file__).with_name('street-life.json').read_text())
    city['art']['gatherings'] = json.loads(Path(__file__).with_name('gatherings.json').read_text())
    shutil.copyfile(Path(__file__).with_name('railway.json'), source/'railway.json')
    city['art']['railway'] = 'railway.json'
    write(source/'city.json', city)
    write(source/'places.json', guide)
    print(len(guide), 'places;', refs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for arg in ('region', 'maps', 'dest'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('places', type=Path, nargs='?')
    parser.add_argument('--reuse', action='store_true')
    prepare(**vars(parser.parse_args()))
