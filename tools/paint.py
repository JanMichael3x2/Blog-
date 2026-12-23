"""Lifelike cover pictures for the blog, drawn in code (no photos, no people copied).
usage: python3 tools/paint.py public/photos [scene ...]   -> <scene>.jpg (1600x900), <scene>-960.jpg and <scene>-640.jpg
       python3 tools/paint.py public/photos NEW-NAME --like SCENE --seed 7   -> a new cover: SCENE with other lights, skin, hair and fade height"""
import math, random, sys, pathlib
import cairocffi as cairo, numpy as np, cv2

W, H = 1600, 900
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def new(fmt=cairo.FORMAT_ARGB32):
    s = cairo.ImageSurface(fmt, W, H)
    return s, cairo.Context(s)

def arr(s):  # premultiplied BGRA, float32
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).astype(np.float32)

def mask_of(draw):  # 0..1 mask of a filled path
    s, c = new(cairo.FORMAT_A8)
    draw(c); c.set_source_rgba(0, 0, 0, 1); c.fill()
    stride = s.get_stride()
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, stride)[:, :W].astype(np.float32) / 255

def over(dst, src):  # both premultiplied BGRA float
    a = src[:, :, 3:4] / 255
    return src + dst * (1 - a)

def tint(mask_alpha, rgb):  # premultiplied layer of one colour (rgb 0..1) with per-pixel alpha 0..1
    out = np.zeros((H, W, 4), np.float32)
    for i, v in enumerate((rgb[2], rgb[1], rgb[0])): out[:, :, i] = v * 255 * mask_alpha
    out[:, :, 3] = 255 * mask_alpha
    return out

def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)

def blur(img, sigma):
    q = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    q = cv2.GaussianBlur(q, (0, 0), max(sigma / 4, 0.6))
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)

def noise(seed, scale):  # soft 0..1 noise
    g = np.random.default_rng(seed).random((H // scale + 2, W // scale + 2)).astype(np.float32)
    return cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)


# ---------------------------------------------------------------- backdrop
V = None   # set by --like: the variation in use

def backdrop(seed, lights=16, mirror=None, glow=(0.98, 0.78, 0.42), soft=26, floor=None):
    if V: seed = seed * 31 + V['k']
    rng = random.Random(seed)
    s, c = new()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.115, 0.095, 0.078); g.add_color_stop_rgb(1, 0.05, 0.042, 0.036)
    c.set_source(g); c.paint()
    for _ in range(6):  # shelves, frames, doorways out of focus
        x, w = rng.uniform(-100, W), rng.uniform(120, 420)
        y, h = rng.uniform(-50, H * 0.6), rng.uniform(160, 620)
        c.rectangle(x, y, w, h); c.set_source_rgba(0.75, 0.6, 0.4, rng.uniform(0.03, 0.09)); c.fill()
    if mirror:  # (x, y, w, h): a lit barbershop mirror
        x, y, w, h = mirror
        c.rectangle(x - 26, y - 26, w + 52, h + 52); c.set_source_rgb(0.2, 0.15, 0.09); c.fill()
        g = cairo.LinearGradient(x, y, x + w, y + h)
        g.add_color_stop_rgb(0, 0.42, 0.36, 0.29); g.add_color_stop_rgb(1, 0.2, 0.17, 0.14)
        c.rectangle(x, y, w, h); c.set_source(g); c.fill()
    for _ in range(lights):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H * 0.62), rng.uniform(14, 46)
        c.arc(x, y, r, 0, 7); c.set_source_rgba(*glow, rng.uniform(0.25, 0.7)); c.fill()
    if floor:  # a surface (wood counter or shelf) from y = floor down
        g = cairo.LinearGradient(0, floor, 0, H)
        g.add_color_stop_rgb(0, 0.34, 0.22, 0.12); g.add_color_stop_rgb(1, 0.16, 0.1, 0.055)
        c.rectangle(0, floor, W, H - floor); c.set_source(g); c.fill()
    return blur(arr(s)[:, :, :3], soft)

def bulbs(c, x, y, w, h, n=7, r=17):
    for i in range(n):
        for bx in (x - 26 + 13, x + w + 13):
            by = y + h * (i + 0.5) / n
            g = cairo.RadialGradient(bx, by, 0, bx, by, r * 3.4)
            g.add_color_stop_rgba(0, 1, 0.93, 0.74, 1); g.add_color_stop_rgba(0.28, 1, 0.82, 0.5, 0.9); g.add_color_stop_rgba(1, 1, 0.7, 0.3, 0)
            c.arc(bx, by, r * 3.4, 0, 7); c.set_source(g); c.fill()


# ---------------------------------------------------------------- hair
def strands(mask, dens, flow, hair, seed, r, n, top=0.6, curl=0.0, light=None, length=None):
    """Many fine strokes. mask/dens are 0..1 maps, flow(x, y) -> direction, length(x, y) -> 0..1."""
    rng = random.Random(seed)
    s, c = new()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    ys, xs = np.nonzero(mask > 0.5)
    if len(xs) == 0: return arr(s)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    lx, ly = light or ((x0 + x1) / 2 - 0.3 * r, y0 + 0.35 * (y1 - y0))
    count = int(n * (x1 - x0) * (y1 - y0) / (470 * 520))
    for _ in range(count):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        xi, yi = int(x), int(y)
        if mask[yi, xi] < 0.5: continue
        d = float(dens[yi, xi])
        if rng.random() > d ** 0.75: continue
        t = length(x, y) if length else 0.5
        L = r * (0.03 + 0.2 * top * t) * (0.3 + 0.7 * d) * rng.uniform(0.6, 1.35)
        dx, dy = flow(x, y)
        a = math.atan2(dy, dx) + rng.uniform(-0.3, 0.3)
        k = rng.uniform(0.55, 1.2)
        col = [min(1, v * k) for v in hair]
        h = math.exp(-(((x - lx) / (0.6 * r)) ** 2 + ((y - ly) / (0.6 * r)) ** 2))
        if rng.random() < 0.6 * h:
            m = rng.uniform(0.25, 0.65)
            col = [min(1, v * (1 - m) + (v * 2.4 + 0.2) * m) for v in col]
        c.set_source_rgba(*col, rng.uniform(0.55, 0.95) * (0.35 + 0.65 * d))
        c.set_line_width(rng.uniform(0.9, 1.9) * (r / 235) ** 0.5)
        if curl > 0:
            cr = r * rng.uniform(0.022, 0.05) * curl
            a0 = rng.uniform(0, 6.28)
            c.new_sub_path(); c.arc(x, y, cr, a0, a0 + rng.uniform(3.2, 5.6))
        else:
            ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
            b = rng.uniform(-0.28, 0.28) * L
            c.move_to(x, y); c.curve_to(x + (ex - x) * 0.4 - math.sin(a) * b, y + (ey - y) * 0.4 + math.cos(a) * b, ex, ey, ex, ey)
        c.stroke()
    return arr(s)

def hair_layer(layer, mask, dens, flow, hair, seed, r, n=30000, **kw):
    base = tint(mask * np.clip(dens, 0, 1) ** 1.15 * 0.94, [v * 0.72 for v in hair])
    base[:, :, :3] *= (0.8 + 0.4 * noise(seed, 40))[:, :, None]
    layer = over(layer, base)
    return over(layer, strands(mask, dens, flow, hair, seed, r, n, **kw))


# ---------------------------------------------------------------- head from behind
def skull_path(c, cx, cy, r, grow=0.0):
    """Head and neck from behind, as one outline."""
    k = 1 + grow
    c.new_path()
    c.move_to(cx, cy - 1.28 * r * k)
    for sg in (1, -1):
        if sg == -1: c.line_to(cx - 1.0 * r, cy + 1.75 * r)
        pts = [(0.62 * k, -1.28 * k, 1.0 * k, -0.85, 1.0 * k, -0.25), (1.0, 0.3, 0.84, 0.62, 0.68, 0.86), (0.6, 0.98, 0.57, 1.1, 0.58, 1.25), (0.6, 1.45, 0.72, 1.62, 1.0, 1.75)]
        if sg == 1:
            for q in pts: c.curve_to(cx + q[0] * r, cy + q[1] * r, cx + q[2] * r, cy + q[3] * r, cx + q[4] * r, cy + q[5] * r)
        else:
            ends = [(0.0, -1.28 * k), (1.0 * k, -0.25), (0.68, 0.86), (0.58, 1.25)]
            for q, e in zip(reversed(pts), reversed(ends)): c.curve_to(cx - q[2] * r, cy + q[3] * r, cx - q[0] * r, cy + q[1] * r, cx - e[0] * r, cy + e[1] * r)
    c.close_path()

def cape(c, cx, cy, r, col=(0.07, 0.07, 0.08), strip=True):
    """The barber's cape over the shoulders, with the paper strip round the neck."""
    c.move_to(cx - 0.64 * r, cy + 1.34 * r); c.curve_to(cx - 0.3 * r, cy + 1.56 * r, cx + 0.3 * r, cy + 1.56 * r, cx + 0.64 * r, cy + 1.34 * r)
    c.curve_to(cx + 1.6 * r, cy + 1.5 * r, cx + 2.9 * r, cy + 2.0 * r, cx + 3.4 * r, cy + 3.8 * r)
    c.line_to(cx - 3.4 * r, cy + 3.8 * r)
    c.curve_to(cx - 2.9 * r, cy + 2.0 * r, cx - 1.6 * r, cy + 1.5 * r, cx - 0.64 * r, cy + 1.34 * r)
    c.close_path()
    g = cairo.LinearGradient(cx - 2.6 * r, 0, cx + 2.6 * r, 0)
    g.add_color_stop_rgb(0, *[v * 2.6 + 0.04 for v in col]); g.add_color_stop_rgb(0.45, *[v * 1.4 for v in col]); g.add_color_stop_rgb(1, *[v * 0.5 for v in col])
    c.set_source(g); c.fill()
    for i in range(7):  # soft folds
        x = cx + (i - 3) * 0.62 * r
        c.move_to(x * 0.35 + cx * 0.65, cy + 1.62 * r); c.curve_to(x, cy + 2.2 * r, x * 1.1 - cx * 0.1, cy + 3 * r, x * 1.25 - cx * 0.25, cy + 3.8 * r)
        c.set_source_rgba(1, 1, 1, 0.05); c.set_line_width(0.09 * r); c.stroke()
    if strip:
        c.move_to(cx - 0.63 * r, cy + 1.22 * r); c.curve_to(cx - 0.3 * r, cy + 1.42 * r, cx + 0.3 * r, cy + 1.42 * r, cx + 0.63 * r, cy + 1.22 * r)
        c.line_to(cx + 0.68 * r, cy + 1.4 * r); c.curve_to(cx + 0.3 * r, cy + 1.64 * r, cx - 0.3 * r, cy + 1.64 * r, cx - 0.68 * r, cy + 1.4 * r)
        c.close_path()
        g = cairo.LinearGradient(cx - 0.7 * r, 0, cx + 0.7 * r, 0)
        g.add_color_stop_rgb(0, 0.8, 0.78, 0.74); g.add_color_stop_rgb(0.35, 0.95, 0.94, 0.91); g.add_color_stop_rgb(1, 0.5, 0.48, 0.45)
        c.set_source(g); c.fill()

def rim(layer, r, side=1, col=(1.0, 0.8, 0.5), strength=0.5):
    a = layer[:, :, 3] / 255
    d = max(3, int(0.07 * r))
    sh = cv2.warpAffine(a, np.float32([[1, 0, -side * d], [0, 1, 0]]), (W, H))
    band = cv2.GaussianBlur(np.clip(a - sh, 0, 1), (0, 0), d / 3) * a
    for i, v in enumerate((col[2], col[1], col[0])):
        layer[:, :, i] = np.minimum(layer[:, :, i] + band * strength * 255 * v, 255 * a)
    return layer

def head_back(cx, cy, r, skin, hair, seed, ft=-0.45, fh=0.85, top=0.7, curl=0.0, strip=True, cape_col=(0.07, 0.07, 0.08), beard=False, n=30000):
    """ft: where full-length hair starts (in r below the head centre); fh: height of the fade down to skin."""
    if V: skin, hair, seed, ft, fh, top = V['skin'], V['hair'], seed + V['k'], ft + V['ft'], fh * V['fh'], min(1.0, top * V['top'])
    s, c = new()
    for sg in (-1, 1):  # ears
        c.save(); c.translate(cx + sg * 1.03 * r, cy + 0.14 * r); c.rotate(sg * 0.12); c.scale(0.14 * r, 0.28 * r)
        c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*[v * 0.93 for v in skin]); c.fill()
        c.save(); c.translate(cx + sg * 1.0 * r, cy + 0.14 * r); c.scale(0.06 * r, 0.19 * r); c.arc(0, 0, 1, 0, 7); c.restore()
        c.set_source_rgba(0.2, 0.08, 0.04, 0.4); c.fill()
    skull_path(c, cx, cy, r); c.set_source_rgb(*skin); c.fill()
    layer = arr(s)
    # light from the upper left; the neck is a column, darker at its edges and under the back of the head
    shade = 0.5 + 0.58 * np.exp(-((XX - (cx - 0.3 * r)) / (1.05 * r)) ** 2)
    neck = smooth((YY - (cy + 0.8 * r)) / (0.25 * r))
    shade *= 1 - neck * 0.42 * np.clip(np.abs(XX - (cx - 0.08 * r)) / (0.62 * r), 0, 1) ** 2
    shade *= 1 - 0.26 * np.exp(-((YY - (cy + 1.0 * r)) / (0.15 * r)) ** 2)
    shade *= 0.96 + 0.08 * noise(seed + 9, 6)
    layer[:, :, :3] *= shade[:, :, None]
    # hair
    grow = 0.05 * top
    mask = mask_of(lambda q: skull_path(q, cx, cy, r, grow))
    dx = (XX - cx) / r
    y_full = cy + r * (ft + 0.1 * (1 - np.clip(dx * dx, 0, 1)))
    dens = smooth((y_full + r * fh - YY) / (r * fh))
    y_nape = cy + r * (0.9 - 0.05 * np.cos(np.pi * np.clip(dx / 0.66, -1, 1)))
    dens *= smooth((y_nape - YY) / (0.08 * r))
    crx, cry = cx + 0.12 * r, cy - 0.72 * r
    def flow(x, y):
        vx, vy = x - crx, y - cry
        m = math.hypot(vx, vy) + 1e-3
        return 0.6 * vx / m, 0.6 * vy / m + 0.55
    length = lambda x, y: min(1.0, max(0.0, (cy + 0.3 * r - y) / (1.5 * r)))
    layer = hair_layer(layer, mask, dens, flow, hair, seed, r, n=n, top=top, curl=curl, length=length, light=(cx - 0.4 * r, cy - 0.55 * r))
    if beard:  # the edges of a full beard show below the ears from behind
        bm = mask_of(lambda q: (q.move_to(cx - 0.98 * r, cy + 0.3 * r), q.curve_to(cx - 1.02 * r, cy + 0.8 * r, cx - 0.8 * r, cy + 1.12 * r, cx - 0.52 * r, cy + 1.02 * r), q.line_to(cx - 0.62 * r, cy + 0.6 * r), q.close_path(),
                               q.move_to(cx + 0.98 * r, cy + 0.3 * r), q.curve_to(cx + 1.02 * r, cy + 0.8 * r, cx + 0.8 * r, cy + 1.12 * r, cx + 0.52 * r, cy + 1.02 * r), q.line_to(cx + 0.62 * r, cy + 0.6 * r), q.close_path()))
        layer = hair_layer(layer, bm, np.ones_like(bm), lambda x, y: (0.15 * (1 if x > cx else -1), 1), hair, seed + 5, r, n=26000, top=0.35)
    layer = rim(layer, r, strength=0.42)
    if cape_col:
        layer = over(layer, rim(obj(lambda q: cape(q, cx, cy, r, cape_col, strip)), r, strength=0.12))
    return layer


# ---------------------------------------------------------------- head from the side (facing left)
def P(c, cx, cy, r, pts):
    """Draw a path from ('M'|'L'|'C', numbers in r units)."""
    c.new_path()
    for op, *v in pts:
        q = [(cx + v[i] * r, cy + v[i + 1] * r) for i in range(0, len(v), 2)]
        if op == 'M': c.move_to(*q[0])
        elif op == 'L': c.line_to(*q[0])
        else: c.curve_to(*q[0], *q[1], *q[2])
    c.close_path()

SKIN_SIDE = [('M', 0.1, -1.1), ('C', -0.55, -1.12, -1.0, -0.85, -1.06, -0.42), ('L', -1.1, -0.22), ('C', -1.07, -0.12, -1.1, -0.05, -1.16, 0.08),
             ('C', -1.26, 0.2, -1.33, 0.27, -1.3, 0.33), ('C', -1.24, 0.38, -1.14, 0.36, -1.12, 0.4), ('C', -1.16, 0.46, -1.18, 0.5, -1.15, 0.54), ('L', -1.08, 0.57),
             ('C', -1.14, 0.6, -1.15, 0.66, -1.1, 0.7), ('C', -1.04, 0.74, -1.1, 0.84, -1.06, 0.93), ('C', -1.0, 1.03, -0.85, 1.07, -0.72, 1.04),
             ('C', -0.55, 1.0, -0.42, 1.02, -0.4, 1.15), ('L', -0.38, 2.4), ('L', 0.98, 2.4), ('L', 0.82, 1.05), ('C', 0.86, 0.8, 1.12, 0.6, 1.16, 0.1), ('C', 1.2, -0.5, 0.75, -1.1, 0.1, -1.1)]
HAIR_SIDE = [('M', -0.98, -0.66), ('C', -0.9, -1.2, -0.2, -1.24, 0.15, -1.22), ('C', 0.8, -1.2, 1.28, -0.55, 1.24, 0.08), ('C', 1.2, 0.5, 1.0, 0.82, 0.86, 0.98),
             ('L', 0.62, 0.9), ('C', 0.5, 0.7, 0.46, 0.45, 0.44, 0.25), ('C', 0.42, 0.0, 0.2, -0.08, 0.06, 0.02), ('L', 0.0, 0.44), ('L', -0.16, 0.44),
             ('C', -0.2, 0.2, -0.3, 0.02, -0.42, -0.12), ('C', -0.56, -0.25, -0.62, -0.4, -0.78, -0.48), ('C', -0.9, -0.52, -0.98, -0.58, -0.98, -0.66)]
BEARD_SIDE = [('M', -0.18, 0.34), ('C', -0.45, 0.52, -0.8, 0.5, -1.02, 0.4), ('L', -1.12, 0.4), ('C', -1.2, 0.6, -1.12, 0.85, -1.08, 0.95), ('C', -1.0, 1.08, -0.85, 1.12, -0.72, 1.1),
              ('C', -0.45, 1.22, -0.1, 1.12, 0.12, 0.82), ('L', 0.02, 0.4)]

def head_side(cx, cy, r, skin, hair, seed, taper=0.32, fade=None, top=0.7, beard=False, cape_col=(0.07, 0.07, 0.08)):
    """taper: height of the taper at sideburn and nape; fade=(level, height) adds a fade line across the side."""
    if V: skin, hair, seed, taper = V['skin'], V['hair'], seed + V['k'], taper * V['fh']
    s, c = new()
    # cape and neck strip
    c.move_to(cx - 0.75 * r, cy + 1.55 * r); c.curve_to(cx - 1.6 * r, cy + 1.7 * r, cx - 2.4 * r, cy + 2.2 * r, cx - 2.6 * r, cy + 3.4 * r)
    c.line_to(cx + 3.2 * r, cy + 3.4 * r); c.curve_to(cx + 2.6 * r, cy + 2.0 * r, cx + 1.7 * r, cy + 1.55 * r, cx + 1.0 * r, cy + 1.3 * r); c.close_path()
    g = cairo.LinearGradient(cx - 2 * r, 0, cx + 3 * r, 0)
    g.add_color_stop_rgb(0, *[v * 2.2 + 0.03 for v in cape_col]); g.add_color_stop_rgb(1, *[v * 0.6 for v in cape_col]); c.set_source(g); c.fill()
    P(c, cx, cy, r, SKIN_SIDE); c.set_source_rgb(*skin); c.fill()
    c.move_to(cx - 0.5 * r, cy + 1.48 * r); c.curve_to(cx, cy + 1.42 * r, cx + 0.6 * r, cy + 1.3 * r, cx + 0.95 * r, cy + 1.12 * r)
    c.line_to(cx + 1.0 * r, cy + 1.3 * r); c.curve_to(cx + 0.6 * r, cy + 1.52 * r, cx, cy + 1.64 * r, cx - 0.52 * r, cy + 1.68 * r); c.close_path()
    c.set_source_rgb(0.9, 0.89, 0.86); c.fill()
    layer = arr(s)
    shade = 0.66 + 0.4 * np.exp(-(((XX - (cx - 0.35 * r)) / (1.1 * r)) ** 2 + ((YY - (cy - 0.1 * r)) / (1.5 * r)) ** 2))
    shade *= 1 - 0.26 * np.exp(-(((XX - (cx - 0.3 * r)) / (0.5 * r)) ** 2 + ((YY - (cy + 1.12 * r)) / (0.14 * r)) ** 2))  # under the jaw
    shade *= 1 - 0.3 * smooth(((XX - cx) / r - 0.45) / 0.6) * smooth(((YY - cy) / r - 0.2) / 0.5)  # the neck falls away from the light
    shade *= 0.95 + 0.1 * noise(seed + 9, 6)
    layer[:, :, :3] *= shade[:, :, None]
    # hair, tapered at the sideburn and the nape
    mask = mask_of(lambda q: P(q, cx, cy, r, HAIR_SIDE))
    u, v = (XX - cx) / r, (YY - cy) / r
    side = smooth((0.44 - v) / taper) * (u < 0.1) + (u >= 0.1)
    yb = 0.25 + np.clip((u - 0.44) / 0.42, 0, 1) * 0.73
    back = np.where(u > 0.3, smooth((yb - v) / taper), 1)
    dens = np.minimum(side, back)
    if fade: dens = np.minimum(dens, smooth((fade[0] + fade[1] - v) / fade[1]))
    crx, cry = cx + 0.45 * r, cy - 0.95 * r
    def flow(x, y):
        vx, vy = x - crx, y - cry
        m = math.hypot(vx, vy) + 1e-3
        return 0.5 * vx / m - 0.12, 0.5 * vy / m + 0.6
    length = lambda x, y: min(1.0, max(0.0, (cy + 0.1 * r - y) / (1.2 * r)))
    layer = hair_layer(layer, mask, dens, flow, hair, seed, r, top=top, length=length, light=(cx - 0.1 * r, cy - 0.6 * r))
    if beard:
        bm = mask_of(lambda q: P(q, cx, cy, r, BEARD_SIDE))
        bd = smooth((v - 0.3) / 0.2)  # blends up into the sideburn
        layer = hair_layer(layer, bm, bd, lambda x, y: (-0.25, 1), hair, seed + 3, r, top=0.42, length=lambda x, y: 0.7, light=(cx - 0.6 * r, cy + 0.6 * r))
    # ear, drawn over the hair edge
    s2, c2 = new()
    ex, ey = cx + 0.22 * r, cy + 0.28 * r
    c2.save(); c2.translate(ex, ey); c2.rotate(-0.16); c2.scale(0.17 * r, 0.3 * r); c2.arc(0, 0, 1, 0, 7); c2.restore()
    g = cairo.RadialGradient(ex - 0.05 * r, ey - 0.08 * r, 0, ex, ey, 0.32 * r)
    g.add_color_stop_rgb(0, *[min(1, v * 1.04) for v in skin]); g.add_color_stop_rgb(1, *[v * 0.74 for v in skin]); c2.set_source(g); c2.fill()
    c2.save(); c2.translate(ex + 0.01 * r, ey - 0.02 * r); c2.rotate(-0.16); c2.scale(0.1 * r, 0.21 * r); c2.arc(0, 0, 1, 0.6, 5.3); c2.restore()
    c2.set_source_rgba(0.25, 0.1, 0.05, 0.42); c2.set_line_width(0.035 * r); c2.set_line_cap(cairo.LINE_CAP_ROUND); c2.stroke()
    c2.save(); c2.translate(ex - 0.03 * r, ey + 0.03 * r); c2.scale(0.045 * r, 0.085 * r); c2.arc(0, 0, 1, 0, 7); c2.restore()
    c2.set_source_rgba(0.18, 0.06, 0.03, 0.5); c2.fill()
    return rim(over(layer, arr(s2)), r, strength=0.3)


# ---------------------------------------------------------------- objects
def clipper(c, x, y, ang, s=1.0):
    """A hair clipper, blade tip at (x, y), body running along `ang`."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.move_to(0, -34); c.line_to(22, -37); c.line_to(22, 37); c.line_to(0, 34); c.close_path()   # blade
    g = cairo.LinearGradient(0, -37, 0, 37); g.add_color_stop_rgb(0, 0.86, 0.86, 0.88); g.add_color_stop_rgb(0.5, 0.55, 0.56, 0.6); g.add_color_stop_rgb(1, 0.3, 0.3, 0.33)
    c.set_source(g); c.fill()
    c.set_source_rgba(0, 0, 0, 0.55); c.set_line_width(1.6)
    for i in range(-30, 31, 5): c.move_to(0, i); c.line_to(12, i); c.stroke()
    c.move_to(22, -40); c.line_to(86, -44); c.line_to(86, 44); c.line_to(22, 40); c.close_path()  # gold head
    g = cairo.LinearGradient(0, -44, 0, 44); g.add_color_stop_rgb(0, 0.98, 0.86, 0.55); g.add_color_stop_rgb(0.45, 0.78, 0.6, 0.3); g.add_color_stop_rgb(1, 0.36, 0.26, 0.11)
    c.set_source(g); c.fill()
    c.move_to(86, -44); c.curve_to(200, -50, 320, -40, 372, -24); c.curve_to(384, -10, 384, 10, 372, 24); c.curve_to(320, 40, 200, 50, 86, 44); c.close_path()  # body
    g = cairo.LinearGradient(0, -48, 0, 48); g.add_color_stop_rgb(0, 0.34, 0.34, 0.36); g.add_color_stop_rgb(0.3, 0.13, 0.13, 0.14); g.add_color_stop_rgb(1, 0.03, 0.03, 0.035)
    c.set_source(g); c.fill()
    c.move_to(110, -30); c.curve_to(200, -36, 300, -30, 356, -18); c.set_source_rgba(1, 1, 1, 0.22); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.rectangle(150, -12, 46, 24); c.set_source_rgba(0.84, 0.7, 0.43, 0.9); c.fill()   # switch
    c.restore()

def guard(c, x, y, ang, s, label):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.move_to(-70, -44); c.line_to(70, -44); c.line_to(82, 30); c.line_to(-82, 30); c.close_path()
    g = cairo.LinearGradient(0, -44, 0, 30); g.add_color_stop_rgb(0, 0.2, 0.2, 0.22); g.add_color_stop_rgb(1, 0.05, 0.05, 0.055); c.set_source(g); c.fill()
    c.set_source_rgb(0.04, 0.04, 0.045); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(-72, 73, 18): c.move_to(i, 28); c.line_to(i * 1.08, 78); c.stroke()
    c.select_font_face('DejaVu Serif', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(38)
    e = c.text_extents(label); c.move_to(-e[2] / 2 - e[0], 2); c.set_source_rgb(0.84, 0.7, 0.43); c.show_text(label)
    c.restore()

def jar(c, x, y, w, h, body, lid, label):
    """A tin standing on y, centred on x."""
    c.save(); c.translate(x, y)
    c.save(); c.scale(w * 0.62, 16); c.arc(0.12, 0, 1, 0, 7); c.restore(); c.set_source_rgba(0, 0, 0, 0.5); c.fill()
    g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    g.add_color_stop_rgb(0, *[v * 0.55 for v in body]); g.add_color_stop_rgb(0.28, *[min(1, v * 1.25 + 0.05) for v in body]); g.add_color_stop_rgb(0.6, *body); g.add_color_stop_rgb(1, *[v * 0.3 for v in body])
    c.move_to(-w / 2, -h); c.line_to(w / 2, -h); c.line_to(w / 2, -14); c.curve_to(w / 2, 0, -w / 2, 0, -w / 2, -14); c.close_path(); c.set_source(g); c.fill()
    lh = h * 0.26
    g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    g.add_color_stop_rgb(0, *[v * 0.5 for v in lid]); g.add_color_stop_rgb(0.3, *[min(1, v * 1.35 + 0.08) for v in lid]); g.add_color_stop_rgb(1, *[v * 0.32 for v in lid])
    c.rectangle(-w / 2 - 5, -h - lh, w + 10, lh); c.set_source(g); c.fill()
    c.rectangle(-w / 2 - 5, -h - 3, w + 10, 5); c.set_source_rgba(0, 0, 0, 0.45); c.fill()
    c.rectangle(-w * 0.38, -h * 0.74, w * 0.76, h * 0.46); c.set_source_rgba(0.96, 0.92, 0.84, 0.93); c.fill()
    c.select_font_face('DejaVu Serif', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); fs = h * 0.17; c.set_font_size(fs)
    e = c.text_extents(label)
    if e[2] > w * 0.64:
        c.set_font_size(fs * w * 0.64 / e[2]); e = c.text_extents(label)
    c.move_to(-e[2] / 2 - e[0], -h * 0.45); c.set_source_rgb(0.08, 0.07, 0.06); c.show_text(label)
    c.rectangle(-w * 0.3, -h * 0.4, w * 0.6, 3); c.set_source_rgb(0.7, 0.55, 0.28); c.fill()
    c.restore()

def comb(c, x, y, ang, s=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.rectangle(0, -14, 330, 16); c.set_source_rgb(0.05, 0.05, 0.055); c.fill()
    c.set_line_width(3.4); c.set_source_rgb(0.06, 0.06, 0.065)
    for i in range(4, 328, 7): c.move_to(i, 0); c.line_to(i, 44 if i < 190 else 36); c.stroke()
    c.rectangle(0, -14, 330, 4); c.set_source_rgba(1, 1, 1, 0.2); c.fill()
    c.restore()

def wood(top, seed, tone=(0.36, 0.23, 0.12)):
    """A sharp wooden surface from y = top down, as a premultiplied layer."""
    if V: seed = seed + V['k']
    rng = random.Random(seed)
    s, c = new()
    g = cairo.LinearGradient(0, top, 0, H)
    g.add_color_stop_rgb(0, *[min(1, v * 1.25) for v in tone]); g.add_color_stop_rgb(1, *[v * 0.42 for v in tone])
    c.rectangle(0, top, W, H - top); c.set_source(g); c.fill()
    for _ in range(150):
        y = rng.uniform(top, H); x = rng.uniform(-200, W)
        c.move_to(x, y); c.curve_to(x + 200, y + rng.uniform(-6, 6), x + 420, y + rng.uniform(-6, 6), x + rng.uniform(500, 900), y + rng.uniform(-4, 4))
        c.set_source_rgba(0.1, 0.05, 0.02, rng.uniform(0.05, 0.22)); c.set_line_width(rng.uniform(0.8, 3)); c.stroke()
    c.rectangle(0, top, W, 5); c.set_source_rgba(1, 0.9, 0.7, 0.25); c.fill()
    return arr(s)

def finish(img, seed):
    """Lamp glow, vignette, a little film grain, and the warm black-and-gold grade of the site."""
    f = img.astype(np.float32)
    f += blur(np.clip(f - 150, 0, 255), 34) * 0.6
    vig = 1 - 0.5 * (((XX - W / 2) / (W * 0.74)) ** 2 + ((YY - H / 2) / (H * 0.78)) ** 2)
    f *= np.clip(vig, 0.3, 1)[:, :, None]
    f[:, :, 0] *= 0.93; f[:, :, 2] *= 1.04
    f += np.random.default_rng(seed).normal(0, 3.2, (H, W, 1)).astype(np.float32)
    return np.clip(f, 0, 255).astype(np.uint8)

def soft(layer, sigma=0.9):
    return cv2.GaussianBlur(layer, (0, 0), sigma)

def flat(bg, *layers):
    out = np.dstack([bg.astype(np.float32), np.full((H, W), 255, np.float32)])
    for l in layers: out = over(out, l)
    return out[:, :, :3]

def inside(layer, rect, feather=5):
    x, y, w, h = rect
    m = np.zeros((H, W), np.float32); m[y:y + h, x:x + w] = 1
    return layer * cv2.GaussianBlur(m, (0, 0), feather)[:, :, None]

def obj(draw):
    s, c = new(); draw(c); return arr(s)

def shadow_of(layer, dx=14, dy=18, sigma=16, strength=0.55):
    a = layer[:, :, 3] / 255
    a = cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))
    return tint(blur(a, sigma) * strength, (0, 0, 0))


TAN, BROWN, OLIVE, DEEP = (0.78, 0.59, 0.44), (0.6, 0.42, 0.3), (0.84, 0.67, 0.53), (0.42, 0.29, 0.21)
BLACK, DARKBROWN = (0.075, 0.062, 0.055), (0.16, 0.1, 0.065)
SKINS, HAIRS = [TAN, BROWN, OLIVE, DEEP], [BLACK, DARKBROWN, (0.11, 0.085, 0.07)]

def face_front(c, cx, cy, r, skin, hair):
    """A man facing us in soft shapes only: always shown out of focus, as a reflection in the mirror."""
    if V: skin, hair = V['skin'], V['hair']
    c.rectangle(cx - 0.45 * r, cy + 0.6 * r, 0.9 * r, 1.0 * r); c.set_source_rgb(*[v * 0.76 for v in skin]); c.fill()
    cape(c, cx, cy + 0.1 * r, r * 0.9, strip=False)
    for sg in (-1, 1):
        c.save(); c.translate(cx + sg * 0.83 * r, cy + 0.05 * r); c.scale(0.1 * r, 0.2 * r); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*[v * 0.86 for v in skin]); c.fill()
    c.save(); c.translate(cx, cy); c.scale(r * 0.8, r * 1.06); c.arc(0, 0, 1, 0, 7); c.restore()
    g = cairo.LinearGradient(cx - r, 0, cx + r, 0); g.add_color_stop_rgb(0, *[min(1, v * 1.08) for v in skin]); g.add_color_stop_rgb(1, *[v * 0.68 for v in skin]); c.set_source(g); c.fill()
    c.save(); c.translate(cx, cy - r * 0.5); c.scale(r * 0.88, r * 0.68); c.arc(0, 0, 1, 3.142, 6.283); c.restore(); c.set_source_rgb(*hair); c.fill()
    c.rectangle(cx - 0.86 * r, cy - 0.52 * r, 0.14 * r, 0.45 * r); c.rectangle(cx + 0.72 * r, cy - 0.52 * r, 0.14 * r, 0.45 * r); c.fill()
    for ex in (-0.33, 0.33):
        c.save(); c.translate(cx + ex * r, cy - 0.08 * r); c.scale(0.2 * r, 0.09 * r); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(0.12, 0.06, 0.04, 0.6); c.fill()
    c.save(); c.translate(cx + 0.03 * r, cy + 0.22 * r); c.scale(0.09 * r, 0.2 * r); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(0.2, 0.09, 0.05, 0.3); c.fill()
    c.save(); c.translate(cx, cy + 0.56 * r); c.scale(0.24 * r, 0.05 * r); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(0.35, 0.12, 0.08, 0.55); c.fill()

def rounded(c, x, y, w, h, rad):
    c.new_sub_path(); c.arc(x + w - rad, y + rad, rad, -1.571, 0); c.arc(x + w - rad, y + h - rad, rad, 0, 1.571)
    c.arc(x + rad, y + h - rad, rad, 1.571, 3.142); c.arc(x + rad, y + rad, rad, 3.142, 4.712); c.close_path()

def scene(name):
    if name == 'fade':          # back view of a fresh mid fade
        bg = backdrop(3, mirror=(1010, 120, 420, 560))
        return flat(bg, soft(head_back(760, 400, 240, TAN, BLACK, 11, ft=-0.5, fh=0.95, top=0.8)))
    if name == 'how-often':     # the neckline being tidied with clippers
        bg = backdrop(8, lights=12)
        head = soft(head_back(700, 250, 360, BROWN, BLACK, 21, ft=0.15, fh=0.62, top=0.5, n=34000))
        tool = obj(lambda c: clipper(c, 850, 600, 0.5, 2.1))   # runs out of the frame: no hand in the picture
        return flat(bg, head, shadow_of(tool, 10, 14, 10, 0.4) * (head[:, :, 3:4] / 255), soft(tool, 0.7))
    if name == 'taper':         # side close-up: taper at the sideburn and the nape
        bg = backdrop(5, mirror=(1130, 80, 380, 600))
        return flat(bg, soft(head_side(430, 400, 450, OLIVE, DARKBROWN, 31, taper=0.34, top=0.85)))
    if name == 'beard':         # a beard being shaped with a trimmer
        bg = backdrop(14, lights=13)
        head = soft(head_side(560, 330, 430, TAN, BLACK, 41, taper=0.3, fade=(-0.25, 0.6), top=0.6, beard=True))
        tool = obj(lambda c: clipper(c, 430, 500, math.pi - 0.33, 1.6))
        return flat(bg, head, shadow_of(tool, -8, 14, 10, 0.4) * (head[:, :, 3:4] / 255), soft(tool, 0.7))
    if name == 'hair-type':     # close-up of curly hair
        bg = backdrop(9, lights=18)
        return flat(bg, soft(head_back(800, 660, 440, DEEP, BLACK, 51, ft=0.3, fh=0.45, top=1.0, curl=1.0, n=60000), 0.7))
    if name == 'confidence':    # in the chair after the cut, seen from behind, his reflection in the mirror
        mirror = (470, 50, 680, 520)
        bg = backdrop(12, lights=6, mirror=mirror, soft=9)
        lamps = obj(lambda c: bulbs(c, *mirror))
        refl = inside(blur(obj(lambda c: face_front(c, 960, 330, 100, OLIVE, DARKBROWN)), 10) * 0.75, mirror)
        head = soft(head_back(640, 400, 165, OLIVE, DARKBROWN, 62, ft=0.35, fh=0.5, top=0.9))
        def chair(c):
            x, y, w, h = 350, 700, 580, 320
            for ax in (x - 78, x + w + 14):   # chrome arms
                rounded(c, ax, y + 70, 64, 300, 28)
                g = cairo.LinearGradient(ax, 0, ax + 64, 0); g.add_color_stop_rgb(0, 0.75, 0.74, 0.72); g.add_color_stop_rgb(0.5, 0.36, 0.35, 0.34); g.add_color_stop_rgb(1, 0.1, 0.1, 0.1); c.set_source(g); c.fill()
            rounded(c, x, y, w, h, 84)     # leather back
            g = cairo.LinearGradient(x, 0, x + w, 0); g.add_color_stop_rgb(0, 0.34, 0.2, 0.11); g.add_color_stop_rgb(0.3, 0.22, 0.13, 0.07); g.add_color_stop_rgb(1, 0.07, 0.04, 0.025); c.set_source(g); c.fill()
            rounded(c, x + 22, y + 22, w - 44, h, 64); c.set_source_rgba(0.84, 0.7, 0.43, 0.5); c.set_line_width(3); c.stroke()   # piping
            c.move_to(x + 90, y + 12); c.curve_to(x + 200, y + 2, x + 320, y + 2, x + 420, y + 10); c.set_source_rgba(1, 0.9, 0.75, 0.22); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        return flat(bg, refl, lamps, head, soft(obj(chair), 0.9))
    if name == 'face-shape':    # checking the cut in the mirror
        mirror = (640, 60, 760, 640)
        bg = backdrop(17, lights=5, mirror=mirror, soft=8)
        refl = inside(blur(obj(lambda c: face_front(c, 1010, 350, 150, TAN, BLACK)), 13) * 0.85, mirror)
        lamps = obj(lambda c: bulbs(c, *mirror, n=8))
        head = soft(head_back(420, 520, 300, TAN, BLACK, 71, ft=-0.2, fh=0.8, top=0.8), 1.6)
        return flat(bg, refl, lamps, head)
    if name == 'briefing':      # barber and customer talk it through at the mirror before the cut
        mirror = (130, 50, 760, 620)
        bg = backdrop(21, lights=5, mirror=mirror, soft=8)
        def pair(c):   # their reflection: the barber standing behind the seated customer
            bx, by, br = 370, 235, 92
            face_front(c, bx, by, br, OLIVE, BLACK)            # the barber, in a black shirt
            c.move_to(bx - 70, by + 150); c.line_to(bx + 70, by + 150); c.line_to(bx + 112, by + 520); c.line_to(bx - 112, by + 520); c.close_path()   # his apron
            g = cairo.LinearGradient(bx - 110, 0, bx + 110, 0); g.add_color_stop_rgb(0, 0.58, 0.42, 0.23); g.add_color_stop_rgb(1, 0.27, 0.18, 0.09); c.set_source(g); c.fill()
            c.set_source_rgba(0.5, 0.36, 0.2, 0.9); c.set_line_width(10)
            c.move_to(bx - 62, by + 150); c.line_to(bx - 40, by + 96); c.move_to(bx + 62, by + 150); c.line_to(bx + 40, by + 96); c.stroke()
            face_front(c, 610, 405, 112, BROWN, BLACK)         # the customer, caped, in front of him
        refl = inside(blur(obj(pair), 12) * 0.85, mirror)
        lamps = obj(lambda c: bulbs(c, *mirror, n=8))
        head = soft(head_back(1090, 520, 290, BROWN, BLACK, 81, ft=0.45, fh=0.45, top=1.0), 1.2)
        return flat(bg, refl, lamps, head)
    if name == 'clippers':      # clipper and guards on the station
        bg = backdrop(25, lights=14)
        table = wood(430, 3)
        things = obj(lambda c: (clipper(c, 330, 610, -0.1, 1.5), guard(c, 1060, 610, 0.1, 1.25, '1'), guard(c, 1260, 730, -0.12, 1.25, '2'), guard(c, 1440, 590, 0.2, 1.1, '3'), comb(c, 520, 800, -0.04, 1.3)))
        return flat(bg, table, shadow_of(things), soft(things, 0.7))
    if name == 'products':      # tins on the barbershop shelf
        bg = backdrop(28, lights=12, mirror=(980, 40, 500, 330))
        shelf = wood(640, 9, (0.3, 0.19, 0.1))
        gold = (0.78, 0.62, 0.34)
        things = obj(lambda c: (jar(c, 330, 700, 250, 230, (0.1, 0.1, 0.11), gold, 'CLAY'), jar(c, 650, 710, 230, 190, (0.5, 0.33, 0.16), (0.12, 0.12, 0.13), 'WAX'),
                                jar(c, 960, 700, 260, 250, (0.13, 0.2, 0.3), gold, 'POMADE'), jar(c, 1270, 710, 220, 300, (0.86, 0.84, 0.8), (0.1, 0.1, 0.11), 'GEL')))
        return flat(bg, shelf, shadow_of(things, 16, 10, 14, 0.5), soft(things, 0.7))
    raise SystemExit('unknown scene ' + name)

ALL = ['how-often', 'clippers', 'fade', 'face-shape', 'taper', 'products', 'confidence', 'beard', 'hair-type', 'briefing']

if __name__ == '__main__':
    argv = sys.argv[1:]; like = seed = None
    if '--like' in argv: i = argv.index('--like'); like = argv[i + 1]; del argv[i:i + 2]
    if '--seed' in argv: i = argv.index('--seed'); seed = int(argv[i + 1]); del argv[i:i + 2]
    out = pathlib.Path(argv[0]); out.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(argv[1:] or ALL):
        if like:   # a new cover made from an existing scene
            rng = random.Random(f'{name}-{seed}')
            V = dict(k=rng.randrange(1, 9999), skin=rng.choice(SKINS), hair=rng.choice(HAIRS), ft=rng.uniform(-0.18, 0.18), fh=rng.uniform(0.85, 1.15), top=rng.uniform(0.85, 1.1))
        img = finish(scene(like or name), 100 + i)
        cv2.imwrite(str(out / f'{name}.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 88])
        cv2.imwrite(str(out / f'{name}-960.jpg'), cv2.resize(img, (960, 540), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 84])
        cv2.imwrite(str(out / f'{name}-640.jpg'), cv2.resize(img[:, 125:1475], (640, 427), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 84])
        print('painted', name, '(like ' + like + ')' if like else '')
