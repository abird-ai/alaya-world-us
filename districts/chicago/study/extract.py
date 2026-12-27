"""Extend the Chicago street survey to Logan Square and Andersonville.

Python 3, pyosmium and Shapely. Use the regional Illinois 2026-12-24 input.
© OpenStreetMap contributors, ODbL 1.0. See districts/chicago/SOURCES.md.
"""
import gzip
from hashlib import file_digest
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
from tempfile import TemporaryFile

import shapely as geo


def module(path):
    spec = spec_from_file_location(path.stem, path)
    entry = module_from_spec(spec)
    spec.loader.exec_module(entry)
    return entry


def within(node):
    return node.location.valid() and -87.755 <= node.lon <= -87.54 and 41.75 <= node.lat <= 42.026


def row(*items):
    return json.dumps(items, ensure_ascii=False, separators=(',', ':'))+'\n'


def extend(streets, source, dest):
    clip = module(streets/'clip.py')
    west, north = clip.WEST, clip.NORTH
    clip.WEST, clip.NORTH = -830000, -1310000
    clip.CROP = geo.box(clip.WEST-140000, clip.NORTH-160000, clip.EAST+100000, clip.SOUTH+160000)

    def original(x, z):
        return west < x and north < z

    with dest.open('xb') as out, gzip.GzipFile('', 'wb', fileobj=out, mtime=0) as archive:
        def write(*items):
            archive.write(row(*items).encode())

        def select(kind, uid, *args):
            if kind == 'road':
                # Keep just the new edges, including each seam edge. The
                # regional runs precede these so guide node indices survive.
                version, tags, points = args
                run = []
                for a, b in zip(points, points[1:]):
                    if original(*a[1:]) and original(*b[1:]):
                        if run:
                            write(kind, uid, version, tags, run)
                            run = []
                    else:
                        if not run:
                            run.append(a)
                        run.append(b)
                if run:
                    write(kind, uid, version, tags, run)
            elif kind in ('wall', 'park', 'tree'):
                p = args[0] if kind == 'tree' else args[0][0]
                if not original(*p):
                    write(kind, uid, *args)
            elif kind in ('mark', 'water', 'land'):
                # Recut the whole lake and river system once, not two
                # overlapping coastlines. Mark flags are keyed by node ID.
                write(kind, uid, *args)
        clip.clip(source, select)


def extract(region, pbf, dest):
    streets = region/'districts/chicago/streets'
    reader = module(streets/'extract.py')
    with pbf.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != reader.DIGEST:
            raise ValueError('Expected Illinois 2026-12-24')
    reader.within = within
    with TemporaryFile('w+', encoding='utf-8', dir=dest.parent) as source:
        reader.extract(pbf, lambda *items: source.write(row(*items)))
        source.seek(0)
        extend(streets, source, dest)


if __name__ == '__main__':
    extract(*map(Path, sys.argv[1:]))
