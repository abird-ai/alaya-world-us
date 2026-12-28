"""Assemble the New London shoreline and original public walks into a local US World."""
import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from world_streets import context, marker, transport
import shutil
from struct import pack

import extract

HERE = Path(__file__).parent
CITY = 'new-london'
GRID = dict(west=-5000, north=-6600, pitch=20, columns=501, rows=731)
TILE = '0a9c01e0eb93c8841f2a6d465a6ac42f5ae19d1c450f58f9c065bf0220015765'


def shores(lines, estuary):
    from shapely import LineString, Point, Polygon, box, get_parts
    from shapely.ops import polygonize, unary_union
    # Centimetres. Select the Sound by an offshore point rather than ring order.
    clip = box(-470000, -620000, 452000, 735000)
    edges = [LineString(line).intersection(clip) for line in lines]
    sound, = (p for p in polygonize(unary_union([clip.boundary, *edges])) if p.contains(Point(50000, 600000)))
    tidal = unary_union([sound, *[Polygon(p) for p in estuary]])
    land = clip.difference(tidal)
    if land.contains(Point(90000, -50000)) or not land.contains(Point(0, 0)):
        raise ValueError('Unresolved Thames shoreline')
    return [p for p in get_parts(land) if p.area > 30000]


def terrain(maps, land):
    import numpy as np
    from numpy.lib.stride_tricks import sliding_window_view
    from shapely import contains_xy, prepare, union_all
    data = (maps/'N41W073.hgt.gz').read_bytes()
    if sha256(data).hexdigest() != TILE:
        raise ValueError('Expected Mapzen Skadi N41W073')
    dem = np.frombuffer(gzip.decompress(data), dtype='>i2').reshape(3601, 3601)
    west, north, pitch, width, height = GRID.values()
    x = west + np.arange(width)*pitch
    z = north + np.arange(height)*pitch
    # Lower quartile suppresses rooftop and tree returns. Blend at street scale.
    u = np.rint((.9+x/83700)*3600).astype(int)
    v = np.rint((.65+z/111070)*3600).astype(int)
    samples = sliding_window_view(dem, (5, 5))[v[:, None]-2, u-2]
    y = np.quantile(samples, .25, axis=(2, 3))
    for _ in range(3):
        y = sliding_window_view(np.pad(y, 2, 'edge'), (5, 5)).mean(axis=(2, 3))
    # The fine land mesh owns the bank. Keep the coarser distant grid below
    # the sea except for one support cell outside a measured quay or beach.
    shore = union_all(land)
    def within(metres):
        shape = shore.buffer(metres*100, quad_segs=2)
        prepare(shape)
        return contains_xy(shape, x*100, z[:, None]*100)
    cover = within(29)
    y = np.clip(y, 1.5, 97)
    for inset, limit in [(155, 10), (90, 5.8), (45, 3.2), (20, 1.9)]:
        y = np.where(within(-inset), y, np.minimum(y, limit))
    y = np.where((z[:, None] > 4450) & (abs(x) < 380), 1.4, y)
    dm = np.rint(np.where(cover, y, -2.4)*10).astype('<i2')
    return pack('<4siiIII', b'SFE1', *GRID.values())+dm.tobytes()


def wall(uid, points, tags):
    # Sheds and low New England houses should not fall back to city towers.
    if 'height' in tags or 'building:levels' in tags:
        return
    area = abs(sum(x*v-z*u for (x, z), (u, v) in zip(points, points[1:]+points[:1])))/20000
    use = tags['building']
    if use in ('garage', 'garages', 'shed', 'hut') or area < 45:
        h = 3.1
    elif use in ('industrial', 'warehouse', 'hangar'):
        h = 8.5
    elif use in ('apartments', 'hotel', 'office', 'commercial') or (area > 255 and 0 < points[0][0] < 60000 and -85000 < points[0][1] < 0):
        h = 8.6+uid%3*2.7
    elif area < 92:
        h = 4.3
    else:
        h = 5.4+uid%5*.38
    tags['height'] = str(round(h, 2))


def geography(maps):
    notice = dict(credit='© OpenStreetMap contributors', license='https://opendatacommons.org/licenses/odbl/1-0/',
                  source=extract.SOURCE, sha256=extract.SHA256, timestamp='2026-12-25T21:21:35Z',
                  frame=extract.GRID['frame'], origin=[-72.1, 41.35], axes='east,south', units='cm', east=83700, south=111070)
    edges, estuary, rings, trees, roads, stops, marks = [], [], [], [], [], [], {}
    with gzip.open(maps/'map.jsonl.gz') as f:
        for line in f:
            kind, uid, *a = json.loads(line)
            if kind == 'coast':
                edges.append(a[0])
            elif kind == 'mark':
                marks[uid] = marker(a[0])
            elif kind == 'road':
                speed = a[1].get('maxspeed', '')
                if speed.endswith(' mph') and speed[:-4].isdigit():
                    a[1]['maxspeed'] = str(round(int(speed[:-4])*1.609344))
                roads.append((uid, *a))
            elif kind == 'tree':
                trees.append((uid, *a))
            elif kind == 'stop':
                point, t = a
                stops.append([uid, *point, t.get('ref', ''), t.get('name', ''), t.get('shelter') == 'yes'])
            elif kind == 'water' and uid in (-7919440, -19437990):
                estuary.append(a[0])  # Thames above the lift bridge and the mouth of Alewife Cove
            else:
                if kind == 'wall':
                    wall(uid, a[0], a[1])
                rings.append((kind, uid, a[0], a[1]))
    land = shores(edges, estuary)
    cover = [('land', 0, [(round(x), round(z)) for x, z in p.exterior.coords[:-1]], {}) for p in land]
    blocks = context(notice, cover+rings, trees)
    street, detail = transport(notice, roads, marks, stops)
    return dict(roads=street, detail=detail, context=blocks, relief=terrain(maps, land))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')


def write_deckhouses(root):
    library = Path('library/sound-ferries')
    # Load only the generator beside this study, never code from a CLI input.
    spec = spec_from_file_location('sound_ferries', HERE.resolve().parents[2]/library/'deckhouses.py')
    generator = module_from_spec(spec)
    spec.loader.exec_module(generator)
    models = generator.deckhouses()

    race = dict(x=564, y=0, z=-235, angle=1.963, range=370)
    mun = dict(x=620.7, y=0, z=-278.3, angle=1.375, range=370)
    mounts = {'race-far': race, 'race-aft': race, 'race-beam': race, 'race-forward': race,
              'race-stair': race, 'mun-far': mun, 'mun-near': mun}
    (root/library).mkdir(parents=True)
    details = {}
    for name, pose in mounts.items():
        model = library/(name+'.json')
        write(root/model, models[name])
        details[name] = dict(place='new-london-port-ferries', model=model.as_posix(), instances=[pose])
    return details


def prepare(us, maps, dest, places=None, reuse=False):
    packs = ({k: (maps/'inputs'/(k+'.bin')).read_bytes() for k in ('roads', 'detail', 'context', 'relief')}
             if reuse else geography(maps))
    refs = {k: dict(bytes=len(v), sha256=sha256(v).hexdigest()) for k, v in packs.items()}
    if reuse and refs != json.loads((maps/'source/districts/new-london/city.json').read_text())['packs']:
        raise ValueError('Expected an intact New London edition')
    guide = json.loads((places or HERE/'places.json').read_text())
    featured = [p['id'] for p in guide if p.pop('featured', False)]
    arrival = guide[0]['id']
    guide.insert(0, dict(id=CITY, name='New London', path='', entry=arrival, icon='landmark',
                         search=['Connecticut', 'New London CT'], aliases=['/ct/new-london']))
    dest.mkdir()
    source = dest/'source/districts/new-london'
    source.mkdir(parents=True)
    shutil.copyfile(us/'region.json', dest/'source/region.json')
    (dest/'inputs').mkdir()
    for k, v in packs.items():
        (dest/'inputs'/(k+'.bin')).write_bytes(v)
    spec = json.loads((HERE/'city.json').read_text())
    spec.update(grid=extract.GRID, packs=refs, arrival=arrival, highlights=featured, prominent=featured, featured=featured[:6])
    spec['visit']['arrivalCaption'] = arrival
    spec['art']['streetLife'] = json.loads(Path(__file__).with_name('street-life.json').read_text())
    spec['art']['gatherings'] = json.loads((HERE/'gatherings.json').read_text())
    spec['art']['depot'] = json.loads((HERE/'depot.json').read_text())
    details = write_deckhouses(dest/'source')
    library = Path('library/platform')
    (dest/'source'/library).mkdir()
    for name in ('platform-bench', 'platform-bin'):
        model = library/(name+'.json')
        shutil.copyfile(HERE.resolve().parents[2]/model, dest/'source'/model)
        details[name] = dict(place='new-london-port-union', model=model.as_posix())
    write(source/'details.json', details)
    shutil.copyfile(Path(__file__).with_name('railway.json'), source/'railway.json')
    spec['art']['railway'] = 'railway.json'
    grounds = json.loads((HERE/'grounds.json').read_text())
    grounds['survey'] = json.loads((HERE/'cover.json').read_text())
    write(source/'grounds.json', grounds)
    spec['art']['cover'] = 'grounds.json'
    write(source/'city.json', spec)
    write(source/'places.json', guide)
    shutil.copyfile(HERE/'horizon.json', source/'horizon.json')
    layout = json.loads((HERE/'layout.json').read_text())
    layout['elevation']['grid'] = GRID
    write(source/'layout.json', layout)
    print(len(guide), 'places;', refs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('us', 'maps', 'dest'):
        parser.add_argument(key, type=Path)
    parser.add_argument('places', type=Path, nargs='?')
    parser.add_argument('--reuse', action='store_true')
    prepare(**vars(parser.parse_args()))
