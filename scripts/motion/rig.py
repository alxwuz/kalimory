"""The figure behind the exercise animations: a mannequin posed by where its hands and feet are.

A pose names the hip, the angle of the torso and a target for each hand and foot; elbows and knees follow
by inverse kinematics, so a planted hand stays planted while the body moves. Poses are written flat, as seen in the
picture; depth is filled in (near limbs in front, far limbs behind) and can be set where it matters. The app does the
same sums (ExerciseMotion.kt) and draws the same body (ExerciseFigure.kt; draw.py here): change them together.

Units: the figure stands about 170 tall. x runs right, y runs up, z toward the viewer; the floor is y = 0. Angles are
degrees anticlockwise from "pointing right": a standing torso is 90, lying on the back with the head left is 180.
In a side view the figure looks right (its right side is near); view="front" looks at us.
"""
import math

TORSO, NECK, HEAD = 50.0, 9.0, 11.0
UPPER_ARM, FOREARM = 28.0, 27.0
THIGH, SHIN, FOOT = 42.0, 41.0, 13.0
ARM, LEG = UPPER_ARM + FOREARM, THIGH + SHIN
# Half the distance between the joints.
SHOULDER, HIP = 15.5, 8.0
# The camera looks down on the figure a little.
PITCH = 11.0

PROPS = {
    "floor": 0,        # drawn unless the scene says otherwise
    "bar": 2,          # x, y: a horizontal bar seen end on
    "low_bar": 2,      # x, y: the same on two posts, for a waist-high bar
    "bar_wide": 3,     # x1, x2, y: a horizontal bar seen from the front
    "bench": 4,        # x1, x2, y1, y2: a box
    "wall": 1,         # x
    "pole": 1,         # x
    "rings": 2,        # x, top y: straps from there to each hand
    "band": 4,         # x1, y1, x2, y2: fixed ends; use "band_hand"/"band_foot" for one that follows
    "band_hand": 2,    # x, y: from there to the near hand
    "band_hands": 0,   # from hand to hand
    "band_foot": 2,    # x, y: from there to the near foot
    "band_feet": 0,    # from ankle to ankle
    "slider_hands": 0, # a pad under each hand
    "slider_feet": 0,  # a pad under each foot
    "weight": 0,       # a plate hanging from the hip
    "parallel": 2,     # x, y: parallel bars seen from the side, as a rail through (x, y)
}


def angles(first, second, out=0):
    """A limb by the directions of its two bones instead of where it ends: angles(thigh, shin) or
    angles(upper_arm, forearm), in degrees like everything else (270 = straight down). Its bend is worked out,
    so the elbow=/knee= argument for it is ignored. Good for kneeling, hanging and free limbs.
    out: degrees the whole limb leaves the picture, away from the body in a side view, toward us in a front view."""
    return ("angles", first, second, out)


def pose(hip, torso, hand, foot, *, hand2=None, foot2=None, elbow=1, elbow2=None, knee=1, knee2=None,
         toe=None, toe2=None, head=0, curve=0, hold=0, move=900, flare=None, flare2=None, knee_flare=None, knee_flare2=None,
         tilt=0, twist=0, hip_twist=0, nod=0, look=0, splay=8, palm=None, thumb=None, palm2=None, thumb2=None, grip=0, shrug=0, hip_tilt=0):
    """One key pose. The first four and most of the rest are flat, as seen in the picture.

    hip      (x, y) of the hip (the middle of both), or (x, y, z)
    torso    angle from hip to shoulders
    hand     (x, y) of the near hand (the hand on the right of the picture when facing us), or (x, y, z); hand2 the
             far one. Without hand2 both do the same. z left out: as wide as the shoulders in a side view, level with
             the body when facing us. In a side view near is +z, far is -z: a wide grip is z=28 and, for hand2, z=-28.
    foot     (x, y) or (x, y, z) of the near ankle, and foot2 of the far one. z left out: as wide as the hips.
             A straddle in a side view is foot=(x, y, 45), foot2=(x, y, -45); feet together is z=3 and z=-3.
    elbow    which way it bends: 1 or -1 (1 = to the left of the way from shoulder to hand); knee the same
             for the way from hip to ankle
    flare    degrees the elbow turns from that direction out of the picture: away from the body in a side view, toward us
             when facing us. 0 = tucked in the plane of the picture, 90 = straight out. Default 25 in a side view, 0 facing us.
             knee_flare the same (default 8): 30-45 for a plie or a deep squat with the knees out.
    toe      angle the foot points from the ankle in the picture; None = square to the shin, the way the knee points
             (toward us when facing us). splay turns the feet out, in degrees.
    head     degrees the neck tilts from the torso line, in the picture; nod tilts it forward (chin to chest) or back (-),
             look turns the face to the near side (+) or the far side (-)
    curve    how far the middle of the spine bows, to the left of the way from hip to shoulders when positive
    tilt     degrees the torso leans out of the picture, toward us when positive
    hip_tilt degrees the pelvis tips sideways while the back stays upright: the near hip (the right one facing us) up when positive
    shrug    how far the shoulders ride up toward the ears (+) or are pulled down (-): about 5 either way
    twist    degrees the shoulders turn against the picture: the near shoulder (the right one facing us) comes forward
             when positive; hip_twist the same for the hips
    palm     only for exercises of the hands: the way the fingers point, (x, y, z), and thumb the way the thumb points, square
             to it. Draws a hand with fingers and a wrist that bends. palm2, thumb2 for the far hand; left out they
             mirror the near one (z in a side view, x facing us). grip closes the fingers: 0 open, 1 a fist, below 0 bent back.
    hold     milliseconds to stay here; move = milliseconds to travel to the next pose. A pose in the middle of a
             movement with hold=0 is passed through without stopping.
    """
    chord = chord_of(curve)
    def place(limb, side, root, one, other):
        if limb[0] != "angles":
            return limb, side
        turn = (limb[2] - limb[1] + 180) % 360 - 180
        end = polar(polar(root, limb[1], one), limb[2], other)
        flat = math.cos(math.radians(limb[3]))
        reach = math.dist(end, root)
        return (root[0] + (end[0] - root[0]) * flat, root[1] + (end[1] - root[1]) * flat, ("out", reach * math.sin(math.radians(limb[3])))), (1 if turn < 0 else -1)
    neck = polar(hip, torso, chord)
    elbow2 = elbow if elbow2 is None else elbow2
    knee2 = knee if knee2 is None else knee2
    raw = [isinstance(h, tuple) and h[0] == "angles" for h in (hand, hand2 or hand, foot, foot2 or foot)]
    same_foot = foot2 is None
    hand2, foot2 = hand2 or (hand if raw[0] else hand[:2]), foot2 or (foot if raw[2] else foot[:2])
    if len(hand) == 3 and hand[0] != "angles" and len(hand2) == 2 and hand2 == hand[:2]: hand2 = (*hand2, ("mirror", hand[2]))
    if len(foot) == 3 and foot[0] != "angles" and len(foot2) == 2 and foot2 == foot[:2]: foot2 = (*foot2, ("mirror", foot[2]))
    hands = [place(hand, elbow, neck, UPPER_ARM, FOREARM), place(hand2, elbow2, neck, UPPER_ARM, FOREARM)]
    feet = [place(foot, knee, hip, THIGH, SHIN), place(foot2, knee2, hip, THIGH, SHIN)]
    flares = [flare, flare if flare2 is None else flare2, knee_flare, knee_flare if knee_flare2 is None else knee_flare2]
    return dict(fingers=(palm, thumb, palm2, thumb2), grip=grip, hip=hip, torso=torso, head=head, curve=curve, hold=hold, move=move, tilt=tilt, twist=twist, hip_twist=hip_twist,
                nod=nod, look=look, splay=splay, shrug=shrug, hip_tilt=hip_tilt, hands=[h for h, _ in hands], feet=[f for f, _ in feet], free=raw,
                sides=[s for _, s in hands + feet], flares=flares, toes=[toe, toe if toe2 is None and same_foot else toe2])


def motion(*poses, props=(), view="side", loop="back", floor=True, yaw=None, mirror=False, close=False,
           travel=0, steps=False, still=None):
    """An animation. loop: "back" plays the poses forward then back again; "round" goes from the last to the first.

    yaw      where we look from: 0 = square on, positive = more from the front of a figure in a side view (we see its
             chest), negative = more from behind (its back). Default 28 in a side view, 20 facing us. Up to 60 when the
             movement needs it (a straddle, a wide grip); keep it small when the side line is the point.
    travel   how far one repetition carries the body along x, for loop="round". Give the poses as they stand on the
             ground they cross, so a planted hand or foot keeps its coordinates; the first pose comes again that much
             further on. The camera goes along and marks on the floor pass by.
    steps    hands and feet that move are walking, on the floor or up a wall: they lift off, move on and are set down.
             Always so with travel. Give a pose with the limb in the air between two places.
    still    which pose stands for the exercise in lists, counted from 0; left out, the one furthest from the first
    close    frame the hands and forearms instead of the whole figure
    mirror   the figure looks left in a side view, or away from us (we see its back) when view="front"
    """
    assert view in ("side", "front") and loop in ("back", "round")
    for p in props:
        assert p[0] in PROPS and len(p) - 1 == PROPS[p[0]], f"bad prop {p}"
    facing = view == "front"
    out = []
    for p in poses:
        p = {k: list(v) if isinstance(v, list) else v for k, v in p.items()}
        x, y, *z = p["hip"]
        p["hip"] = (x, y, z[0] if z else 0.0)
        for key, half in (("hands", SHOULDER), ("feet", HIP)):
            ends = []
            for i, end in enumerate(p[key]):
                s = 1 if i == 0 else -1
                z = end[2] if len(end) == 3 else None
                middle = 0.0
                if z is None: z = p["hip"][2] if facing else s * half
                elif isinstance(z, tuple):
                    if z[0] == "out": z = p["hip"][2] + (z[1] if facing else s * z[1])
                    else: z = z[1] if facing else -z[1]
                ends.append((end[0], end[1], z))
            p[key] = ends
        bends = []
        for k, (side, flare) in enumerate(zip(p["sides"], p["flares"])):
            if flare is None: flare = 0 if facing else (25 if k < 2 else 8)
            bends.append(flare if side == 1 else 180 - flare)
        p["elbows"], p["knees"] = bends[:2], bends[2:]
        out.append(p)
    # Hands with fingers: all poses of a motion have them or none.
    if any(p["fingers"][0] for p in out):
        for p in out:
            palm, thumb, palm2, thumb2 = p.pop("fingers")
            other = (lambda v: (-v[0], v[1], v[2])) if facing else (lambda v: (v[0], v[1], -v[2]))
            p["fingers"] = [tuple(map(float, v)) for v in (palm, thumb, palm2 or other(palm), thumb2 or other(thumb))]
    else:
        for p in out: p["fingers"] = None
    assert not travel or loop == "round"
    m = dict(still=still, travel=travel, steps=steps or travel != 0, close=close, view=view, loop=loop, floor=floor, props=[list(p) for p in props], poses=out, mirror=mirror,
             yaw=(20 if facing else 28) if yaw is None else yaw)
    # A limb placed by angles in one pose and by its end in another travels between the places it really reaches.
    for k in range(4):
        if len({p["free"][k] for p in out}) > 1:
            for p in out:
                if p["free"][k]:
                    end = solve(p, m)["arms" if k < 2 else "legs"][k % 2][2]
                    p["hands" if k < 2 else "feet"][k % 2] = end
                    p["free"] = [f and n != k for n, f in enumerate(p["free"])]
    return m


def polar(origin, angle, length):
    a = math.radians(angle)
    return (origin[0] + math.cos(a) * length, origin[1] + math.sin(a) * length)


def rolled(ankle, toe, to):
    """Where the ankle goes when the foot turns from pointing at `toe` to pointing at `to` over its own ball, as when the heel lifts."""
    def ball(angle):
        t = math.radians(angle)
        # Ten along the foot and a sole's thickness below it, as the foot is drawn.
        return math.cos(t) * 10 + math.sin(t) * 3.5, math.sin(t) * 10 - math.cos(t) * 3.5
    (x, y), (u, v) = ball(toe), ball(to)
    return ankle[0] + x - u, ankle[1] + y - v


def chord_of(curve):
    return 2 * math.sqrt(max((TORSO / 2) ** 2 - abs(curve) ** 2 * 0.9, 1))


def add(a, b, k=1.0): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def norm(a):
    n = math.sqrt(dot(a, a)) or 1e-6
    return (a[0] / n, a[1] / n, a[2] / n)
def square(a, u): return norm(add(a, u, -dot(a, u)))
def flat(deg): r = math.radians(deg); return (math.cos(r), math.sin(r), 0.0)
def turn(a, b, deg):
    r = math.radians(deg); return add(tuple(v * math.cos(r) for v in a), b, math.sin(r))

Z = (0.0, 0.0, 1.0)


def solve(p, m):
    """Every joint of a pose in space, with the directions the body faces."""
    facing, back = m["view"] == "front", -1 if m.get("mirror") else 1
    chord = chord_of(p["curve"])
    tilt = math.radians(p["tilt"])
    a = flat(p["torso"])
    up = norm((a[0] * math.cos(tilt), a[1] * math.cos(tilt), math.sin(tilt)))
    if facing:
        side = flat(p["torso"] - 90); front = square(tuple(v * back for v in Z), up)
    else:
        front = tuple(v * back for v in flat(p["torso"] - 90)); side = square(Z, up)
    hip = p["hip"]
    neck = add(hip, up, chord)
    bow = tuple(v * p["curve"] for v in flat(p["torso"] + 90))
    lean = math.degrees(math.atan2(-p["curve"] * 2, chord / 2)) if p["curve"] else 0
    crown_dir = flat(p["torso"] + lean * 0.8 + p["head"])
    crown_dir = norm(add(add((crown_dir[0] * math.cos(tilt), crown_dir[1] * math.cos(tilt), math.sin(tilt)), front, math.tan(math.radians(p["nod"]))), (0, 0, 0)))
    chest_side, chest_front = turn(side, front, p["twist"]), turn(front, tuple(-v for v in side), p["twist"])
    hip_side, hip_front = turn(side, front, p["hip_twist"]), turn(front, tuple(-v for v in side), p["hip_twist"])
    face = turn(chest_front, chest_side, p["look"])
    head = add(neck, crown_dir, NECK + HEAD)
    out = dict(hip=hip, neck=neck, bow=bow, head=head, up=up, crown=crown_dir, face=square(face, crown_dir), face_side=turn(chest_side, tuple(-v for v in chest_front), p["look"]),
               chest_side=chest_side, chest_front=chest_front, hip_side=hip_side, hip_front=hip_front, arms=[], legs=[])
    for i in (0, 1):
        s = 1 if i == 0 else -1
        shoulder, socket = add(add(neck, chest_side, SHOULDER * s), up, p["shrug"]), add(hip, turn(hip_side, up, p["hip_tilt"]), HIP * s)
        outward = Z if facing else (0, 0, s)
        def limb(root, middle, target, free, first, second, bend):
            t = add(root, add(target, middle, -1)) if free else target
            return reach(root, t, first, second, bend, outward, up)
        elbow, hand, arm_bend = limb(shoulder, neck, p["hands"][i], p["free"][i], UPPER_ARM, FOREARM, p["elbows"][i])
        knee, ankle, leg_bend = limb(socket, hip, p["feet"][i], p["free"][2 + i], THIGH, SHIN, p["knees"][i])
        shin = norm(add(ankle, knee, -1))
        toe = p["toes"][i]
        if toe is None:
            # Square to the shin, the way the knee points; facing us, forward.
            point = square(hip_front if facing else leg_bend, shin)
            # Facing us a foot on the floor lies flat, whichever way the shin leans.
            if facing and m.get("floor") and ankle[1] < 5.5 and math.hypot(hip_front[0], hip_front[2]) > .3: point = norm((hip_front[0], 0, hip_front[2]))
        else:
            point = flat(toe)
        point = norm(add(point, tuple(v * s for v in hip_side) if facing else outward, math.tan(math.radians(p["splay"]))))
        out["arms"].append((shoulder, elbow, hand, arm_bend))
        out["legs"].append((socket, knee, ankle, leg_bend, point))
    out["fingers"], out["grip"], out["along"] = None, p["grip"], p.get("along", 0)
    if p["fingers"]:
        out["fingers"] = [(norm(p["fingers"][2 * i]), square(p["fingers"][2 * i + 1], norm(p["fingers"][2 * i]))) for i in (0, 1)]
    return out


def reach(a, b, first, second, bend, outward, up):
    """The joint between a and b. bend turns it around the limb: 0 = left of the way from a to b, 180 = right, 90 = outward."""
    d = add(b, a, -1)
    length = math.sqrt(dot(d, d)) or 1e-6
    u = tuple(v / length for v in d)
    r = min(max(length, abs(first - second) + 0.01), first + second - 0.01)
    left = norm((-u[1], u[0], 0)) if math.hypot(u[0], u[1]) > 0.05 else up
    c, s = math.cos(math.radians(bend)), math.sin(math.radians(bend))
    way = square(add(tuple(v * c for v in left), outward, s), u)
    along = (first ** 2 - second ** 2 + r ** 2) / (2 * r)
    off = math.sqrt(max(first ** 2 - along ** 2, 0))
    return add(add(a, u, along), way, off), add(a, u, r), way


def camera(yaw, pitch=PITCH):
    y, t = math.radians(yaw), math.radians(pitch)
    return ((math.cos(y), 0, -math.sin(y)), (-math.sin(y) * math.sin(t), math.cos(t), -math.cos(y) * math.sin(t)),
            (math.sin(y) * math.cos(t), math.sin(t), math.cos(y) * math.cos(t)))


# Along the spine from the hip (0) to the neck (1): half width, half depth.
TRUNK = [(-0.13, 7.5, 6.5), (-0.04, 11.4, 8.8), (0.08, 12.2, 9.4), (0.22, 11.4, 8.4), (0.38, 10.6, 7.6), (0.55, 12.4, 8.6), (0.72, 14.6, 9.8), (0.86, 14.8, 8.8), (0.95, 12.0, 7.0), (1.03, 7.0, 5.4)]

def trunk(j, t):
    """Middle, half width, half depth and the directions of the body's slice at t."""
    for (t0, w0, d0), (t1, w1, d1) in zip(TRUNK, TRUNK[1:]):
        if t <= t1: break
    k = min(max((t - t0) / (t1 - t0), 0), 1); k = k * k * (3 - 2 * k)
    h, n, b = j["hip"], j["neck"], j["bow"]
    mid = add(tuple((x + y) / 2 for x, y in zip(h, n)), b, 2)
    c = tuple((1 - t) ** 2 * h[i] + 2 * t * (1 - t) * mid[i] + t * t * n[i] for i in range(3))
    u = norm(tuple(2 * (1 - t) * (mid[i] - h[i]) + 2 * t * (n[i] - mid[i]) for i in range(3)))
    g = min(max(t, 0), 1)
    s = square(tuple(j["hip_side"][i] * (1 - g) + j["chest_side"][i] * g for i in range(3)), u)
    f = tuple(j["hip_front"][i] * (1 - g) + j["chest_front"][i] * g for i in range(3))
    f = norm(add(add(f, u, -dot(f, u)), s, -dot(f, s)))
    return c, w0 + (w1 - w0) * k, d0 + (d1 - d0) * k, s, f


GROUND = 14


def step(x, y, t, wall=None):
    """A hand or foot on its way across the floor: it comes up before it moves on, and is over its place before it comes down.
    Up a wall it leaves the wall first in the same way."""
    over, up = t, t
    if wall is not None and min(x[1], y[1]) >= GROUND:
        off, on = abs(x[0] - wall) < GROUND and abs(y[0] - wall) > abs(x[0] - wall) + 1, abs(y[0] - wall) < GROUND and abs(x[0] - wall) > abs(y[0] - wall) + 1
        if off: over, up = math.sin(t * math.pi / 2), t ** 1.8
        elif on: over, up = 1 - math.cos(t * math.pi / 2), 1 - (1 - t) ** 1.8
        return (x[0] + (y[0] - x[0]) * over, x[1] + (y[1] - x[1]) * up, x[2] + (y[2] - x[2]) * t)
    if x[1] < GROUND and y[1] > x[1] + 1: over, up = t ** 1.8, math.sin(t * math.pi / 2)
    elif y[1] < GROUND and x[1] > y[1] + 1: over, up = 1 - (1 - t) ** 1.8, 1 - math.cos(t * math.pi / 2)
    return (x[0] + (y[0] - x[0]) * over, x[1] + (y[1] - x[1]) * up, x[2] + (y[2] - x[2]) * over)


def mix(a, b, t, m):
    """Between two poses, t from 0 to 1.

    A planted hand or foot stays where it is. One that travels swings around its shoulder or hip, so a straight
    leg stays straight on its way up; a swing of about half a turn goes past the front of the body. An elbow or knee
    that bends the other way in the next pose turns there through the outside.
    """
    def num(x, y): return x + (y - x) * t
    def pt(x, y): return tuple(num(p, q) for p, q in zip(x, y))
    def ang2(x, y, u): return x + ((y - x + 180) % 360 - 180) * u
    def ang(x, y): return ang2(x, y, t)
    near = a if t < 0.5 else b
    out = {k: num(a[k], b[k]) for k in ("head", "curve", "tilt", "twist", "hip_twist", "nod", "look", "splay", "grip", "shrug", "hip_tilt")}
    out["fingers"] = a["fingers"] and [pt(x, y) for x, y in zip(a["fingers"], b["fingers"])]
    out.update(hip=pt(a["hip"], b["hip"]), torso=ang(a["torso"], b["torso"]), free=near["free"],
               elbows=[num(x, y) for x, y in zip(a["elbows"], b["elbows"])], knees=[num(x, y) for x, y in zip(a["knees"], b["knees"])],
               toes=[None if x is None or y is None else ang(x, y) for x, y in zip(a["toes"], b["toes"])])
    facing, back = m["view"] == "front", 180 if m["mirror"] else 0

    def travel(x, y, from_, to, root, side, half):
        if math.hypot(x[0] - y[0], x[1] - y[1]) < 1.5:
            return pt(x, y)
        if m.get("steps"): return step(x, y, t, next((p[1] for p in m["props"] if p[0] == "wall"), None))
        first = math.degrees(math.atan2(x[1] - from_[1], x[0] - from_[0]))
        last = math.degrees(math.atan2(y[1] - to[1], y[0] - to[0]))
        turn = (last - first + 180) % 360 - 180
        if abs(turn) > 150:
            front = (180 if side == 1 else 0) if facing else ang2(a["torso"], b["torso"], 0.5) - 90 + back
            if math.cos(math.radians(first + turn / 2 - front)) < 0:
                turn -= math.copysign(360, turn)
        # The limb keeps its length in space: what it reaches out of the picture it gives up in it.
        beside = 0 if facing else half * (1 if side == 0 else -1)
        deep, deep_to = x[2] - a["hip"][2] - beside, y[2] - b["hip"][2] - beside
        length = num(math.hypot(x[0] - from_[0], x[1] - from_[1], deep), math.hypot(y[0] - to[0], y[1] - to[1], deep_to))
        length = math.sqrt(max(length ** 2 - num(deep, deep_to) ** 2, 0))
        end = polar(root, first + turn * t, length)
        # A foot jumping back skims the floor; it does not swing through it.
        return (end[0], max(end[1], min(4, x[1], y[1])) if m["floor"] else end[1], num(x[2], y[2]))

    def neck_of(p): return polar(p["hip"], p["torso"], chord_of(p["curve"]))
    neck = neck_of(out)
    out["hands"] = [travel(a["hands"][i], b["hands"][i], neck_of(a), neck_of(b), neck, i, SHOULDER) for i in (0, 1)]
    out["feet"] = [travel(a["feet"][i], b["feet"][i], a["hip"], b["hip"], out["hip"], i, HIP) for i in (0, 1)]
    return out


def path(m):
    """The moves of one repetition: (from, to, hold, move, speed at the start, speed at the end)."""
    ps = m["poses"]; n = len(ps)
    if n < 2: return []
    if m["loop"] == "round":
        moves = [(ps[i], ps[i + 1] if i + 1 < n else moved(ps[0], m["travel"]), ps[i]["move"]) for i in range(n)]
        turns = set()
    else:
        moves = [(ps[i], ps[i + 1], ps[i]["move"]) for i in range(n - 1)] + [(ps[i], ps[i - 1], ps[i - 1]["move"]) for i in range(n - 1, 0, -1)]
        turns = {id(ps[0]), id(ps[-1])}
    # Passing through a pose without a hold keeps moving; a hold or the end of the movement brings the body to rest.
    def speed(p): return 0.0 if p["hold"] > 0 or id(p) in turns else 1.0
    return [(a, b, a["hold"], move, speed(a), speed(b)) for a, b, move in moves]


def moved(p, x):
    """The same pose, further along the floor."""
    if not x: return p
    on = lambda v: (v[0] + x, v[1], v[2])
    return dict(p, hip=on(p["hip"]), hands=[on(v) for v in p["hands"]], feet=[on(v) for v in p["feet"]])


def key_poses(m):
    """The poses as the camera sees them, which travels along."""
    out, t, d = [], 0, duration(m) or 1
    for p in m["poses"]:
        out.append(dict(moved(p, -m["travel"] * t / d), along=-m["travel"] * t / d)); t += p["hold"] + p["move"]
    return out


def ease(t, start, end):
    """Smooth from rest to rest, or running on at either end."""
    return start * (t ** 3 - 2 * t ** 2 + t) + (3 * t ** 2 - 2 * t ** 3) + end * (t ** 3 - t ** 2)


def at(m, millis):
    """The joints at a moment of the repetition."""
    moves = path(m)
    if not moves: return solve(m["poses"][0], m)
    whole = sum(h + v for _, _, h, v, *_ in moves)
    left = millis % whole
    along = -m["travel"] * left / whole
    for a, b, hold, move, s, e in moves:
        if left < hold: return solve(dict(moved(a, along), along=along), m)
        left -= hold
        if left < move: return solve(dict(moved(mix(a, b, ease(left / move, s, e), m), along), along=along), m)
        left -= move
    return solve(m["poses"][0], m)


def duration(m): return sum(h + v for _, _, h, v, *_ in path(m))


def problems(name, m):
    """What is wrong with a motion, in words; empty when nothing is."""
    bad = []
    if not 1 <= len(m["poses"]) <= (32 if m["steps"] else 8):
        bad.append("has too many poses, or none")
    for i, p in enumerate(m["poses"]):
        if p["move"] < 80:
            bad.append(f"pose {i}: no time to travel to the next")
        s = solve(p, m)
        for k in (0, 1):
            for what, start, middle, target, free, most in (("hand", s["arms"][k][0], s["neck"], p["hands"][k], p["free"][k], ARM), ("foot", s["legs"][k][0], s["hip"], p["feet"][k], p["free"][2 + k], LEG)):
                d = most if free else math.dist(target, start)
                if d > most + 3:
                    bad.append(f"pose {i}: {what}{k + 1} is {d - most:.0f} out of reach")
        if m["floor"]:
            low = {"hip": s["hip"][1] - 8, "head": s["head"][1] - HEAD + 2, "knee": min(l[1][1] for l in s["legs"]) - 3,
                   "elbow": min(a[1][1] for a in s["arms"]) - 2, "hand": min(a[2][1] for a in s["arms"]), "ankle": min(l[2][1] for l in s["legs"]) - 1,
                   "toe": min(l[2][1] + l[4][1] * 12 for l in s["legs"]) + 1}
            for part, y in low.items():
                if y < -5:
                    bad.append(f"pose {i}: {part} is {-y:.0f} under the floor")
    return [f"{name}: {b}" for b in bad]



