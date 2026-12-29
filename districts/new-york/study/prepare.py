"""Stage a private NYC Solo walk in a fresh directory. Never write the region.

prepare.py REGION MAPS DEST [PLACES]         # outer.jsonl.gz + USGS tiles
prepare.py --reuse REGION EDITION DEST [PLACES]  # reuse a previous edition's packs

Map data © OpenStreetMap contributors, ODbL 1.0. Elevation: USGS 3DEP.
See the regional districts/new-york/SOURCES.md for input rights and versions.
"""
import argparse
import gzip
from hashlib import file_digest, sha256
import json
from pathlib import Path
import runpy
import shutil
from struct import pack, unpack_from

GRID = dict(west=-13000, north=-12000, pitch=20, columns=1426, rows=1851)
FRAME = 'nyc/walk-v2'
DISTRICT = Path('districts/new-york')


def terrain(source, maps, rings):
    import numpy as np
    from PIL import Image
    import shapely as geo

    # Same pixel-centre samples, tile seam and 16 m shore margin as Manhattan.
    west, north, pitch, width, height = GRID.values()
    xs = west + pitch*np.arange(width)
    zs = north + pitch*np.arange(height)[:, None]
    lons = source['LON'] + xs/source['EAST']
    heights = np.zeros((height, width))
    for tile, digest, use in zip(('n41w075.tif', 'n41w074.tif'), source['DEM'], (lons < -74, lons >= -74)):
        path = maps/tile
        with path.open('rb') as f:
            if file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(f'Unexpected USGS tile: {path}')
        Image.MAX_IMAGE_PIXELS = 10812**2
        with Image.open(path) as image:
            dx, dy, _ = image.tag_v2[33550]
            lon, lat = image.tag_v2[33922][3:5]
            a = (lons[use]-lon)/dx-.5
            b = (lat-source['LAT']+zs/source['SOUTH'])/dy-.5
            i, j = a.astype(int), b.astype(int)
            patch = np.asarray(image.crop((i.min(), j.min(), i.max()+2, j.max()+2)))
            a -= i
            b -= j
            i -= i.min()
            j -= j.min()
            top = patch[j, i]*(1-a) + patch[j, i+1]*a
            bottom = patch[j+1, i]*(1-a) + patch[j+1, i+1]*a
            heights[:, use] = top*(1-b) + bottom*b
    land = geo.union_all([geo.Polygon(points) for kind, _, points, _ in rings if kind == 'land'])
    heights[~geo.intersects_xy(land.buffer(1600), xs*100, zs*100)] = 0
    if not np.isfinite(heights).all() or not 75 < heights.max() < 200:
        raise ValueError('Unexpected NYC elevations')
    samples = np.rint(np.maximum(heights, 0)*10).astype('<i2')
    return pack('<4siiIII', b'SFE1', *GRID.values()) + samples.tobytes()


def geography(streets, maps):
    compiler = runpy.run_path(str(streets/'compile.py'))
    marks, roads, rings, original, outer = {}, [], [], [], []
    # The original order owns packed way/node indices and directed art fits.
    for path, trees in [(streets/'map.jsonl.gz', original), (maps/'outer.jsonl.gz', outer)]:
        with gzip.open(path, 'rt', encoding='utf8') as stream:
            for row in stream:
                kind, uid, *args = json.loads(row)
                if kind == 'mark':
                    marks[uid] = compiler['marker'](args[0])
                elif kind == 'road':
                    roads.append((uid, *args))
                elif kind == 'tree':
                    trees.append((uid, *args))
                else:
                    rings.append((kind, uid, *args))
    street, detail = compiler['transport'](roads, marks)
    # Retain Central Park (first in the regional order) and all authored elms.
    # Share the 12,000 slots between the two deterministic mapped samples.
    elms = list(compiler['mall'](roads))
    trees = original[:6000] + outer[:6000-len(elms)] + elms
    del roads, marks
    context = compiler['context'](rings, trees)
    relief = terrain(runpy.run_path(str(streets/'extract.py')), maps, rings)
    return dict(roads=street, detail=detail, context=context, relief=relief)


def inventory(packs):
    def header(data):
        return json.loads(data[8:8+unpack_from('<I', data, 4)[0]])

    roads, context = header(packs['roads']), header(packs['context'])
    ways, features, trees = roads['ways'], context['features'], context['trees']
    if (ways > 300000 or features > 335000 or trees > 12000 or len(context['towers']) > 1000 or
            ways+features+trees > 900000 or any(len(data) > 32*1024**2 for data in packs.values())):
        raise ValueError('NYC study exceeds street reader limits')
    return {role: dict(bytes=len(data), sha256=sha256(data).hexdigest()) for role, data in packs.items()}


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf8')


def prepare(region, maps, dest, places=None, reuse=False):
    district = region/DISTRICT
    city, layout = read(district/'city.json'), read(district/'layout.json')
    if reuse:
        packs = {role: (maps/'inputs'/(role+'.bin')).read_bytes() for role in city['packs']}
    else:
        packs = geography(district/'streets', maps)
    refs = inventory(packs)
    if reuse:
        previous = maps/'source'/DISTRICT
        baseline = read(previous/'city.json')
        if (baseline['walkFrame'] != FRAME or baseline['grid'] != city['grid'] or
                baseline['packs'] != refs or read(previous/'layout.json')['elevation']['grid'] != GRID):
            raise ValueError('Expected an intact NYC study edition')
    city.update(walkFrame=FRAME, packs=refs,
                bounds=dict(south=40.566, north=40.891, west=-74.122, east=-73.79),
                chart=dict(x=1250, z=6500, width=28500, height=37000))
    layout['elevation']['grid'] = GRID
    guide = read(district/'places.json')
    if places:
        additional = read(places)
        if not isinstance(additional, list):
            raise ValueError('Expected an array of additional places')
        guide.extend(additional)
    terminals = {'nyc-whitehall', 'nyc-st-george'}.intersection(place['id'] for place in guide)
    if len(terminals) == 1:
        raise ValueError('Upper Bay requires both nyc-whitehall and nyc-st-george or neither')
    dest.mkdir()
    inputs, workspace = dest/'inputs', dest/'source'
    inputs.mkdir()
    for role, data in packs.items():
        (inputs/(role+'.bin')).write_bytes(data)
    source = workspace/DISTRICT
    source.mkdir(parents=True)
    shutil.copyfile(region/'region.json', workspace/'region.json')
    for path in district.glob('*.json'):
        if path.name not in ('layout.json', 'city.json', 'places.json'):
            shutil.copyfile(path, source/path.name)
    write(source/'layout.json', layout)
    city['art']['streetLife'] = json.loads(Path(__file__).with_name('street-life.json').read_text())
    shutil.copyfile(Path(__file__).with_name('greenway.json'), source/'greenway.json')
    city['art']['greenway'] = 'greenway.json'
    if terminals:
        shutil.copyfile(Path(__file__).with_name('upper-bay.json'), source/'upper-bay.json')
        city['art']['upperBay'] = 'upper-bay.json'
    # Last span at Gansevoort. Keep the short guide edition independent.
    if any(place['id'] == 'nyc-chelsea-high-line' for place in guide):
        model = Path('library/greenway/terminal-upright.json')
        (workspace/model.parent).mkdir(parents=True)
        shutil.copyfile(region/model, workspace/model)
        details = read(source/'details.json')
        mount = dict(x=-3230.792241061, y=11.76, z=5610.521046044, angle=.087612471, range=109)
        details['terminal-upright'] = dict(place='nyc-chelsea-high-line', model=model.as_posix(), instances=[mount])
        write(source/'details.json', details)
        city['areas']['manhattan'].append('art.details.terminal-upright')
    city['art']['gatherings'] = json.loads(Path(__file__).with_name('gatherings.json').read_text())
    write(source/'city.json', city)
    write(source/'places.json', guide)
    print(len(guide), 'places;', city['packs'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('region', type=Path)
    parser.add_argument('maps', type=Path, help='survey directory, or previous edition with --reuse')
    parser.add_argument('dest', type=Path)
    parser.add_argument('places', type=Path, nargs='?', help='additional places.json array')
    parser.add_argument('--reuse', action='store_true')
    prepare(**vars(parser.parse_args()))
