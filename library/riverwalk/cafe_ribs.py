"""Chicago Riverwalk café fittings, in metres about the parasol stand."""

from math import cos, pi, sin


def _point(turn, u, y, v):
    c, s = cos(turn), sin(turn)
    return [c*u - s*v, y, s*u + c*v]


def _rod(turn, a, b, radius, color):
    return dict(kind='rod', a=_point(turn, *a), b=_point(turn, *b), radius=radius, color=color)


def _board(turn, x, z, width, depth, lo, hi, color):
    left, right = x - width/2, x + width/2
    front, back = z + depth/2, z - depth/2
    corners = [(left, front), (right, front), (right, back), (left, back)]
    base, top = [[_point(turn, u, y, v) for u, v in corners] for y in (lo, hi)]

    def face(a, b, c, d):
        return dict(kind='quad', a=a, b=b, c=c, d=d, color=color, glow=False)

    sides = [face(base[i], base[i+1], top[i+1], top[i]) for i in (0, 1, 2, -1)]
    return [*sides, face(*top), face(*reversed(base))]


def cafe_ribs():
    parts = []
    for j in range(8):
        turn = j*pi/4
        parts.append(_rod(turn, (0, 3.012, 0), (1.583, 2.508, 0), .021, '#e6ac88'))
        parts.append(_rod(turn, (.96, .41, -.21), (.96, .04, -.21), .021, '#9babae'))

    for turn in (-pi/2, pi/2):
        for u in (-.192, .192):
            parts.append(_rod(turn, (u, .02, 1.08), (u, .919, 1.142), .022, '#2d3c43'))
            parts.append(_rod(turn, (u, .02, .729), (u, .479, .729), .024, '#2d3c43'))
        slat = _board(turn, 0, 1.121, .48, .042, .553, .616, '#764f37')
        parts.append(dict(count=5, step=[0, .076, 0], members=slat))
        parts.extend(_board(turn, 0, .922, .512, .45, .464, .491, '#90684e'))

    for x in (-.41, .41):
        parts.append(_rod(0, (x, .808, .155), (x, .998, .155), .051, '#d4a88a'))
        parts.extend(_board(0, x, -.19, .344, .245, .812, .829, '#ede1be'))

    return dict(schema=4, bounds=[-1.62, -.02, -1.62, 1.62, 3.1, 1.62],
                budget=136, slots=[], parts=parts)
