"""Draws the figure as the app does, with Pillow."""
import math
from PIL import Image, ImageDraw, ImageChops
import rig
from rig import add, dot, norm, trunk

LIGHT = dict(body=(233, 190, 160), far=(214, 170, 141), line=(120, 78, 58), hot=(200, 62, 20), farhot=(182, 62, 28), shorts=(70, 78, 110), farshorts=(58, 65, 94), shoe=(52, 48, 58), hair=(74, 50, 40),
             gear=(140, 128, 122), geartop=(176, 165, 158), gearside=(118, 106, 100), soft=(38, 120, 110), ground=(246, 221, 208), floor=(235, 206, 191), shadow=(214, 180, 163))
SS = 3


class Pen:
    def __init__(self, size, cam, scale, middle, colors):
        self.im = Image.new("RGB", (size[0] * SS, size[1] * SS), colors["ground"]); self.d = ImageDraw.Draw(self.im)
        self.cam, self.scale, self.middle, self.size, self.c = cam, scale * SS, middle, size, colors

    def at(self, p):
        r, u, _ = self.cam
        return (self.size[0] * SS / 2 + (dot(p, r) - self.middle[0]) * self.scale, self.size[1] * SS / 2 - (dot(p, u) - self.middle[1]) * self.scale)

    def depth(self, p): return dot(p, self.cam[2])

    def shape(self, stations, grow=0.0):
        """Outline of a run of circles (point on screen, radius), as polygons."""
        polys = []
        for ((x0, y0), r0), ((x1, y1), r1) in zip(stations, stations[1:]):
            r0, r1 = max(r0 + grow, .5) * self.scale, max(r1 + grow, .5) * self.scale
            d = math.hypot(x1 - x0, y1 - y0)
            if d < 1e-3 or d <= abs(r0 - r1): continue
            a, b = math.atan2(y1 - y0, x1 - x0), math.acos((r0 - r1) / d)
            polys.append([(x0 + r0 * math.cos(a + b), y0 + r0 * math.sin(a + b)), (x1 + r1 * math.cos(a + b), y1 + r1 * math.sin(a + b)),
                          (x1 + r1 * math.cos(a - b), y1 + r1 * math.sin(a - b)), (x0 + r0 * math.cos(a - b), y0 + r0 * math.sin(a - b))])
        circles = [(p, max(r + grow, .5) * self.scale) for p, r in stations]
        return polys, circles

    def fill(self, stations, color, grow=0.0, d=None):
        d = d or self.d
        polys, circles = self.shape(stations, grow)
        for q in polys: d.polygon(q, fill=color)
        for (x, y), r in circles: d.ellipse((x - r, y - r, x + r, y + r), fill=color)

    def clipped(self, mask_of, color, paint):
        """Paint with color, only inside what mask_of draws."""
        a = Image.new("L", self.im.size, 0); mask_of(ImageDraw.Draw(a))
        b = Image.new("L", self.im.size, 0); paint(ImageDraw.Draw(b))
        self.im.paste(color, (0, 0), ImageChops.multiply(a, b)); self.d = ImageDraw.Draw(self.im)


def mixc(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def run(a, b, *stops):
    """Points along a bone with their radius: stops of (t, r)."""
    return [(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)), r) for t, r in stops]


ARM_U = [(0, 5.9), (.22, 5.9), (.55, 5.0), (1, 4.0)]
ARM_F = [(0, 4.0), (.25, 4.6), (.6, 3.7), (1, 2.9)]
LEG_U = [(0, 8.6), (.3, 8.6), (.65, 7.2), (1, 5.4)]
LEG_F = [(0, 5.2), (.28, 5.9), (.6, 4.6), (1, 3.3)]
LINE = 1.1


def bent(a, b, c): return dot(norm(add(b, a, -1)), norm(add(c, b, -1))) < .8
HOLD = {"bar", "low_bar", "bar_wide", "parallel", "rings", "pole", "band_hand", "band_hands"}


def on_top(m, h): return any(k == "bench" and v[0] - 3 < h[0] < v[1] + 3 and -2 < h[1] - v[3] < 5 for k, *v in m["props"])


def arm_depth(pen, a): return (pen.depth(a[0]) + pen.depth(a[1]) * 2 + pen.depth(a[2])) / 4


def near_gear(m, h):
    """Whether a hand holds on to something, so it is drawn as a fist."""
    for k, *v in m["props"]:
        if k in ("rings", "band_hand", "band_hands"): return True
        if k in ("bar", "low_bar") and math.hypot(h[0] - v[0], h[1] - v[1]) < 6: return True
        if k in ("bar_wide", "parallel") and abs(h[1] - v[-1]) < 6: return True
        if k == "pole" and abs(h[0] - v[0]) < 7: return True
    return False


def figure(pen, m, j, hot):
    c = pen.c
    view = pen.cam[2]
    # Muscles that help are a paler shade of the ones that do the work.
    def tone(color, muscle): return color if hot[muscle] == 1 else mixc(color, c["shorts"] if muscle == "glutes" else c["body"], .55)
    def scr(run_): return [(pen.at(p), r) for p, r in run_]
    parts = []

    def strip(base, a, b, stops, way, color):
        """A muscle lying along a bone on the side `way`, inside the limb."""
        if dot(way, view) < -0.75: return
        pts = [(add(p, way, k), r) for (p, r), k in zip(run(a, b, *[(t, r) for t, r, _ in stops]), [k for *_, k in stops])]
        pen.clipped(lambda d: pen.fill(base, 255, d=d), color, lambda d: pen.fill(scr(pts), 255, d=d))

    def shade(stations, color, amount=.16):
        # Light from the upper left: a smaller, lighter copy set toward it.
        lit = mixc(color, (255, 255, 255), amount)
        pen.fill([((x - r * .26 * pen.scale, y - r * .30 * pen.scale), r * .52) for (x, y), r in stations], lit)

    def arm(i):
        s, e, h, way = j["arms"][i]
        far = pen.depth(j["arms"][i][0]) < pen.depth(j["arms"][1 - i][0]) - 8
        skin, heat = (c["far"], c["farhot"]) if far else (c["body"], c["hot"])
        grip = norm(add(h, e, -1))
        up_, fo = scr(run(s, e, *ARM_U)), scr(run(e, h, *ARM_F))
        on_floor = (m["floor"] and h[1] < 6.5 or on_top(m, h)) and grip[1] < -.4
        if on_floor:
            f = j["chest_front"] if abs(j["up"][1]) > .7 else j["up"]
            # On the back the fingers point to the feet.
            if abs(j["up"][1]) <= .7 and j["chest_front"][1] > .5: f = tuple(-x for x in f)
            f = (f[0], 0, f[2]); f = norm(f) if dot(f, f) > .01 else (1, 0, 0)
            if j["up"][1] < -.7: f = norm((-j["chest_front"][0], 0, -j["chest_front"][2]))
            hand = scr([(h, 3.0), (add(h, f, 6), 2.6)])
        elif any(k[0] in HOLD for k in m["props"]) and near_gear(m, h):
            hand = scr([(add(h, grip, -1), 3.4), (add(h, grip, 1.2), 3.9)])
        else:
            hand = scr([(h, 3.0), (add(h, grip, 3.5), 3.5), (add(h, grip, 7), 2.4)])
        def upper():
            pen.fill(up_, skin); shade(up_, skin)
            if "shoulders" in hot: pen.clipped(lambda d: pen.fill(up_, 255, d=d), tone(heat, "shoulders"), lambda d: pen.fill(scr(run(s, e, (-.05, 6.4), (.18, 5.6), (.36, 2.5))), 255, d=d))
            if "triceps" in hot: strip(up_, s, e, [(.25, 3.4, 3.0), (.5, 3.9, 2.8), (.85, 2.6, 2.0)], way, tone(heat, "triceps"))
            if "biceps" in hot: strip(up_, s, e, [(.3, 2.8, 3.0), (.58, 3.7, 2.6), (.9, 2.2, 2.0)], tuple(-v for v in way), tone(heat, "biceps"))
        def fore():
            pen.fill(fo, skin); shade(fo, skin)
            if "forearms" in hot: pen.clipped(lambda d: pen.fill(fo, 255, d=d), tone(heat, "forearms"), lambda d: pen.fill(scr(run(e, h, (.12, 3.2), (.3, 3.9), (.72, 1.8))), 255, d=d))
        if j["fingers"]: hand = scr([(h, 2.6), (h, 2.6)])
        def go():
            pen.fill(hand, c["line"], LINE); pen.fill(up_, c["line"], LINE); pen.fill(fo, c["line"], LINE)
            pen.fill(hand, skin)
            first, last = (upper, fore) if pen.depth(h) >= pen.depth(s) else (fore, upper)
            first()
            if bent(s, e, h): pen.fill((fo if last is fore else up_)[1:], c["line"], LINE * .6)
            last()
        d = (pen.depth(s) + pen.depth(e) * 2 + pen.depth(h)) / 4
        parts.append((d, go))
        if j["fingers"]: parts.append((max(d, pen.depth(h)) + .5, lambda: fingers(i, skin)))

    def fingers(i, skin):
        """A hand with fingers, for exercises of the wrist and hand."""
        h = j["arms"][i][2]; f, t = j["fingers"][i]
        cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
        right = (i == 0) ^ (m["view"] == "front") ^ bool(m["mirror"])
        inside = cross(t, f) if right else cross(f, t)
        bend = math.radians(j["grip"] * (165 if j["grip"] > 0 else 70))
        def finger(k):
            root = add(add(h, f, 7.2), t, (1.5 - k) * 1.75)
            first = add(add(tuple(x * math.cos(bend * .55) for x in f), inside, math.sin(bend * .55)), t, (1.5 - k) * .13 * (1 - max(j["grip"], 0)))
            last = add(tuple(x * math.cos(bend) for x in f), inside, math.sin(bend))
            middle = add(root, first, 3.6 - .5 * abs(k - 1.2))
            return scr([(root, 1.35), (middle, 1.25), (add(middle, last, 3.2 - .5 * abs(k - 1.2)), 1.0)])
        g = max(j["grip"], 0)
        thumb = scr([(add(add(h, f, 2.4), t, 2.2), 1.6), (add(add(add(h, f, 4.6), t, 5.2 - 2.4 * g), inside, 2.4 * g), 1.4), (add(add(add(h, f, 7.0 - .8 * g), t, 6.6 - 6 * g), inside, 3.6 * g), 1.1)])
        palm = scr([(add(h, f, .6), 2.6), (add(add(h, f, 3.4), t, 1.5), 2.6), (add(add(h, f, 6.4), t, 2.2), 1.9), (add(add(h, f, 6.4), t, -2.4), 1.8), (add(add(h, f, 3.4), t, -1.2), 2.6), (add(h, f, .6), 2.6)])
        seen = dot(inside, view) > 0
        def one(q): pen.fill(q, c["line"], .55); pen.fill(q, skin)
        order = [finger(k) for k in sorted(range(4), key=lambda k: pen.depth(add(h, t, 1.5 - k)))]
        for q in ([] if seen else [thumb] + order) + [palm] + (order + [thumb] if seen else []): one(q)

    def leg(i):
        s, k, a, way, toe = j["legs"][i]
        far = pen.depth(s) < pen.depth(j["legs"][1 - i][0]) - 4
        skin, heat, cloth = (c["far"], c["farhot"], c["farshorts"]) if far else (c["body"], c["hot"], c["shorts"])
        th, sh = scr(run(s, k, *LEG_U)), scr(run(k, a, *LEG_F))
        down = norm(add(a, k, -1))
        sole = rig.square(down, toe) if abs(dot(down, toe)) < .95 else (0, 0, 0)
        heel = add(add(a, toe, -3.2), sole, 3.4)
        shoe = scr([(heel, 3.4), (add(add(a, toe, 4), sole, 3.2), 3.7), (add(add(a, toe, 11), sole, 4.2), 2.6)])
        ankle = scr([(a, 3.6), (add(heel, toe, 3), 3.6)])
        def thigh():
            pen.fill(th, skin); shade(th, skin)
            back = tuple(-v for v in way)
            out = tuple(v * (1 if i == 0 else -1) for v in j["hip_side"])
            if "quadriceps" in hot: strip(th, s, k, [(.22, 5.5, 4.2), (.55, 5.4, 3.4), (.94, 3.0, 2.6)], way, tone(heat, "quadriceps"))
            if "hamstrings" in hot: strip(th, s, k, [(.25, 5.2, 4.4), (.6, 4.8, 3.6), (.95, 2.6, 2.6)], back, tone(heat, "hamstrings"))
            if "adductors" in hot: strip(th, s, k, [(.05, 5.0, 4.6), (.4, 4.4, 3.8), (.8, 2.0, 3.0)], tuple(-v for v in out), tone(heat, "adductors"))
            if "abductors" in hot: strip(th, s, k, [(.0, 5.6, 4.0), (.3, 4.6, 3.8), (.62, 2.0, 3.8)], out, tone(heat, "abductors"))
            leg_end = scr(run(s, k, (0, 9.2), (.2, 9.3), (.40, 8.7)))
            pen.fill(leg_end, cloth); shade(leg_end, cloth, .10)
            # Muscles show through the shorts, a shade darker, so the working part is never hidden.
            dim = mixc(heat, cloth, .25)
            if "quadriceps" in hot: strip(leg_end, s, k, [(.18, 5.6, 4.6), (.42, 5.6, 4.0)], way, tone(dim, "quadriceps"))
            if "hamstrings" in hot: strip(leg_end, s, k, [(.22, 5.2, 4.6), (.42, 5.0, 4.2)], back, tone(dim, "hamstrings"))
            if "adductors" in hot: strip(leg_end, s, k, [(.05, 5.0, 4.6), (.42, 4.4, 3.8)], tuple(-v for v in out), tone(dim, "adductors"))
            if "abductors" in hot: strip(leg_end, s, k, [(.0, 5.6, 4.4), (.3, 4.6, 4.4)], out, tone(dim, "abductors"))
            if "glutes" in hot: strip(leg_end, s, k, [(-.12, 7, 4.5), (.1, 6, 4.8), (.24, 2.5, 5)], tuple(-v for v in j["hip_front"]), tone(dim, "glutes"))
        def shin():
            pen.fill(sh, skin); shade(sh, skin)
            if "calves" in hot: strip(sh, k, a, [(.08, 3.0, 2.6), (.3, 4.3, 2.4), (.66, 2.0, 1.6)], tuple(-v for v in way), tone(heat, "calves"))
            pen.fill(ankle, skin); pen.fill(shoe, c["shoe"]); shade(shoe, c["shoe"], .18)
        def go():
            pen.fill(shoe, c["line"], LINE); pen.fill(sh, c["line"], LINE); pen.fill(th, c["line"], LINE)
            first, last = (thigh, shin) if pen.depth(a) >= pen.depth(s) else (shin, thigh)
            first()
            if bent(s, k, a): pen.fill((sh if last is shin else th)[1:], c["line"], LINE * .6)
            last()
        d = (pen.depth(s) + pen.depth(k) * 2 + pen.depth(a)) / 4
        # Between parallel bars the legs are behind the near one.
        if any(x[0] == "parallel" for x in m["props"]) and abs(a[2]) < 14: d = min(d, arm_depth(pen, j["arms"][0]) - .2)
        parts.append((d, go))

    def neck_line():
        n, h, up_ = j["neck"], j["head"], j["crown"]
        return scr([(add(n, j["up"], -3), 5.6), (add(n, up_, 5), 4.9), (add(h, up_, -4), 4.9)])

    def torso():
        rows = [trunk(j, -0.13 + 1.16 * k / 40) for k in range(41)]
        r, u, v = pen.cam
        def oval(row, grow=0.0):
            cc, w, dd, s, f = row
            # An ellipse with half axes w along s and dd along f, and a little thickness along the spine.
            up_ = norm((s[1] * f[2] - s[2] * f[1], s[2] * f[0] - s[0] * f[2], s[0] * f[1] - s[1] * f[0]))
            x, y = pen.at(cc); pts = []
            for q in range(24):
                a = 2 * math.pi * q / 24; dx, dy = math.cos(a), math.sin(a)
                n = tuple(r[i] * dx + u[i] * dy for i in range(3))
                # Support point of the ellipsoid in the direction n of the screen.
                sw, sd, st = w * dot(n, s), dd * dot(n, f), 5.0 * dot(n, up_)
                h = math.sqrt(sw * sw + sd * sd + st * st) or 1e-6
                e = add(add(tuple(si * w * sw / h for si in s), f, dd * sd / h), up_, 5.0 * st / h)
                pts.append((x + (dot(e, r) + dx * grow) * pen.scale, y - (dot(e, u) + dy * grow) * pen.scale))
            return pts
        # The outline of the hips goes behind the legs, so body and thighs run into each other.
        def hips():
            for row in rows[:12]: pen.d.polygon(oval(row, LINE), fill=c["line"])
        parts.append((-800, hips))
        def neck():
            pen.fill(nk, c["body"])
            if "neck" in hot: pen.fill([(q, r * .8) for q, r in nk], tone(c["hot"], "neck"))
        # Leaning away from us the head is behind the chest, and the neck behind the chin.
        away = pen.depth(j["head"]) < pen.depth(trunk(j, .5)[0]) + 1
        if away: parts.append((pen.depth(j["head"]) - .1, lambda: (pen.fill(nk, c["line"], LINE), neck())))
        def go():
            if not away: pen.fill(nk, c["line"], LINE)
            for row in rows[9:]: pen.d.polygon(oval(row, LINE), fill=c["line"])
            if not away: neck()
            for row in rows: pen.d.polygon(oval(row), fill=c["body"])
            def mask(d):
                for row in rows: d.polygon(oval(row), fill=255)
            def patch(color, t0, t1, a0, a1, both=True):
                """A muscle on the trunk's skin: from t0 to t1 along the spine, from a0 to a1 degrees around it (0 = front)."""
                for sgn in ((1, -1) if both else (1,)):
                    cc, w, dd, s, f = trunk(j, (t0 + t1) / 2)
                    toward = math.degrees(math.atan2(dot(s, v) / w, dot(f, v) / dd))
                    centre = (sgn * (a0 + a1) / 2 - toward + 180) % 360 - 180
                    # Out of sight altogether, or its hidden part drawn in to the outline.
                    if abs(centre) - (a1 - a0) / 2 > 84: continue
                    pts = []
                    for q in range(20):
                        a = 2 * math.pi * q / 20
                        sx, sy = math.cos(a), math.sin(a)
                        sx, sy = math.copysign(abs(sx) ** .75, sx), math.copysign(abs(sy) ** .75, sy)
                        t = (t0 + t1) / 2 + (t1 - t0) / 2 * sy; off = centre + sgn * (a1 - a0) / 2 * sx
                        cc, w, dd, s, f = trunk(j, t)
                        A, B = dot(f, v) / dd, dot(s, v) / w
                        mid = math.degrees(math.atan2(B, A)); mid = toward + (mid - toward + 180) % 360 - 180
                        off = toward + off - mid
                        phi = math.radians(mid + min(max(off, -90), 90))
                        pts.append(pen.at(add(add(cc, f, dd * math.cos(phi)), s, w * math.sin(phi))))
                    pen.clipped(mask, color, lambda d: d.polygon(pts, fill=255))
            lit = mixc(c["body"], (255, 255, 255), .14)
            for row in rows[5:37]:
                x, y = pen.at(row[0]); w = abs(row[1] * dot(row[3], r)) + abs(row[2] * dot(row[4], r)); rr = min(w, 9) * .42 * pen.scale
                pen.d.ellipse((x - w * .3 * pen.scale - rr, y - rr - 2 * pen.scale, x - w * .3 * pen.scale + rr, y + rr - 2 * pen.scale), fill=lit)
            # The line of the spine tells the back from the front.
            line = [trunk(j, .16 + .66 * k / 8) for k in range(9)]
            if dot(line[4][4], v) < -.2: pen.d.line([pen.at(add(row[0], row[4], -row[2] * .98)) for row in line], fill=mixc(c["body"], c["line"], .3), width=int(1.1 * pen.scale))
            if "chest" in hot: patch(tone(c["hot"], "chest"), .62, .90, 3, 72)
            if "abdominals" in hot: patch(tone(c["hot"], "abdominals"), .16, .60, -34, 34, False)
            if "lats" in hot: patch(tone(c["hot"], "lats"), .34, .82, 78, 152)
            if "middle back" in hot: patch(tone(c["hot"], "middle back"), .56, .92, 122, 178)
            if "traps" in hot: patch(tone(c["hot"], "traps"), .84, 1.03, 100, 179)
            if "lower back" in hot: patch(tone(c["hot"], "lower back"), .12, .40, 142, 178)
            cloth = [row for row in [trunk(j, -0.13 + .33 * k / 12) for k in range(13)]]
            for row in cloth: pen.d.polygon(oval(row, .5), fill=c["shorts"])
            if "glutes" in hot: patch(tone(mixc(c["hot"], c["shorts"], .2), "glutes"), -.12, .15, 105, 178)
        nk = neck_line()
        mid = trunk(j, .5)[0]
        parts.append((pen.depth(mid) + 1, go))

    def head():
        n, h, f, up_ = j["neck"], j["head"], j["face"], j["crown"]
        skull = scr([(add(h, up_, 1.5), 9.6), (add(add(h, up_, -3.2), f, 1.8), 7.6)])
        nose = scr([(add(add(h, f, 8.2), up_, -1.5), 1.9), (add(add(h, f, 9.6), up_, -3), 1.6)])
        def go():
            for q in (nose, skull): pen.fill(q, c["line"], LINE)
            behind = dot(f, view) < -.15
            if behind: pen.fill(nose, c["body"])
            pen.fill(skull, c["body"])
            if not behind: pen.fill(nose, c["body"])
            shade(skull, c["body"], .12)
            # Hair is a cap on the skull; the part of its edge that is out of sight follows the outline.
            r_, u_, v_ = pen.cam
            axis, across = norm(add(up_, f, -.72)), j["face_side"]
            along = norm((across[1] * axis[2] - across[2] * axis[1], across[2] * axis[0] - across[0] * axis[2], across[0] * axis[1] - across[1] * axis[0]))
            ball = add(h, up_, 1.5); rim = math.radians(74)
            def edge(q):
                w = 2 * math.pi * q / 32
                return add(add(tuple(x * math.cos(rim) for x in axis), across, math.sin(rim) * math.cos(w)), along, math.sin(rim) * math.sin(w))
            ns = [edge(q) for q in range(32)]
            shown = [dot(n_, v_) > 0 for n_ in ns]
            if all(shown): outline = ns
            elif not any(shown): outline = []
            else:
                first = next(q for q in range(32) if shown[q] and not shown[q - 1])
                outline = [ns[(first + q) % 32] for q in range(32) if shown[(first + q) % 32]]
                a0, a1 = (math.atan2(dot(n_, u_), dot(n_, r_)) for n_ in (outline[-1], outline[0]))
                way = (a1 - a0) % (2 * math.pi)
                def rimmed(w): return add(tuple(x * math.cos(w) for x in r_), u_, math.sin(w))
                if dot(rimmed(a0 + way / 2), axis) < math.cos(rim): way -= 2 * math.pi
                outline += [rimmed(a0 + way * q / 12) for q in range(13)]
            top = [skull[0], skull[0]]
            if outline: pen.clipped(lambda d: pen.fill(top, 255, .5, d), c["hair"], lambda d: d.polygon([pen.at(add(ball, n_, 10.4)) for n_ in outline], fill=255))
            elif dot(axis, v_) > 0: pen.fill(top, c["hair"], .5)
            for side in (1, -1):
                eye = norm(add(add(f, across, .36 * side), up_, -.02))
                if dot(eye, v_) > .12: pen.fill([(pen.at(add(ball, eye, 9.0)), 1.15)] * 2, c["line"])
        parts.append((pen.depth(h), go))

    for i in (0, 1): arm(i); leg(i)
    torso(); head()
    return parts


def gear(pen, m, j):
    c, parts = pen.c, []
    def rod(a, b, r=1.9, color=None, depth=None, joined=False):
        s = [(pen.at(a), r), (pen.at(b), r)]
        def go():
            pen.fill(s, c["line"], .5)
            # The rest of a bar in two parts: painted a little way into the first, so no seam shows.
            if joined: s[0] = (pen.at(add(a, norm(add(a, b, -1)), 3)), r)
            pen.fill(s, color or c["gear"])
            pen.fill([((x, y - r * .3 * pen.scale), r * .35) for (x, y), _ in s], mixc(color or c["gear"], (255, 255, 255), .35))
        parts.append((pen.depth(tuple((x + y) / 2 for x, y in zip(a, b))) if depth is None else depth, go))
    def box(x0, x1, y0, y1, z):
        def face(pts, color): pen.d.polygon([pen.at(p) for p in pts], fill=color, outline=c["line"], width=int(.8 * pen.scale))
        def go():
            r, u, v = pen.cam
            zz = z if v[2] > 0 else -z; xx = x1 if v[0] > 0 else x0
            face([(xx, y0, -z), (xx, y1, -z), (xx, y1, z), (xx, y0, z)], c["gearside"])
            face([(x0, y0, zz), (x1, y0, zz), (x1, y1, zz), (x0, y1, zz)], c["gear"])
            face([(x0, y1, -z), (x1, y1, -z), (x1, y1, z), (x0, y1, z)], c["geartop"])
        parts.append((-900, go))
    hands = [a[2] for a in j["arms"]]; ankles = [l[2] for l in j["legs"]]
    facing = m["view"] == "front"
    for k, *v in m["props"]:
        # The near half of a bar passes in front of the body, but behind the arm that holds it.
        held = arm_depth(pen, j["arms"][0]) - .1
        if k in ("bar", "low_bar"):
            rod((v[0], v[1], -42), (v[0], v[1], 0), 2.0)
            rod((v[0], v[1], 0), (v[0], v[1], 42), 2.0, depth=min(held, pen.depth((v[0], v[1], 21))) if near_gear(m, hands[0]) else None, joined=True)
            if k == "low_bar":
                for z in (-42, 42): rod((v[0], -4, z), (v[0], v[1], z), 1.8)
        elif k == "bar_wide": rod((v[0], v[2], 0), (v[1], v[2], 0), 2.0)
        elif k == "parallel":
            for z in (15, -15):
                front = held if z > 0 and near_gear(m, hands[0]) else None
                rod((v[0] - 42, v[1], z), (v[0] + 42, v[1], z), 2.0, depth=front)
                if m["floor"]:
                    for x in (-36, 36): rod((v[0] + x, -4, z), (v[0] + x, v[1], z), 1.6)
        elif k == "bench": box(v[0], v[1], v[2], v[3], 26 if not facing else 16)
        elif k == "wall":
            top = 215
            def go(x=v[0]):
                pts = [pen.at(p) for p in ((x, -4, -48), (x, top, -48), (x, top, 48), (x, -4, 48))]
                pen.d.polygon(pts, fill=mixc(c["ground"], c["gear"], .28)); pen.d.line(pts + pts[:1], fill=mixc(c["ground"], c["gear"], .55), width=int(.9 * pen.scale))
            parts.append((-1000, go))
        elif k == "pole": rod((v[0], -4, 0), (v[0], 215, 0), 2.4)
        elif k == "rings":
            for h in hands:
                top = (h[0] if facing else v[0], v[1], h[2])
                def go(h=h, top=top):
                    pen.fill([(pen.at(top), .7), (pen.at(add(h, (0, 1, 0), 5)), .7)], c["gear"])
                    x, y = pen.at(h); r = 6.5 * pen.scale
                    pen.d.ellipse((x - r, y - r, x + r, y + r), outline=c["line"], width=int(3 * pen.scale)); r -= .5 * pen.scale
                    pen.d.ellipse((x - r, y - r, x + r, y + r), outline=c["geartop"], width=int(2 * pen.scale))
                parts.append((pen.depth(h) + .5, go))
        elif k == "weight":
            def go():
                p = add(j["hip"], (0, -32, 0)); q = add(j["hip"], (0, -42, 0))
                pen.fill([(pen.at(j["hip"]), .7), (pen.at(p), .7)], c["line"]); pen.fill([(pen.at(q), 11), (pen.at(q), 11)], c["line"], .8); pen.fill([(pen.at(q), 11)] * 2, c["gear"]); pen.fill([(pen.at(q), 3)] * 2, c["line"])
            parts.append((pen.depth(j["hip"]) + 12, go))
        elif k.startswith("slider"):
            for q in (hands if k == "slider_hands" else ankles):
                q = (q[0], min(q[1] - 3, 0) - 2, q[2])
                rod(add(q, (-8, 0, 0)), add(q, (8, 0, 0)), 2.2, c["soft"], depth=pen.depth(q) - 5)
        else:
            a, b = {"band": lambda: ((v[0], v[1], 0), (v[2], v[3], 0)), "band_hand": lambda: ((v[0], v[1], 0), hands[0]), "band_hands": lambda: hands,
                    "band_foot": lambda: ((v[0], v[1], 0), ankles[0]), "band_feet": lambda: ankles}[k]()
            rod(a, b, 1.2, c["soft"])
    return parts


def extent(m, moments, cam):
    """What has to fit, on the camera's plane: left, bottom, right, top."""
    xs, ys = [], []
    if m["close"]:
        for j in moments:
            for a in j["arms"]:
                for p, k in ((a[1], 6), (a[2], 15)):
                    x, y = dot(p, cam[0]), dot(p, cam[1]); xs += [x - k, x + k]; ys += [y - k, y + k]
        return min(xs), min(ys), max(xs), max(ys)
    def put(p, r):
        x, y = dot(p, cam[0]), dot(p, cam[1]); xs.extend((x - r, x + r)); ys.extend((y - r, y + r))
    for j in moments:
        put(j["head"], 13); put(j["hip"], 11); put(j["neck"], 9)
        for a in j["arms"]: put(a[1], 6); put(a[2], 10)
        for l in j["legs"]: put(l[1], 7); put(l[2], 8); put(add(l[2], l[4], 12), 4)
    for k, *v in m["props"]:
        if k in ("bar", "low_bar"): put((v[0], v[1], 0), 6)
        elif k == "bar_wide": put((v[0], v[2], 0), 3); put((v[1], v[2], 0), 3)
        elif k == "bench": [put((x, y, z), 1) for x in v[:2] for y in v[2:] for z in ((-26, 26) if m["view"] != "front" else (-16, 16))]
        elif k == "parallel": put((v[0] - 42, v[1], 15), 3); put((v[0] + 42, v[1], -15), 3)
        elif k in ("wall", "pole"): put((v[0], 40, 0), 3)
        elif k in ("band_hand", "band_foot"): put((v[0], v[1], 0), 3)
        elif k == "band": put((v[0], v[1], 0), 3); put((v[2], v[3], 0), 3)
    if m["floor"]: ys.append(-10)
    return min(xs), min(ys), max(xs), max(ys)


def picture(m, moment, moments, hot, size=(300, 260), colors=LIGHT, title=""):
    cam = rig.camera(m["yaw"])
    l, b, r, t = extent(m, moments, cam)
    scale = min(size[0] * .92 / (r - l), size[1] * .9 / (t - b), size[1] / (46 if m["close"] else 105))
    pen = Pen(size, cam, scale, ((l + r) / 2, (b + t) / 2), colors)
    j = moment
    if m["floor"]:
        # A round mat, level in the picture, as far away as the hip where the movement starts.
        x, y = pen.at((lambda h: (h[0], -4, h[2]))(m["poses"][0]["hip"])); x = size[0] * SS / 2; w = (r - l) / 2 + 4
        w, high = w * pen.scale, max(w * .2, 9) * pen.scale
        pts = [(x + w * math.cos(a), y + high * math.sin(a)) for a in [math.pi * 2 * k / 40 for k in range(40)]]
        pen.d.polygon(pts, fill=colors["floor"])
        if m["travel"]:
            # Lines across the way, fixed to the ground, so the ground is seen to pass by.
            gap = abs(m["travel"]) / max(1, round(abs(m["travel"]) / 26))
            def line(d):
                for k in range(-12, 13):
                    at_ = k * gap + j["along"]
                    d.line([pen.at((at_, -4, -60)), pen.at((at_, -4, 60))], fill=255, width=int(1.6 * pen.scale))
            pen.clipped(lambda d: d.polygon(pts, fill=255), mixc(colors["floor"], colors["shadow"], .8), line)
        def down(p): return (p[0], -4, p[2])
        lift = lambda p: max(.35, 1 - p[1] / 150)
        ground = [(down(j["hip"]), 11 * lift(j["hip"])), (down(j["neck"]), 12 * lift(j["neck"])), (down(j["head"]), 9 * lift(j["head"]))]
        runs = [ground] + [[(down(a[0]), 5 * lift(a[0])), (down(a[1]), 4 * lift(a[1])), (down(a[2]), 4 * lift(a[2]))] for a in j["arms"]] + [[(down(a[0]), 8 * lift(a[0])), (down(a[1]), 6 * lift(a[1])), (down(a[2]), 5 * lift(a[2]))] for a in j["legs"]]
        for rr in runs:
            for (p, x), (q, y) in zip(rr, rr[1:]):
                for k in range(9):
                    f = k / 8; c = pen.at(tuple(p[i] + (q[i] - p[i]) * f for i in range(3))); s = (x + (y - x) * f) * pen.scale
                    pen.d.ellipse((c[0] - s, c[1] - s * .32, c[0] + s, c[1] + s * .32), fill=colors["shadow"])
    for _, go in sorted(gear(pen, m, j) + figure(pen, m, j, hot), key=lambda x: x[0]): go()
    im = pen.im.resize(size, Image.LANCZOS)
    if title: ImageDraw.Draw(im).text((6, 4), title, fill=(40, 30, 30))
    return im
