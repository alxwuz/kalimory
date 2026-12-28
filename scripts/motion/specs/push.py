"""Animations: the push group."""
import math

import rig
from rig import angles, motion, pose, polar

LEG = 83.0


def meet(a, ra, b, rb, side):
    """The point ra from a and rb from b; side +1 = to the left of the way from a to b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    far = math.hypot(dx, dy)
    d = min(max(far, abs(ra - rb) + 0.01), ra + rb - 0.01)
    ux, uy = dx / far, dy / far
    k = (ra * ra - rb * rb + d * d) / (2 * d)
    h = math.sqrt(max(ra * ra - k * k, 0))
    return (a[0] + ux * k - uy * h * side, a[1] + uy * k + ux * h * side)


def heading(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


# ---------------------------------------------------------------- shapes
def plank(th, x, *, y=2, z=20, z2=None, x2=None, ankle=(0, 9), toe=-65, feet=5, flare=45, **kw):
    """Straight from head to heels on the toes, the body at th degrees; hands at (x, y), z either side."""
    kw.setdefault("elbow", -1)
    kw.setdefault("nod", -8)
    z2 = -z if z2 is None else z2
    return pose(polar(ankle, th, LEG), th, (x, y, z), (ankle[0], ankle[1], feet),
                hand2=(x if x2 is None else x2, y, z2), foot2=(ankle[0], ankle[1], -feet), toe=toe, toe2=toe, flare=flare, **kw)


def knees(th, x, *, z=20, x2=None, flare=45, **kw):
    """Straight from head to knees, knees on the floor, shins lying back."""
    kw.setdefault("elbow", -1)
    kw.setdefault("nod", -8)
    return pose(polar((0, 7), th, 42), th, (x, 2, z), angles(th + 180, 180), hand2=(x if x2 is None else x2, 2, -z),
                toe=186, flare=flare, **kw)


# ---------------------------------------------------------------- push
def wall_push(th, **kw):
    return plank(th, 94, y=118, z=20, ankle=(0, 4), toe=0, feet=7, flare=40, nod=0, **kw)


def wide(th, shift, *, x=126, hand_z=43, y=2, ankle=(0, 9), over=0, **kw):
    """A wide push-up: the chest moves `shift` to the near (+) or far (-) hand while the feet stay."""
    tilt = math.degrees(math.asin(max(-1, min(1, shift * 0.76 / 50))))
    # A little nearer than the length of the legs, as the hips move sideways too.
    hip = polar(ankle, th, LEG - 1.2)
    return pose((hip[0], hip[1], shift * 0.15 + over), th, (x, y, hand_z), (ankle[0], ankle[1], 10), hand2=(x, y, -hand_z),
                foot2=(ankle[0], ankle[1], -10), toe=-65, toe2=-65, elbow=-1, tilt=tilt,
                flare=55 if shift > 0 else 40, flare2=55 if shift < 0 else 40, nod=-8, **kw)


def back_hand(hip, th, z=-3):
    """A point on the small of the back."""
    p = polar(polar(hip, th, 15), th + 90, 10)
    return (p[0], p[1], z)


def one_hand(th, x, *, y=2, z=8, ankle=(0, 9), feet=28, **kw):
    """A plank on the near hand, the other resting on the lower back, feet wide."""
    hip = polar(ankle, th, LEG)
    return pose(hip, th, (x, y, z), (ankle[0], ankle[1], feet), hand2=back_hand(hip, th),
                foot2=(ankle[0], ankle[1], -feet), elbow=-1, elbow2=1, toe=-65, toe2=-65, flare=22, flare2=75, nod=-8, **kw)


# Leaning far forward the feet stand on their toes.
TIPTOE = (9.5, 10.5)

PUSH = {
    "push.wall": motion(
        wall_push(72.4, hold=350, move=1300),
        wall_push(56.5, hold=300, move=1000),
        props=[("wall", 98)], yaw=30,
    ),
    "push.incline": motion(
        plank(41.4, 100, y=42, hold=350, move=1300),
        plank(21.0, 100, y=42, hold=300, move=1000),
        props=[("bench", 95, 134, 0, 40)], yaw=34,
    ),
    "push.knee": motion(
        knees(33.0, 79, hold=350, move=1300),
        knees(8.5, 79, hold=300, move=1000),
        yaw=34,
    ),
    "push.full": motion(
        plank(21.1, 124, hold=350, move=1300),
        plank(4.2, 124, hold=300, move=1000),
        yaw=34,
    ),
    # Thumbs and first fingers touching under the chest, elbows brushing the ribs.
    "push.diamond": motion(
        plank(19.8, 113, z=4.5, flare=18, hold=350, move=1400),
        plank(5.0, 113, z=4.5, flare=24, hold=350, move=1000),
        yaw=48,
    ),
    "push.decline": motion(
        plank(3.6, 133, ankle=(0, 49), toe=-55, hold=350, move=1400),
        plank(-12.0, 133, ankle=(0, 49), toe=-55, hold=300, move=1000),
        props=[("bench", -30, 12, 0, 40)], yaw=34,
    ),
    # Wide hands, seen from well round to the front: down to one side, up, down to the other.
    "push.archer": motion(
        wide(18.0, 0, hand_z=45, hold=250, move=1400),
        wide(4.6, 24, hand_z=45, hold=350, move=1000),
        wide(18.0, 0, hand_z=45, hold=150, move=1400),
        wide(4.6, -24, hand_z=45, hold=350, move=1000),
        loop="round", yaw=62,
    ),
    # Down to one side, then across without coming up, and press up only from the other end.
    "push.typewriter": motion(
        wide(18.0, 0, hand_z=45, hold=300, move=1200),
        wide(4.4, 24, hand_z=45, hold=300, move=900),
        wide(4.0, 0, hand_z=45, move=900),
        wide(4.4, -24, hand_z=45, hold=300, move=1100),
        loop="round", yaw=62,
    ),
    # Shoulders roll forward past the hands on the toes, then stay there down and up.
    "push.pseudo_planche": motion(
        plank(18.6, 108, z=17, flare=15, ankle=rig.rolled(TIPTOE, -102, -55), toe=-55, hold=300, move=900),
        plank(16.9, 108, z=17, flare=15, ankle=TIPTOE, toe=-102, curve=4, hold=300, move=1400),
        plank(4.4, 108, z=17, flare=18, ankle=TIPTOE, toe=-102, curve=3, hold=300, move=1100),
        plank(16.9, 108, z=17, flare=15, ankle=TIPTOE, toe=-102, curve=4, hold=300, move=900),
        loop="round", yaw=28,
    ),
    "push.one_arm": motion(
        one_hand(21.1, 123, hold=450, move=1600),
        one_hand(4.6, 123, hold=300, move=1100),
        yaw=40,
    ),
}


# ---------------------------------------------------------------- vertical push
def pike(hip, torso, x, *, y=2, z=17, ankle=(0, 9), toe=-52, flare=40, **kw):
    kw.setdefault("elbow", -1)
    kw.setdefault("head", 6)
    return pose(hip, torso, (x, y, z), (ankle[0], ankle[1], 7), hand2=(x, y, -z), foot2=(ankle[0], ankle[1], -7),
                toe=toe, toe2=toe, flare=flare, **kw)


def pike_step(at, lift, thigh, torso, **kw):
    """Feet walking in under a pike: `at` is the x of the near and far ankle, `lift` how high each is off the floor."""
    middle = polar((sum(at) / 2, 9), thigh, LEG - 3)
    return pose(middle, torso, (108, 2, 17), (at[0], 9 + lift[0], 7), hand2=(108, 2, -17), foot2=(at[1], 9 + lift[1], -7), elbow=-1,
                toe=-52, toe2=-52, flare=30, **kw)


def hs(hip, torso, legs, feet_z=4, *, x=0, z=17, flare=30, toe=None, **kw):
    """Upside down on the hands at x. legs = an ankle (x, y) for both, straight."""
    kw.setdefault("elbow", -1)
    kw.setdefault("head", 12)
    if toe is None:
        toe = heading(hip, legs)
    return pose(hip, torso, (x, 2, z), (legs[0], legs[1], feet_z), hand2=(x, 2, -z),
                foot2=(legs[0], legs[1], -feet_z), toe=toe, flare=flare, **kw)


def up(hip, angle, length=85.2):
    """An ankle for a straight leg pointing at angle."""
    return polar(hip, angle, length)


# A walk up the wall, one hand with the opposite foot at a time: where they stand after each step, as the x of the near
# and far hand and the height of the near and far ankle.
WALL = -19
CLIMB = [(118, 118, 9, 9), (118, 118, 9, 48), (118, 118, 84, 48), (94, 118, 84, 116), (94, 76, 143, 116), (56, 76, 143, 161),
         (56, 36, 172, 161), (16, 36, 172, 180), (16, 0, 184, 180), (0, 0, 184, 188.6), (0, 0, 188.6, 188.6)]


def ankle_at(y):
    """Toes against the wall; low down the foot is on the floor."""
    return (-6, y) if y < 14 else (-10 if y < 185 else -9, y)


def toe_at(y):
    """The higher the feet, the more the toes point up the wall instead of into it."""
    return -100 if y < 14 else 205 if y < 140 else 205 - (y - 140) * 1.9


def body_from(neck, feet, like=None):
    """Hip and torso under these shoulders: every foot in reach, the leg to the higher one as straight as it can be and the
    hips rather up than down; or as near as can be to the torso angle `like`."""
    top = max(feet, key=lambda f: f[1])
    line = heading(top, neck)
    best = None
    for k in range(-280, 281):
        torso = line + k * 0.25
        hip = polar(neck, torso + 180, rig.TORSO)
        if max(math.dist(hip, f) for f in feet) > LEG - 0.05:
            continue
        cost = abs((torso - like + 180) % 360 - 180) if like is not None else LEG - math.dist(hip, top) + (0.5 if k > 0 else 0)
        if best is None or cost < best[0]:
            best = cost, hip, torso
    assert best, f"out of reach: {neck} {feet}"
    return best[1:]


def above(hands, foot):
    """The shoulders over the standing hands on straight arms, let toward the wall as far as the foot needs."""
    middle, half = sum(hands) / len(hands), (max(hands) - min(hands)) / 2
    height = math.sqrt(54.85 ** 2 - half ** 2)
    neck = (middle, 2 + height)
    while math.dist(neck, foot) > rig.TORSO + LEG - 0.1:
        middle -= 0.25
        neck = (middle, 2 + math.sqrt(54.85 ** 2 - (max(abs(h - middle) for h in hands)) ** 2))
    return neck


def on_wall(body, hands, feet, toes, **kw):
    """hands and feet as (x, y), near then far."""
    hip, torso = body
    return pose(hip, torso, (*hands[0], 17), (*feet[0], 6), hand2=(*hands[1], -17), foot2=(*feet[1], -6), toe=toes[0],
                toe2=toes[1], elbow=-1, head=10, flare=6, **kw)


def climb(steps, move, first=None, last=None):
    """The poses of a walk through these places of CLIMB: standing on all that is down, and half way through each step."""
    places = [CLIMB[k] for k in steps]
    feet_of = lambda p: [ankle_at(y) for y in p[2:]]
    bodies = [body_from(above(p[:2], feet_of(p)[p[3] > p[2]]), feet_of(p)) for p in places]
    out = []
    for k, (p, body) in enumerate(zip(places, bodies)):
        kw = dict(first if k == 0 and first else last if k == len(places) - 1 and last else {})
        kw.setdefault("move", move)
        out.append(on_wall(body, [(x, 2) for x in p[:2]], [ankle_at(y) for y in p[2:]], [toe_at(y) for y in p[2:]], **kw))
        if k == len(places) - 1:
            break
        q, then = places[k + 1], bodies[k + 1]
        hands = [(x, 2) if x == u else ((x + u) / 2, 14) for x, u in zip(p[:2], q[:2])]
        feet = [ankle_at(y) if y == v else (3, (y + v) / 2 + 3) for y, v in zip(p[2:], q[2:])]
        toes = [toe_at(y) if y == v else 215 if y + v < 280 else (toe_at(y) + toe_at(v)) / 2 for y, v in zip(p[2:], q[2:])]
        # Half way the shoulders are over the hand that stands, and the hips between where they were and will be.
        down = [x for x, u in zip(p[:2], q[:2]) if x == u]
        hip = ((body[0][0] + then[0][0]) / 2, (body[0][1] + then[0][1]) / 2)
        neck = above(down, max(feet, key=lambda f: f[1]))
        stand = [ankle_at(y) for y, v in zip(p[2:], q[2:]) if y == v]
        half = body_from(neck, stand, heading(hip, neck))
        out.append(on_wall(half, hands, feet, toes, move=move))
    return out


def wall_stand(**kw):
    """Chest to the wall, one line, looking at the floor between the hands."""
    return hs((-1.5, 107), -89, (-9, 189.8), toe=110, **kw)


def kneel(hip, torso, near, far, **kw):
    """On the knees with the feet at the foot of the wall; each hand by where it is."""
    return pose(hip, torso, (*near, 17), (-12, 6, 7), hand2=(*far, -17), elbow=-1, head=4, flare=12, toe=181, **kw)


def chest_low(**kw):
    """The head on the floor in front of the hands (away from the wall), elbows back over the wrists."""
    return hs((6, 80), -76, (-10, 161.4), toe=110, head=0, flare=38, **kw)


def heels_stand(**kw):
    """Back to the wall, heels resting on it."""
    return hs((5, 107), -94, (26, 189), toe=92, **kw)


VPUSH = {
    # Feet walk in until arms and back make one line, then stay.
    "vpush.pike_hold": motion(
        pike_step((-18, -18), (0, 0), 40, -14, head=14, hold=250, move=380),
        pike_step((-9, -18), (9, 0), 47, -26, head=12, move=380),
        pike_step((0, -18), (0, 0), 51, -33, head=10, move=380),
        pike_step((0, -9), (0, 9), 56, -41, head=8, move=700),
        pike(polar((0, 9), 62, LEG), -49.6, 108, hold=1400, move=1200, flare=20),
        pike(polar((0, 9), 61.3, LEG), -49.2, 108, hold=1400, move=1200, flare=20),
        steps=True,
    ),
    "vpush.bench_pike": motion(
        pike((26, 90), -26.5, 118, y=42, ankle=(43, 9), head=0, hold=350, move=1500),
        pike((66.5, 88.5), -31, 118, y=42, ankle=(43, 9), head=-4, hold=300, move=1100),
        props=[("bench", 112, 150, 0, 40)], yaw=34,
    ),
    # The head lands well in front of the hands, so the forearms stay close to upright.
    "vpush.pike": motion(
        pike(polar((26, 9), 77.2, LEG), -57.7, 100, ankle=(26, 9), head=4, hold=350, move=1500),
        pike((85, 67), -50, 100, ankle=(26, 9), head=-4, hold=300, move=1100),
        yaw=36,
    ),
    "vpush.elevated_pike": motion(
        pike((61.3, 105), -81.5, 76.5, ankle=(0, 49), toe=-60, head=6, hold=350, move=1600),
        pike((77.8, 77.6), -72, 76.5, ankle=(0, 49), toe=-60, head=-4, hold=300, move=1200),
        props=[("bench", -30, 12, 0, 40)], yaw=34,
    ),
    "vpush.wall_hold": motion(
        *climb(range(5, 11), 330, first=dict(hold=200), last=dict(hold=1500, move=1100)),
        hs((-1.8, 107.2), -89.4, (-9, 190), toe=110, hold=1100, move=1100),
        props=[("wall", WALL)], steps=True,
    ),
    # Four seconds down to the head, feet slide down the wall to a kneel, then the hands step out and it walks up again.
    # Never press up.
    "vpush.wall_negative": motion(
        wall_stand(hold=600, move=4000),
        chest_low(hold=400, move=800),
        pose((6, 56), -42, (0, 2, 17), angles(298, 155), elbow=-1, head=30, flare=38, toe=130, move=900),
        kneel((-8, 24), 10, (0, 2), (0, 2), hold=100, move=260),
        kneel((-7, 25), 14, (32, 14), (0, 2), move=260),
        kneel((-8, 25), 13, (62, 2), (0, 2), move=260),
        kneel((-5, 27), 24, (62, 2), (32, 14), move=260),
        kneel((-4, 28), 24, (62, 2), (62, 2), hold=400, move=500),
        kneel((26, 47), 9, (62, 2), (62, 2), move=300),
        on_wall(((37, 42), 4), [(90, 14), (62, 2)], [(-6, 9)] * 2, [-80] * 2, move=280),
        on_wall(((43, 40), 3), [(118, 2), (62, 2)], [(-6, 9)] * 2, [-90] * 2, move=280),
        on_wall(((57, 38), 12), [(118, 2), (91, 14)], [(-6, 9)] * 2, [-95] * 2, move=280),
        *climb(range(11), 240)[:-1],
        loop="round", props=[("wall", WALL)], steps=True, still=1,
    ),
    "vpush.wall_hspu": motion(
        heels_stand(hold=400, move=1600),
        hs((3, 78), -74, (26, 158), toe=92, head=0, flare=38, hold=250, move=1100),
        props=[("wall", 33)],
    ),
    # Shoulders forward and legs back over the chest side, then a moment to find the balance again.
    "vpush.freestanding_hspu": motion(
        hs((0, 107), -90, up((0, 107), 90), hold=500, move=1700),
        hs((4, 80), -74, up((4, 80), 98), head=0, flare=38, hold=300, move=1200),
        hs((1.5, 106.8), -92, up((1.5, 106.8), 87), head=14, move=450),
        hs((-1, 107), -89, up((-1, 107), 92), head=13, move=450),
        loop="round",
    ),
    # Elbows fold to the floor behind the hands into a forearm stand, heels on the wall.
    "vpush.tiger_bend": motion(
        hs((2, 107), -92, (21, 188), toe=92, flare=8, z=16, hold=400, move=1500),
        hs((-6, 94), -101, (20, 173), toe=85, flare=6, z=16, head=22, move=1300),
        hs((-14, 80.5), -104, (19, 157), toe=80, flare=4, z=16, head=42, curve=-3, hold=600, move=1400),
        props=[("wall", 25)],
    ),
    # From the handstand the shoulders go forward and the straight body comes down level on bent arms.
    "vpush.ninety": motion(
        hs((0, 107), -90, up((0, 107), 90), flare=14, hold=500, move=1100),
        hs((-13, 93), -62, up((-13, 93), 118), flare=14, head=16, move=900),
        hs((-27, 68), -33, up((-27, 68), 147), flare=14, head=20, move=900),
        hs((-33, 37), 0, up((-33, 37), 180), flare=16, head=24, hold=500, move=1400),
    ),
}


# ---------------------------------------------------------------- dips
BARS = [("parallel", 0, 112)]


def dip(hip, torso, thigh, shin, **kw):
    kw.setdefault("flare", 14)
    kw.setdefault("toe", shin + 40)
    return pose(hip, torso, (0, 112, 15.5), angles(thigh, shin), elbow=-1, **kw)


def stand_between(**kw):
    """Hands on the bars, feet still on the floor."""
    return pose((0, 87), 89, (0, 112, 15.5), (2, 4, 7), elbow=-1, toe=0, flare=14, **kw)


DIP = {
    "dip.bench": motion(
        pose((17, 47), 98, (2, 42, 17), (62, 4, 8), elbow=-1, toe=0, flare=6, hold=350, move=1400),
        pose((19, 19), 90, (2, 42, 17), (62, 4, 8), elbow=-1, toe=0, flare=10, hold=300, move=1000),
        props=[("bench", -34, 6, 0, 40)], yaw=36,
    ),
    "dip.support": motion(
        stand_between(hold=300, move=600),
        dip((0, 117), 90, 271, 268, flare=8, hold=200, move=800),
        dip((-2, 117), 89, 282, 278, flare=8, hold=2600, move=900),
        props=BARS, yaw=34,
    ),
    # Slowly down, feet to the floor, back up to straight arms without pressing.
    "dip.negative": motion(
        dip((-5.5, 117.8), 80, 281, 277, hold=500, move=4000),
        dip((1.5, 89.5), 65, 278, 236, head=8, flare=20, hold=400, move=600),
        stand_between(hold=400, move=700),
        loop="round", props=BARS, yaw=30,
    ),
    "dip.full": motion(
        dip((-5.5, 117.8), 80, 281, 277, hold=350, move=1400),
        dip((1.5, 89.5), 65, 278, 258, head=8, flare=22, hold=250, move=1000),
        props=BARS, yaw=38,
    ),
    # Knees bent and feet crossed behind, the plate hanging still from the belt.
    "dip.weighted": motion(
        dip((-4, 117.8), 82, 279, 207, hold=600, move=1600),
        dip((2, 90), 67, 283, 197, head=8, flare=22, hold=300, move=1200),
        props=BARS + [("weight",)], yaw=30,
    ),
}


# ---------------------------------------------------------------- handstands
# The feet of the crow on their toes, before they float.
PERCH = (-34, 11)


def crow(hip, torso, near, far, **kw):
    kw.setdefault("head", 26)
    return pose(hip, torso, (0, 2, 16), near, hand2=(0, 2, -16), foot2=far, elbow=-1, flare=12,
                knee_flare=24, **kw)


def press_pose(hip, torso, leg, spread, **kw):
    """Straight arms, straight legs at `leg` degrees, each opened `spread` degrees to its side."""
    kw.setdefault("head", 18)
    return pose(hip, torso, (0, 2, 17), angles(leg, leg, spread), elbow=-1, toe=leg, flare=8, **kw)


def straddle_floor(hip, torso, ankle, toe, **kw):
    kw.setdefault("head", 18)
    return pose(hip, torso, (0, 2, 17), (ankle[0], ankle[1], 36), foot2=(ankle[0], ankle[1], -36), elbow=-1,
                toe=toe, flare=8, **kw)


def one_arm(neck, torso, free, spread, **kw):
    """Facing us, on the hand at the left of the picture; legs apart by `spread` either side of the body."""
    hip = polar(neck, torso + 180, 50)
    away = torso + 180
    return pose(hip, torso, (-12, 2), angles(away + spread, away + spread), hand2=free,
                foot2=angles(away - spread, away - spread), elbow=1, elbow2=1, knee=1, knee2=-1,
                toe=away + spread, toe2=away - spread, **kw)


HANDSTAND = {
    # Squat, hips up with the knees on the arms, lean, one foot floats and then the other.
    "handstand.crow": motion(
        crow((-31, 40), 16, (*rig.rolled(PERCH, -80, -62), 7), (*rig.rolled(PERCH, -80, -62), -7), toe=-62, toe2=-62, head=16, hold=300, move=1300),
        crow((-29, 53), -9, (*PERCH, 7), (*PERCH, -7), toe=-80, toe2=-80, move=1100),
        crow((-28, 58), -22, angles(-31, 200, 10), (*rig.rolled(PERCH, -80, -95), -7), toe=200, toe2=-95, hold=200, move=800),
        crow((-28, 58), -23, angles(-31, 199, 10), angles(-31, 199, 10), toe=200, hold=2400, move=1100),
        yaw=20,
    ),
    # Hands and feet take turns in small steps.
    "handstand.wall_walk": motion(
        *climb(range(11), 330, first=dict(hold=400), last=dict(hold=700)),
        props=[("wall", WALL)], steps=True,
    ),
    # Lunge, shoulders over the hands, the back leg swings and the front leg follows.
    "handstand.kick_up": motion(
        pose((-40, 71.9), -18, (0, 2, 17), (-94, 9, 7), foot2=(-44, 9, -7), elbow=-1, toe=-60, head=20, flare=8,
             hold=400, move=700),
        pose((-12, 103), -68, (0, 2, 17), angles(160, 168), foot2=(-28, 21, -7), elbow=-1, toe=165, toe2=-75,
             head=20, flare=8, move=350),
        pose((-6, 106.8), -86, (0, 2, 17), angles(78, 78), foot2=angles(205, 228), elbow=-1, toe=78, toe2=228,
             head=18, flare=8, move=400),
        hs((0, 107), -90, up((0, 107), 90), head=14, flare=8, hold=800, move=900),
    ),
    "handstand.freestanding": motion(
        pose((-3, 106.9), -87, (0, 2, 17), angles(76, 76), foot2=angles(122, 122), elbow=-1, toe=76, toe2=122,
             head=16, flare=8, hold=200, move=1400),
        hs((0, 107), -90, up((0, 107), 90), 3.5, head=12, flare=8, hold=1100, move=900),
        hs((1.8, 106.9), -91.5, up((1.8, 106.9), 88), 3.5, head=14, flare=8, move=900),
        hs((-1.2, 107), -89, up((-1.2, 107), 91.5), 3.5, head=11, flare=8, hold=900, move=900),
    ),
    # Fold with wide feet, lean, hips over shoulders, then the straddled legs rise and close.
    "handstand.press": motion(
        straddle_floor((-30, 87), -37, (-36, 9), 0, hold=400, move=1300),
        straddle_floor((-14, 93), -50, (-24, 15), -70, hold=200, move=1100),
        press_pose((3, 105), -81, 236, 52, head=20, move=900),
        press_pose((6, 106), -87, 186, 56, head=20, move=900),
        press_pose((3, 107), -90, 135, 48, move=500),
        press_pose((1.5, 107), -90, 112, 30, move=500),
        press_pose((0, 107), -90, 90, 2.5, head=14, hold=700, move=1500),
        yaw=44,
    ),
    # Facing us: wide legs, weight across to one hand, then the other arm comes out.
    "handstand.one_arm": motion(
        one_arm((3, 57), -90, angles(270, 270), 22, hold=400, move=1500),
        one_arm((-9, 57.4), -84, (13, 2), 46, hold=300, move=900),
        one_arm((2.1, 60.6), -76, angles(-10, -10), 48, hold=2600, move=1600),
        view="front",
    ),
}


# ---------------------------------------------------------------- planche
def pl(neck, torso, thigh, shin, *, spread=0, toe=None, curve=0, z=16, flare=10, knee_flare=4, **kw):
    """On straight or bent arms with hands at the origin; neck = where the shoulders are."""
    hip = polar(neck, torso + 180, 2 * math.sqrt(625 - curve * curve * 0.9))
    kw.setdefault("elbow", -1)
    kw.setdefault("head", 16)
    return pose(hip, torso, (0, 2, z), angles(thigh, shin, spread), toe=shin if toe is None else toe,
                curve=curve, flare=flare, knee_flare=knee_flare, **kw)


def lean(th, **kw):
    return plank(th, 112, z=17, flare=8, ankle=TIPTOE, toe=-102, **kw)


def squat_in(**kw):
    """The way into a planche: hands down, feet still on the floor."""
    return pl((3, 56.9), 28, -6, 214, toe=-35, **kw)


def tuck(**kw):
    return pl((15, 54.5), -4, -38, 188, curve=9, **kw)


def adv(**kw):
    return pl((19, 53), 0, -55, 170, curve=1, **kw)


def straddle(neck=(24, 51), **kw):
    return pl(neck, -1, 180, 180, spread=42, **kw)


PLANCHE = {
    "planche.lean": motion(
        plank(19.3, 112, z=17, flare=8, ankle=rig.rolled(TIPTOE, -102, -55), toe=-55, hold=300, move=1500),
        lean(18.3, curve=5, hold=1500, move=1100),
        lean(18.0, curve=4.4, hold=1100, move=1100),
    ),
    "planche.tuck": motion(
        squat_in(hold=300, move=1600),
        tuck(hold=1500, move=1000),
        pl((15.6, 54.3), -4, -38, 188, curve=8.4, hold=1100, move=1000),
        yaw=32,
    ),
    "planche.adv_tuck": motion(
        tuck(hold=300, move=1600),
        adv(hold=1500, move=1000),
        pl((19.6, 52.8), 0, -55, 170, curve=1.4, hold=1100, move=1000),
        yaw=32,
    ),
    # Out of the tuck the legs go back and apart, seen nearly from the side so both show.
    "planche.straddle": motion(
        adv(hold=300, move=1100),
        pl((22, 52), 0, -135, 180, spread=34, curve=1, move=1000),
        straddle(hold=1500, move=1000),
        straddle((24.6, 50.8), hold=1100, move=1000),
        yaw=18,
    ),
    "planche.full": motion(
        straddle((25, 51), hold=300, move=1500),
        pl((29, 48.8), -1, 180, 180, spread=2.2, hold=1600, move=1000),
        pl((29.6, 48.4), -1, 180, 180, spread=2.2, hold=1000, move=1000),
        yaw=26,
    ),
}

PLANCHE_PUSH = {
    # Arms bend to about a right angle while the shoulders travel a little further forward.
    "planche_push.tuck": motion(
        tuck(hold=400, move=1400),
        pl((19, 40), -3, -36, 188, curve=9, flare=14, hold=250, move=1000),
        yaw=34,
    ),
    "planche_push.adv_tuck": motion(
        adv(knee_flare=30, hold=400, move=1500),
        pl((23, 41.5), 0, -35, 172, curve=1, knee_flare=44, flare=14, hold=250, move=1100),
        yaw=34,
    ),
    "planche_push.straddle": motion(
        straddle((23, 51.5), hold=400, move=1600),
        straddle((27.5, 37.5), flare=14, hold=250, move=1200),
        yaw=18,
    ),
}


# ---------------------------------------------------------------- triceps
def wall_ext(th, **kw):
    return plank(th, 79, y=153, z=17, ankle=(0, 4), toe=0, feet=7, flare=4, nod=0, **kw)


def incline_ext(th, **kw):
    return plank(th, 130, y=52, z=16, flare=3, **kw)


def kneel_sphinx(th, **kw):
    return knees(th, 102, z=16, flare=3, **kw)


def toe_sphinx(th, **kw):
    return plank(th, 143.5, z=16, flare=3, **kw)


TRICEPS = {
    "triceps.wall_extension": motion(
        wall_ext(68, hold=350, move=1000),
        wall_ext(78, hold=350, move=1300),
        props=[("wall", 83)], yaw=32,
    ),
    "triceps.incline_extension": motion(
        incline_ext(41.7, hold=350, move=1500),
        incline_ext(24.6, head=-6, hold=300, move=1000),
        props=[("bench", 125, 164, 0, 50)], yaw=30,
    ),
    "triceps.close_knee": motion(
        knees(32.4, 70, z=8.5, flare=14, hold=350, move=1300),
        knees(9.5, 70, z=8.5, flare=20, hold=300, move=1000),
        yaw=48,
    ),
    "triceps.kneeling_sphinx": motion(
        kneel_sphinx(12, head=8, hold=400, move=1000),
        kneel_sphinx(29.6, hold=400, move=1400),
        yaw=34,
    ),
    "triceps.sphinx": motion(
        toe_sphinx(7.4, head=8, hold=400, move=1000),
        toe_sphinx(19.6, hold=400, move=1400),
        yaw=34,
    ),
}


# ---------------------------------------------------------------- towards one arm
def both_hands(th, **kw):
    hip = polar((0, 9), th, LEG)
    return pose(hip, th, (123, 2, 8), (0, 9, 28), hand2=(123, 2, -18), foot2=(0, 9, -28), elbow=-1, toe=-65, toe2=-65,
                flare=22, flare2=45, nod=-8, **kw)


def uneven(th, **kw):
    """The near hand on the floor under the chest, the far one out on a low step."""
    p = plank(th, 115, z=13, feet=13, flare=24, flare2=55, **kw)
    p["hands"] = [(115, 2, 13), (141, 12, -27)]
    return p


ONE_ARM_PUSH = {
    # Near hand under the chest, far hand a forearm ahead.
    "one_arm_push.staggered_knee": motion(
        knees(31, 70, x2=98, z=17, flare=30, hold=350, move=1300),
        knees(10, 70, x2=98, z=17, flare=30, hold=300, move=1000),
        yaw=44,
    ),
    "one_arm_push.staggered": motion(
        plank(20.4, 113, x2=142, z=17, flare=30, feet=11, hold=350, move=1300),
        plank(5.0, 113, x2=142, z=17, flare=30, feet=11, hold=300, move=1000),
        yaw=44,
    ),
    # Hands on the bench, the chest travels over one hand and the other arm stays longer.
    "one_arm_push.incline_archer": motion(
        wide(40.0, 0, x=107, y=42, hand_z=26, hold=250, move=1300),
        wide(31.0, 20, x=107, y=42, hand_z=26, over=6, twist=22, hold=350, move=1000),
        wide(40.0, 0, x=107, y=42, hand_z=26, hold=150, move=1300),
        wide(31.0, -20, x=107, y=42, hand_z=26, over=-6, twist=-22, hold=350, move=1000),
        loop="round", yaw=50, props=[("bench", 104, 136, 0, 40)],
    ),
    "one_arm_push.uneven": motion(
        uneven(20.2, hold=350, move=1300),
        uneven(5.0, hold=300, move=1000),
        props=[("bench", 135, 153, 0, 10)], yaw=38,
    ),
    "one_arm_push.incline_one_arm": motion(
        one_hand(41.0, 100, y=42, hold=400, move=1500),
        one_hand(23.5, 100, y=42, hold=300, move=1100),
        props=[("bench", 95, 134, 0, 40)], yaw=42,
    ),
    # Slow on one hand, up on two.
    "one_arm_push.negative": motion(
        one_hand(21.1, 123, hold=500, move=4000),
        one_hand(4.6, 123, hold=250, move=700),
        both_hands(4.6, hold=250, move=1100),
        both_hands(21.1, hold=250, move=700),
        loop="round", yaw=34,
    ),
}


MOTIONS = {**PUSH, **VPUSH, **DIP, **HANDSTAND, **PLANCHE, **PLANCHE_PUSH, **TRICEPS, **ONE_ARM_PUSH}
