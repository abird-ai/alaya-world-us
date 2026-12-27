"""New London ferry studies, in metres from each hull origin (+x forward, y up)."""

from math import ceil, cos, pi, sin


WHITE, SHADE, GLASS = '#eeeae0', '#c0c7c5', '#20333d'
RAIL, YELLOW = '#d0c29b', '#d79b31'


class _Frame:
    """Draw a side or end elevation in the vessel frame."""

    def __init__(self, x=0, z=0, turn=0):
        self.x, self.z = x, z
        self.c, self.s = cos(turn), sin(turn)

    def point(self, p):
        u, y, v = p
        return [self.x + self.c*u - self.s*v, y, self.z + self.s*u + self.c*v]

    def rod(self, a, b, radius, color):
        return dict(kind='rod', a=self.point(a), b=self.point(b), radius=radius, color=color)

    def quad(self, a, b, c, d, color):
        return dict(kind='quad', a=self.point(a), b=self.point(b), c=self.point(c),
                    d=self.point(d), color=color, glow=False)

    def pane(self, x, z, width, lo, hi, color=GLASS):
        l, r = x - width/2, x + width/2
        return self.quad((l, lo, z), (r, lo, z), (r, hi, z), (l, hi, z), color)

    def box(self, x, z, width, depth, lo, hi, color):
        l, r = x - width/2, x + width/2
        front, back = z + depth/2, z - depth/2

        def ring(y):
            return (l, y, front), (r, y, front), (r, y, back), (l, y, back)

        base, top = ring(lo), ring(hi)
        for i in range(4):
            j = (i + 1) % 4
            yield self.quad(base[i], base[j], top[j], top[i], color)
        yield self.quad(*top, color)
        yield self.quad(*reversed(base), color)

    def rails(self, x, z, length, y, color, near):
        yield self.rod((x, y+.98, z), (x+length, y+.98, z), .045, color)
        if near:
            yield self.rod((x, y+.47, z), (x+length, y+.47, z), .028, color)
            count = ceil(length / 1.65)
            for j in range(count + 1):
                u = x + length*j/count
                yield self.rod((u, y, z), (u, y+1, z), .032, color)


def _stair(bow):
    yield from bow.box(0, .21, 1.07, .41, 4.13, 6.26, '#a5aaa4')
    for i in range(18):
        yield from bow.box(0, 3.25-i*.185, 1.23, .22, 4.28+i*.335, 4.36+i*.335, '#867968')
    for u in (-.65, .65):
        yield bow.rod((u, 4.29, 3.28), (u, 10.19, .04), .066, WHITE)
        yield bow.rod((u, 5.19, 3.28), (u, 11.09, .04), .035, RAIL)
        for j in range(7):
            v = 3.28 - j*.54
            yield bow.rod((u, 4.29+j*.98, v), (u, 5.19+j*.98, v), .031, RAIL)


def _radio(deck, x, h):
    yield deck.rod((x, h+2.45, 0), (x-1.2, h+7.82, 0), .096, RAIL)
    yield deck.rod((x-.62, h+5.3, -1.97), (x-.62, h+5.3, 1.97), .071, WHITE)
    yield from deck.box(x+.51, 0, .24, 2.48, h+3.23, h+3.42, WHITE)
    yield deck.rod((x+.51, h+2.48, 0), (x+.51, h+3.24, 0), .14, SHADE)
    for z in (-1.66, 1.66):
        yield deck.rod((x+1, h+2.42, z), (x+1, h+5.02, z), .026, WHITE)


def _edition(race, near):
    # Bridge station, half beam and bridge deck height.
    if race:
        x, b, h, rail = 10.9, 6.4, 10.16, RAIL
        bounds = (-1, 1.7, -6.6, 18.7, 18.2, 6.6)
        first = 'race-aft' if near else 'race-far'
    else:
        x, b, h, rail = 8.6, 5.03, 7.27, YELLOW
        bounds = (-3.2, 1.7, -5.7, 19.7, 15.3, 5.7)
        first = 'mun-near' if near else 'mun-far'

    models = {}

    def begin(name):
        parts = []
        models[name] = dict(schema=4, bounds=list(bounds), budget=192, slots=[], parts=parts)
        return parts

    parts = begin(first)
    deck = _Frame()
    parts.extend(deck.box(x-4.2, 0, 14.8, 2*b-.49, 1.8, 6.98, WHITE))
    parts.extend(deck.box(x-4.19, 0, 15.12, 2*b-.14, 6.91, 7.19, SHADE))
    if race:
        parts.extend(deck.box(x, 0, 7.41, 2*b-.92, 7, 9.97, WHITE))
        parts.extend(deck.box(x, 0, 8.16, 2*b+.22, 9.94, h, WHITE))
    width = b * .62
    parts.extend(deck.box(x, 0, 4, width*2, h, h+2.26, WHITE))
    parts.extend(deck.box(x, 0, 4.96, width*2+.87, h+2.26, h+2.49, '#ddcc9f' if race else YELLOW))

    for side in (-1, 1):
        turn = 0 if side > 0 else pi
        cabin = _Frame(x, side*(b-.237), turn)
        for i in range(-9, 3):
            u = side * (i*1.12 - .23)
            parts.append(cabin.pane(u, .015, .888, 5.13, 6.23))
            if near:
                parts.append(cabin.pane(u, .02, .785, 5.7, 6.17, '#43545a'))
        if race:
            # The two name boards sit between drawings, only at close range.
            if near:
                parts = begin('race-beam' if side < 0 else 'race-forward')
            parts.extend(cabin.rails(-11.71 if side > 0 else 3.88, .05, 7.83, 7.19, RAIL, near))

        edge = _Frame(x, side*b, turn)
        parts.extend(edge.rails(-4 if race else -11, 0, 8 if race else 14, h, rail, near))
        parts.extend(edge.box(-side*2.81, -.47, 1.35, .64, h+.12, h+.67, '#b24f31'))
        bridge = _Frame(x, side*width, turn)
        for j in range(-1, 2):
            parts.append(bridge.pane(j*1.136, .022, .97, h+.79, h+2.01))
        end = _Frame(x+side*2, 0, -side*pi/2)
        for i in range(-2, 3):
            parts.append(end.pane(i*width*.363, .037, width*.298, h+.76, h+2.06))

    bow = _Frame(x+3.7, 0, -pi/2)
    for y in ((5.15, 8.12) if race else (5.14,)):
        for i in (-2, -1, 1, 2):
            parts.append(bow.pane(i*b*.343, .03, 1.11, y, y+1.21))
    if race:
        if not near:
            return models  # Both views use the same stair and mast drawing.
        parts = begin('race-stair')
        parts.extend(_stair(bow))
    parts.extend(_radio(deck, x, h))
    return models


def deckhouses() -> dict[str, dict]:
    """Independent Detail 4 drawings for Race Point and Munnatawket."""
    models = {}
    for race in (True, False):
        for near in (False, True):
            models.update(_edition(race, near))
    return models
