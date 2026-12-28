"""Animations: the whole body group."""
import math

from rig import angles, motion, polar, pose, rolled

MOTIONS = {}


def add(step, *poses, **kw):
    MOTIONS[step] = motion(*poses, **kw)


def chord(curve):
    return 2 * math.sqrt(625 - curve * curve * 0.9)


def neck(hip, torso, curve=0):
    return polar(hip, torso, chord(curve))


def on_body(hip, torso, down, out, curve=0):
    """A point `down` from the neck towards the hips and `out` from the spine towards the front of the body."""
    n = neck(hip, torso, curve)
    a, b = polar((0, 0), torso, 1), polar((0, 0), torso - 90, 1)
    return (n[0] - a[0] * down + b[0] * out, n[1] - a[1] * down + b[1] * out)


def rod(a):
    """A straight limb pointing at a degrees (arm or leg)."""
    return angles(a, a + 0.5)


# ------------------------------------------------------------------ crunch (lying, head to the left)

_FEET = dict(foot=(42, 4), toe=0)
_C = dict(yaw=34)


def _slide(torso, hand, curve=0, head=0, **kw):
    return pose((0, 9), torso, (*hand, 10), **_FEET, curve=curve, head=head, elbow=-1, flare=8, **kw)


add("crunch.thigh_slide",
    _slide(180, (3, 18), hold=300, move=450),
    _slide(170, (6, 25), curve=4, head=-6, move=600),
    _slide(148, (14, 39), curve=8, head=2, hold=450, move=1500),
    loop="back", **_C)


def _crossed(hip, torso, curve=0):
    x, y = on_body(hip, torso, 5, 12, curve)
    u, v = on_body(hip, torso, 8, 14, curve)
    return dict(hand=(x, y, -7), hand2=(u, v, 7))


def _rcrunch(hip, torso, thigh, shin, curve=0, **kw):
    return pose(hip, torso, (4.5, 3, 21), angles(thigh, shin), elbow=-1, toe=shin + 45, curve=curve, **kw)


add("crunch.reverse",
    _rcrunch((0, 9), 180, 92, 2, hold=300, move=500),
    _rcrunch((-1, 11), 183, 108, 12, curve=3, move=500),
    _rcrunch((-3, 21), 194, 132, 30, curve=7, head=-10, hold=350, move=1500),
    **_C)


def _cross(torso, curve=0, head=0, **kw):
    return pose((0, 9), torso, **_crossed((0, 9), torso, curve), **_FEET, curve=curve, head=head, elbow=-1,
                flare=65, **kw)


add("crunch.crossed_arm",
    _cross(180, hold=300, move=450),
    _cross(171, curve=4, head=-5, move=600),
    _cross(147, curve=8, head=3, hold=700, move=1500),
    **_C)


def _double(hip, torso, thigh, shin, curve=0, head=0, **kw):
    return pose(hip, torso, foot=angles(thigh, shin), toe=shin + 45, curve=curve, head=head, elbow=-1, flare=65,
                **_crossed(hip, torso, curve), **kw)


add("crunch.double",
    _double((0, 9), 180, 88, 0, hold=250, move=500),
    _double((-1, 10), 169, 106, 8, curve=6, head=-4, move=500),
    _double((-3, 14), 156, 130, 22, curve=11, head=6, hold=400, move=1500),
    **_C)


def _long(torso, curve=0, head=0, **kw):
    return pose((0, 9), torso, rod(torso - 1), **_FEET, curve=curve, head=head, **kw)


add("crunch.long_lever",
    _long(180, hold=300, move=1500),
    _long(167, curve=4, head=-3, move=1500),
    _long(152, curve=7, head=6, hold=400, move=3000),
    yaw=38)


def _lift(hip, torso, curve=0, **kw):
    return pose(hip, torso, (4.5, 3, 21), rod(90), toe=165, curve=curve, elbow=-1, **kw)


add("crunch.hip_lift",
    _lift((0, 9), 180, hold=300, move=900),
    _lift((-1, 20), 193, curve=4, head=-12, hold=350, move=1500),
    **_C)


def _roll(torso, arm, curve=0, head=0, **kw):
    return pose((0, 9), torso, rod(arm), (82.8, 5), toe=82, curve=curve, head=head, **kw)


add("crunch.roll_up",
    _roll(180, 178, hold=350, move=1100),
    _roll(177, 92, head=-14, move=1100),
    _roll(148, 45, curve=11, head=-4, move=1200),
    _roll(116, 12, curve=12, move=1200),
    _roll(88, 0, curve=2, hold=500, move=1100),
    yaw=30)

# ------------------------------------------------------------------ plank foundations


def plank(deg, ankle):
    """Hip and shoulders of a straight body rising at deg from the ankles."""
    hip = polar(ankle, deg, 82.9)
    return hip, polar(hip, deg, 50)


# Wall: forearms flat on the wall, elbows a little below the shoulders, feet step back.
_wall = dict(hand=(70, 147), elbow=-1, flare=6)


def _wallp(ankle_x, far_x, deg, lift=0, lift2=0, **kw):
    hip = polar((ankle_x / 2 + far_x / 2, 4), deg, 82.7)
    return pose(hip, deg, foot=(ankle_x, 4 + lift), foot2=(far_x, 4 + lift2), toe=0, toe2=0, **_wall, **kw)


_shoulder = (42, 131)


def _wall_at(ankle_x, far_x, lift=0, lift2=0, **kw):
    mid = ((ankle_x + far_x) / 2, 4)
    deg = math.degrees(math.atan2(_shoulder[1] - mid[1], _shoulder[0] - mid[0]))
    far = math.dist(mid, _shoulder)
    hip = polar(mid, deg, min(82.7, far - 50))
    return pose(hip, deg, foot=(ankle_x, 4 + lift), foot2=(far_x, 4 + lift2), toe=0, toe2=0, **_wall, **kw)


add("plank_ramp.wall",
    _wall_at(24, 24, hold=300, move=450),
    _wall_at(12, 24, lift=9, move=450),
    _wall_at(0, 24, hold=100, move=450),
    _wall_at(0, 12, lift2=9, move=450),
    _wall_at(0, 0, hold=2600, move=900),
    props=[("wall", 74)], yaw=24)

# Incline: hands on a bench, straight arms under the shoulders, on the balls of the feet.
_hand = (52, 42)
_sh = (52, 96.6)
_ang = math.degrees(math.asin((_sh[1] - 9) / 132.8))
_ax = _sh[0] - 132.8 * math.cos(math.radians(_ang))


def _inc(near, far, **kw):
    mid = ((near[0] + far[0]) / 2, (near[1] + far[1]) / 2)
    deg = math.degrees(math.atan2(_sh[1] - mid[1], _sh[0] - mid[0]))
    d = min(82.9, math.dist(mid, _sh) - 50)
    return pose(polar(mid, deg, d), deg, _hand, near, foot2=far, elbow=-1, toe=-60, toe2=-60, **kw)


_near, _far = (_ax + 26, 9), (_ax, 9)
add("plank_ramp.incline",
    _inc(_near, _near, hold=300, move=450),
    _inc((_ax + 13, 17), _near, move=450),
    _inc(_far, _near, hold=80, move=450),
    _inc(_far, (_ax + 13, 17), move=450),
    _inc(_far, _far, hold=2600, move=900),
    props=[("bench", 46, 86, 0, 40)], yaw=30)

# On the knees. Knees stay where they are; the hands walk out and the hips come down into line.
_KNEE = (-36.5, 6)
_SX = _KNEE[0] + 92 * math.cos(math.asin((56.6 - 6) / 92))


def _kleg(hip, knee=_KNEE, shin=174):
    return angles(math.degrees(math.atan2(knee[1] - hip[1], knee[0] - hip[0])), shin)


def _kn(thigh, shoulder_y, hand, hand2=None, **kw):
    """Knees planted, the thigh at `thigh` degrees from the knee up to the hip."""
    hip = polar(_KNEE, thigh, 42)
    torso = math.degrees(math.asin((shoulder_y - hip[1]) / 50))
    kw.setdefault("elbow", -1)
    return pose(hip, torso, hand, _kleg(hip), hand2=hand2, toe=196, **kw)


_far_hand, _planted = (_KNEE[0] + 52, 2), (_SX, 2)
_line = math.degrees(math.asin((56.6 - 6) / 92))
add("plank_ramp.knee_high",
    _kn(90, 55, _far_hand, hold=300, move=450),
    _kn(84, 56, (_KNEE[0] + 63, 12), _far_hand, move=450),
    _kn(74, 56.5, _planted, _far_hand, move=450),
    _kn(66, 57, _planted, (_KNEE[0] + 66, 12), move=450),
    _kn(58, 57, _planted, hold=80, move=900),
    _kn(_line, 56.6, _planted, hold=2600, move=900),
    yaw=32)

_SXF = _KNEE[0] - 12 + math.sqrt(92 ** 2 - 26 ** 2)
_K2 = (_KNEE[0] - 12, 6)


def _knf(hip, torso, hand, hand2=None, knee=_K2, **kw):
    kw.setdefault("elbow", -1)
    return pose(hip, torso, hand, _kleg(hip, knee), hand2=hand2, toe=196, flare=8, **kw)


_elbows = (_SXF + 27.0, 3)
_all4 = (_SXF + 3, 2)
# A hand on its way from one to the other.
_reach = (_SXF + 15, 12)
_line = math.degrees(math.asin((32 - 6) / 92))
_hip_line = polar(_K2, _line, 42)
_start_knee = (_SXF - 50, 6)
_hip0 = (_start_knee[0], 48)
add("plank_ramp.knee_forearm",
    _knf(_hip0, 8, _all4, knee=_start_knee, hold=300, move=280),
    _knf((_start_knee[0], 46), 5, _reach, _all4, knee=_start_knee, move=280),
    _knf((_start_knee[0], 44), 3, _elbows, _all4, knee=_start_knee, move=280),
    _knf((_start_knee[0], 43), -4, _elbows, _reach, knee=_start_knee, move=280),
    _knf((_start_knee[0] + 1, 42), -10, _elbows, knee=_start_knee, hold=80, move=500),
    _knf((_start_knee[0] - 6, 34), -1, _elbows, move=700),
    _knf(_hip_line, _line, _elbows, hold=2600, move=900),
    yaw=32, steps=True)

# The full plank and what grows from it.
_TOES = (-84, 9)
_HIP, _S = plank(21.1, _TOES)
_H = (_S[0] + 1, 2)


def _high(near=_TOES, far=_TOES, hip=_HIP, torso=21.1, hand=_H, hand2=_H, **kw):
    kw.setdefault("elbow", -1)
    return pose(hip, torso, hand, near, hand2=hand2, foot2=far, **{"toe": -60, "toe2": -60, **kw})


_tuck = (-34, 13)
_start_hip = (-26, 52)
add("plank_ramp.high",
    _high(_tuck, _tuck, hip=_start_hip, torso=6, hold=300, move=450),
    _high((-59, 20), _tuck, hip=(-21, 49), torso=10, move=450),
    _high(_TOES, _tuck, hip=(-14, 45), torso=14, hold=80, move=450),
    _high(_TOES, (-59, 20), hip=(-9, 43), torso=17, move=450),
    _high(hold=2600, move=900),
    yaw=32)

# Feet wide, one hand to the opposite shoulder.
_WIDE = dict(near=(*_TOES, 24), far=(*_TOES, -24))
_hands = dict(hand=(*_H, 15.5), hand2=(*_H, -15.5))


def _tap(who=None, at=None, **kw):
    h = dict(_hands)
    if who: h[who] = at
    return _high(**_WIDE, **h, **kw)


_up_n, _up_f = (_H[0] + 8, 26, 10), (_H[0] + 8, 26, -10)
_on_n, _on_f = (_S[0] + 8, _S[1] - 6, -10), (_S[0] + 8, _S[1] - 6, 10)
add("plank_ramp.shoulder_tap",
    _tap(hold=250, move=350),
    _tap("hand", _up_n, flare=40, move=350),
    _tap("hand", _on_n, flare=55, hold=250, move=350),
    _tap("hand", _up_n, flare=40, move=350),
    _tap(hold=250, move=350),
    _tap("hand2", _up_f, flare2=40, move=350),
    _tap("hand2", _on_f, flare2=55, hold=250, move=350),
    _tap("hand2", _up_f, flare2=40, move=350),
    loop="round", yaw=46)

_LOW_HIP, _LOW_S = plank(10, _TOES)
_ELB = (_LOW_S[0] + 27, 3, 15.5)
_ELB2 = (_ELB[0], 3, -15.5)
_PALM, _PALM2 = (_H[0], 2, 17), (_H[0], 2, -17)


def _ud(deg, hand, hand2, **kw):
    hip, _ = plank(deg, _TOES)
    return _high(**_WIDE, hip=hip, torso=deg, hand=hand, hand2=hand2, flare=10, **kw)


add("plank_ramp.up_down",
    _ud(10, _ELB, _ELB2, hold=350, move=400),
    _ud(13, (_H[0] + 10, 14, 17), _ELB2, move=400),
    _ud(15, _PALM, _ELB2, hold=60, move=450),
    _ud(18, _PALM, (_H[0] + 8, 16, -17), move=450),
    _ud(21.1, _PALM, _PALM2, hold=350, move=400),
    _ud(18, (_H[0] + 10, 14, 17), _PALM2, move=400),
    _ud(14, _ELB, _PALM2, hold=60, move=450),
    _ud(11.5, _ELB, (_H[0] + 8, 14, -17), move=450),
    loop="round", yaw=40)

# ------------------------------------------------------------------ back extension

_REST = (43, 2)
_KN = angles(270, 179)


def _dog(near_arm=None, far_arm=None, near_leg=_KN, far_leg=_KN, toe=186, toe2=186, **kw):
    return pose((-10, 48), 8, near_arm or _REST, near_leg, hand2=far_arm or _REST, foot2=far_leg, elbow=-1,
                flare=8, toe=toe, toe2=toe2, head=-6, **kw)


_amid, _lmid = angles(-48, -36), angles(226, 182)
add("back_ext.bird_dog",
    _dog(hold=250, move=500),
    _dog(near_arm=_amid, far_leg=_lmid, move=600),
    _dog(near_arm=rod(3), far_leg=rod(180), toe2=200, hold=1200, move=600),
    _dog(near_arm=_amid, far_leg=_lmid, move=500),
    _dog(hold=250, move=500),
    _dog(far_arm=_amid, near_leg=_lmid, move=600),
    _dog(far_arm=rod(3), near_leg=rod(180), toe=200, hold=1200, move=600),
    _dog(far_arm=_amid, near_leg=_lmid, move=500),
    loop="round", yaw=34)


def _prone(torso, arm, leg, curve=0, head=0, toe=None, **kw):
    return pose((0, 9), torso, rod(arm), rod(leg), curve=curve, head=head, toe=leg if toe is None else toe,
                **kw)


add("back_ext.superman",
    _prone(0, 0, 180, head=-6, hold=350, move=1100),
    _prone(15, 19, 168, curve=-4, head=-22, hold=2600, move=900),
    yaw=36)


def _angel(phi, lift=8, **kw):
    """Straight arms sweeping in a flat curve: phi 180 is back by the hips, 90 out to the sides, 0 past
    the head."""
    hip, torso, curve = (0, 9), 11, -4
    n = neck(hip, torso, curve)
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    return pose(hip, torso, (n[0] + 53 * c, n[1] + lift, 15.5 + 53 * s), rod(178), curve=curve, head=-18,
                toe=180, flare=90, **kw)


add("back_ext.snow_angel",
    _angel(172, 6, hold=450, move=650),
    _angel(135, 14, move=650),
    _angel(90, 20, move=650),
    _angel(45, 16, move=650),
    _angel(8, 10, hold=450, move=650),
    yaw=-32)

add("back_ext.long_lever",
    _prone(0, 0, 180, head=-10, hold=400, move=1100),
    _prone(12, 22, 180, curve=-3, head=-20, hold=700, move=2800),
    yaw=26)

_BENCH = [("bench", -92, -5, 0, 62), ("bench", -92, -76, 76, 84)]


def _ext(torso, curve=0, **kw):
    return pose((0, 71), torso, foot=(-82.8, 71), toe=182, elbow=1, flare=65, curve=curve, head=-6,
                **_crossed((0, 71), torso, curve), **kw)


add("back_ext.bench_extension",
    _ext(-52, curve=3, hold=300, move=1100),
    _ext(-28, move=1000),
    _ext(0, hold=500, move=2200),
    props=_BENCH, yaw=24)

_HB = [("bench", 2, 86, 0, 62)]


def _hyper(a, **kw):
    grip = dict(hand=(58, 56, 30), hand2=(58, 56, -30))
    return pose((0, 72), 0, foot=rod(a), toe=max(a - 45, 180), head=-4, elbow=-1, flare=50, **grip, **kw)


add("back_ext.reverse_hyper",
    _hyper(236, hold=300, move=600),
    _hyper(208, move=500),
    _hyper(180, hold=500, move=1500),
    props=_HB, yaw=30)

# ------------------------------------------------------------------ bridge (lying, head to the left)

_TF = dict(foot=(41, 4), toe=0)


def _table(hip, torso, head, **kw):
    # Hands just clear of y 6, so they are drawn along the forearm, not flat with the fingers to the head.
    return pose(hip, torso, (-49, 6.2), **_TF, elbow=-1, flare=8, head=head, **kw)


add("bridge.table",
    _table((-2, 9), 127, -10, hold=350, move=700),
    _table((-1, 34), 155, -10, move=700),
    _table((0, 53), 176, -16, hold=2600, move=1100),
    yaw=30)

_box = [("bench", -112, -76, 0, 32)]
_A = dict(hand=(-80, 34), foot=(26, 4), toe=0, elbow=-1, flare=12)

add("bridge.angled",
    pose((0, 9), 180, **_A, hold=350, move=800),
    pose((-8, 42), 168, **_A, curve=-5, head=-4, move=900),
    pose((-22, 65), 155, **_A, curve=-12, head=2, hold=2600, move=1400),
    props=_box, yaw=30)

_BF = dict(hand=(-61, 6.2), foot=(27, 4), toe=0, elbow=-1, flare=10)
_lie = dict(hip=(0, 9), torso=180)
_hips = dict(hip=(-7, 34), torso=197, curve=-4, head=-20)
_crown = dict(hip=(-14, 47), torso=199, curve=-10, head=-8)
_full = dict(hip=(-18, 62), torso=188, curve=-14, head=8)

add("bridge.full",
    pose(**_lie, **_BF, hold=350, move=800),
    pose(**_hips, **_BF, move=600),
    pose(**_crown, **_BF, hold=300, move=900),
    pose(**_full, **_BF, hold=2600, move=1400),
    yaw=30)

add("bridge.push_up",
    pose(**_lie, **_BF, hold=200, move=500),
    pose(**_hips, **_BF, move=500),
    pose(hip=(-18, 58), torso=191, curve=-12, head=0, **_BF, move=350),
    pose(hip=(-18, 63), torso=187, curve=-15, head=8, **_BF, hold=350, move=600),
    pose(hip=(-14, 47), torso=196, curve=-9, head=-14, **_BF, move=600),
    pose(**_hips, **_BF, move=600),
    loop="round", yaw=40)

_stand = dict(hand=(-61, 6.2), elbow=-1, flare=10, curve=-13, head=8)


def _one(foot, toe, hip=(-18, 62), torso=188, **kw):
    return pose(hip, torso, foot=foot, foot2=(27, 4), toe=toe, toe2=0, **_stand, **kw)


add("bridge.one_leg",
    _one((27, 4), 0, hold=500, move=600),
    _one((27, 4), 0, hip=(-14, 62), hold=200, move=600),
    _one(angles(62, -20), 40, hip=(-15, 63), move=700),
    _one(rod(87), 100, hip=(-15, 63), hold=2600, move=900),
    yaw=30)

# ------------------------------------------------------------------ burpee

_PALMS = (25, 2)
_BACK = (-99, 9)


def _stand_up(**kw):
    return pose((0, 87), 90, angles(268, 274), (0, 4), elbow=-1, toe=0, **kw)


def _crouch(**kw):
    return pose((-17, 48), 12, _PALMS, (0, 4), elbow=-1, toe=0, head=8, knee_flare=14, **kw)


def _plank(deg=21.1, **kw):
    hip, _ = plank(deg, _BACK)
    kw.setdefault("elbow", -1)
    return pose(hip, deg, _PALMS, _BACK, toe=-60, head=4, **kw)


def _hop(**kw):
    """Both feet in the air between the squat and the plank."""
    return pose((-24, 55), 3, _PALMS, (-54, 30), elbow=-1, toe=-55, head=8, **kw)


add("burpee.step_back",
    _stand_up(hold=350, move=800),
    _crouch(hold=200, move=350),
    pose((-22, 53), 7, _PALMS, (-48, 24), foot2=(0, 4), elbow=-1, toe=-55, toe2=0, head=6, move=350),
    pose((-28, 46), 12, _PALMS, _BACK, foot2=(0, 4), elbow=-1, toe=-60, toe2=0, head=6, hold=150, move=350),
    pose((-24, 46), 12, _PALMS, _BACK, foot2=(-48, 24), elbow=-1, toe=-60, toe2=-55, head=5, move=350),
    _plank(hold=450, move=600))

add("burpee.squat_thrust",
    _stand_up(hold=300, move=600),
    _crouch(hold=60, move=220),
    _hop(move=220),
    _plank(hold=250, move=220),
    yaw=30)

# The jump: in the air, on the toes leaving or meeting the floor, and the soft half squat between.
_FLY = dict(toe=-72)


def _fly(**kw):
    return pose((2, 115), 91, angles(84, 88), (0, 32), elbow=-1, **_FLY, **kw)


def _toes(**kw):
    return pose((2, 95), 87, angles(40, 62), (1, 12), elbow=-1, toe=-58, **kw)


def _load(**kw):
    return pose((-14, 67), 56, angles(262, 282), (0, 4), elbow=-1, toe=0, head=14, **kw)


add("burpee.full",
    _fly(hold=60, move=260),
    _toes(move=220),
    _load(move=320),
    _crouch(hold=40, move=220),
    _hop(move=220),
    _plank(hold=150, move=220),
    yaw=30)


def _bottom(**kw):
    return _plank(4.5, flare=42, **kw)


add("burpee.push_up",
    _fly(hold=60, move=260),
    _toes(move=220),
    _load(move=320),
    _crouch(move=220),
    _hop(move=220),
    _plank(hold=60, move=600, flare=42),
    _bottom(hold=200, move=600),
    yaw=40)

add("burpee.tuck_jump",
    pose((-3, 124), 80, (30, 126), angles(14, 258), elbow=-1, toe=-35, head=-4, hold=100, move=240),
    pose((1, 112), 90, angles(55, 70), (0, 30), elbow=-1, toe=-70, move=220),
    _toes(move=220),
    _load(move=320),
    _crouch(move=220),
    _hop(move=220),
    _plank(hold=60, move=550, flare=42),
    _bottom(hold=150, move=550),
    yaw=34)

# ------------------------------------------------------------------ explosive

_flat = (-2, 4)
_ball = rolled(_flat, 0, -60)  # the same ball of the foot with the heel raised


def _snap_arms(hip, torso, arm, foot, toe, **kw):
    return pose(hip, torso, angles(*arm), foot, elbow=-1, toe=toe, **kw)


add("explosive.snap_down",
    _snap_arms((-4, 93.5), 90, (80, 86), _ball, -60, hold=350, move=140),
    _snap_arms((-12, 84), 76, (352, 8), rolled(_flat, 0, -30), -30, move=140),
    _snap_arms((-23, 62), 52, (222, 232), _flat, 0, head=20, hold=1100, move=700),
    _snap_arms((-2, 87), 90, (272, 280), _flat, 0, hold=250, move=700),
    loop="round", yaw=28)


def _sq(**kw):
    return pose((-24, 50), 50, angles(212, 222), _flat, elbow=-1, toe=0, head=24, **kw)


add("explosive.jump_squat",
    _sq(hold=120, move=280),
    pose((1, 96), 87, angles(20, 42), rolled(_flat, 0, -55), elbow=-1, toe=-55, move=240),
    pose((1, 122), 90, angles(84, 90), (-1, 41), elbow=-1, toe=-72, hold=40, move=240),
    pose((0, 94), 84, angles(20, 42), rolled(_flat, 0, -52), elbow=-1, toe=-52, move=220),
    loop="round", yaw=30)


def _box(hip, torso, arm, near, far=None, toe=0, toe2=None, **kw):
    return pose(hip, torso, arm, near, foot2=far or near, toe=toe, toe2=toe if toe2 is None else toe2,
                elbow=-1, **kw)


add("explosive.box_jump",
    _box((-26, 54), 52, angles(212, 222), (-2, 4), head=18, hold=150, move=260),
    _box((-2, 95), 80, angles(15, 40), rolled(_flat, 0, -55), toe=-55, move=220),
    _box((12, 116), 68, angles(40, 62), (22, 62), toe=-20, move=260),
    _box((30, 82), 58, angles(350, 5), (47, 39), head=12, hold=500, move=700),
    _box((47, 122), 90, angles(268, 276), (47, 39), hold=350, move=600),
    _box((30, 108), 84, angles(285, 300), (20, 48), (47, 39), toe=-20, toe2=0, move=450),
    _box((15, 80), 76, angles(290, 310), (-2, 4), (47, 39), move=500),
    _box((0, 84), 84, angles(270, 280), (-2, 4), (22, 56), toe=0, toe2=-20, move=400),
    props=[("bench", 34, 86, 0, 35)], loop="round", yaw=28)


def _bj(hip, torso, arm, near, far=None, toe=0, toe2=None, **kw):
    return pose(hip, torso, arm, near, foot2=far or near, toe=toe, toe2=toe if toe2 is None else toe2,
                elbow=-1, **kw)


add("explosive.broad_jump",
    _bj((-74, 55), 48, angles(208, 220), (-52, 4), head=18, hold=200, move=260),
    _bj((-22, 88), 58, angles(5, 25), (-58, 14), toe=-52, move=240),
    _bj((10, 100), 66, angles(350, 8), (18, 46), toe=-10, move=260),
    _bj((34, 52), 52, angles(345, 2), (56, 4), head=18, hold=800, move=600),
    _bj((54, 87), 90, angles(268, 276), (56, 4), hold=250, move=450),
    _bj((34, 85), 90, angles(270, 280), (16, 20), (56, 4), toe=-25, toe2=0, move=450),
    _bj((2, 85), 90, angles(268, 276), (2, 4), (-24, 20), toe=0, toe2=-25, move=450),
    _bj((-30, 84), 88, angles(265, 280), (-26, 17), (-52, 4), toe=-25, toe2=0, move=450),
    loop="round", yaw=26)


def _push(deg, hand=(44, 2, 17), hand2=None, ankle=_TOES, toe=-60, hip=None, **kw):
    h, _ = plank(deg, ankle)
    hand2 = hand2 or (hand[0], hand[1], -hand[2])
    kw.setdefault("elbow", -1)
    return pose(hip or h, deg, hand, ankle, hand2=hand2, toe=toe, **kw)


add("explosive.clap_push",
    _push(6, flare=42, hold=200, move=300),
    _push(22, hand=(42, 8, 17), flare=30, move=160),
    _push(29, hand=(42, 46, 3), flare=70, hold=90, move=160),
    _push(24, hand=(43, 17, 17), flare=30, move=200),
    _push(17, flare=35, move=300),
    loop="round", yaw=50)

add("explosive.superman",
    _push(6, flare=42, hold=250, move=250),
    _push(21, flare=30, move=200),
    pose((-6, 60), 4, (97, 68, 15.5), (-88, 58), elbow=-1, toe=190, head=10, flare=10, hold=60, move=250),
    _push(17, hand=(48, 6, 17), flare=30, move=250),
    loop="round", yaw=28)


def _pull(hip, torso, thigh=278, shin=268, **kw):
    return pose(hip, torso, (0, 200, 19), angles(thigh, shin), hand2=(0, 200, -19), elbow=-1, toe=-55,
                flare=30, **kw)


add("explosive.explosive_pull",
    _pull((0, 95.2), 90, 272, 266, hold=350, move=250),
    _pull((-8, 126), 95, 280, 266, move=230),
    _pull((3, 155), 108, 298, 262, curve=-4, head=-12, hold=200, move=900),
    _pull((-8, 126), 95, 280, 266, move=900),
    props=[("bar", 0, 200)], floor=False, loop="round", yaw=34)


def _cp(y, hand, hand2=None, legs=0, z=-9, elbow=-1, **kw):
    """Facing us under a wide bar with the neck at height y."""
    hip = y - 50
    hand2 = hand2 or (-hand[0], hand[1], *hand[2:])
    return pose((0, hip, z), 90, hand, (7, hip - 82.9 + legs, z - 3 + legs), hand2=hand2,
                foot2=(-7, hip - 82.9 + legs, z - 3 + legs), elbow=elbow, elbow2=-elbow, knee=1, knee2=-1, knee_flare=84,
                toe=-70, toe2=250, **kw)


add("explosive.clap_pull",
    _cp(145.3, (24, 200, 0), hold=300, move=300),
    _cp(172, (24, 200, 0), legs=2, move=200),
    _cp(196, (24, 200, 0), legs=5, move=140),
    _cp(205, (3, 221, 9), legs=8, hold=110, move=140),
    _cp(196, (24, 204, 0), legs=5, move=150),
    _cp(184, (24, 200, 0), legs=3, move=700),
    _cp(165, (24, 200, 0), legs=1, move=700),
    props=[("bar_wide", -42, 42, 200)], view="front", loop="round", floor=False, yaw=16)

# ------------------------------------------------------------------ crawl


# These cross the floor: a hand or foot keeps its x for as long as it is down, while the body moves on evenly.
# Each pose is a quarter of the way: one diagonal pair stands while the other swings a whole stride.


def _baby(x, y, hand, hand2, knee, knee2, **kw):
    """Hands and knees with the hip at x: hands and knees by where they are on the floor; an ankle lies a shin behind its knee."""
    shin = lambda k: (k[0] - 41, k[1])
    return pose((x - 21, y), 9 if y > 47 else 11, (*hand, 16), (*shin(knee), 8), hand2=(*hand2, -16), foot2=(*shin(knee2), -8),
                toe=180, toe2=180, elbow=-1, flare=10, head=-6, move=420, **kw)


add("crawl.hands_knees",
    _baby(0, 46, (43, 2), (17, 2), (-34, 6), (-8, 6)),
    # The pelvis tips up on the side whose knee is on its way, which takes that knee off the floor.
    _baby(13, 50.6, (43, 2), (45, 14), (-6, 17), (-8, 6), hip_tilt=20),
    _baby(26, 46, (43, 2), (69, 2), (18, 6), (-8, 6)),
    _baby(39, 50.6, (71, 14), (69, 2), (18, 6), (20, 17), hip_tilt=-20),
    loop="round", travel=52, yaw=44)

# Bear: knees under the hips, a little off the floor, on the balls of the feet.
_BEAR_HIP = (-21, 55)


def _bear(hand=(30, 2), hand2=(30, 2), foot=(-61, 10), foot2=(-61, 10), hip=_BEAR_HIP, torso=2, **kw):
    hand = hand if len(hand) == 3 else (*hand, 16)
    hand2 = hand2 if len(hand2) == 3 else (*hand2, -16)
    foot = foot if len(foot) == 3 else (*foot, 9)
    foot2 = foot2 if len(foot2) == 3 else (*foot2, -9)
    kw.setdefault("elbow", -1)
    kw.setdefault("toe", -62)
    kw.setdefault("toe2", kw["toe"])
    kw.setdefault("flare", 10)
    return pose(hip, torso, hand, foot, hand2=hand2, foot2=foot2, **kw)


add("crawl.bear_hold",
    _bear(hip=(-21, 48), torso=7, foot=(-62, 8), foot2=(-62, 8), hold=500, move=900),
    _bear(hold=2600, move=600),
    _bear(hip=(-21, 56), torso=1.5, hold=200, move=600),
    _bear(hold=1200, move=900),
    yaw=30)

add("crawl.bear_lift",
    _bear(hold=250, move=600),
    _bear(hand=(34, 15), foot2=(-62, 23), hold=700, move=600),
    _bear(hold=250, move=600),
    _bear(hand2=(34, 15), foot=(-62, 23), hold=700, move=600),
    loop="round", yaw=46)



def _prowl(x, hand, hand2, foot, foot2, **kw):
    return _bear(hand=hand, hand2=hand2, foot=foot, foot2=foot2, hip=(_BEAR_HIP[0] + x, _BEAR_HIP[1]), **kw)


add("crawl.forward",
    _prowl(0, (42, 2), (18, 2), (-73, 10), (-49, 10), move=420),
    _prowl(12, (42, 2), (43, 16), (-48, 25), (-49, 10), move=420),
    _prowl(24, (42, 2), (66, 2), (-25, 10), (-49, 10), move=420),
    _prowl(36, (67, 16), (66, 2), (-25, 10), (0, 25), move=420),
    loop="round", travel=48, yaw=42)

# The same steps run backwards, with a glance back under the body now and then.
add("crawl.backward",
    _prowl(0, (42, 2), (18, 2), (-73, 10), (-49, 10), head=-10, move=500),
    _prowl(-12, (19, 16), (18, 2), (-73, 10), (-72, 25), head=-34, move=500),
    _prowl(-24, (-6, 2), (18, 2), (-73, 10), (-97, 10), head=-52, move=500),
    _prowl(-36, (-6, 2), (-5, 16), (-96, 25), (-97, 10), head=-34, move=500),
    loop="round", travel=-48, yaw=16)


def _side(z, n=0, f=0, nf=0, ff=0, up=(), **kw):
    """Sideways: z is where the body is; n/f are how far each hand is from its home, nf/ff each foot."""
    y = lambda name: 15 if name in up else 0
    return _bear(hand=(30, 2 + y("n"), 17 + n), hand2=(30, 2 + y("f"), -17 + f),
                 foot=(-61, 10 + y("nf"), 17 + nf), foot2=(-61, 10 + y("ff"), -17 + ff),
                 hip=(*_BEAR_HIP, z), move=420, **kw)


# One step to the side and one back: a hand or foot is either down where it was or on its way.
add("crawl.lateral",
    _side(-14, -14, -14, -14, -14),
    _side(-7, 0, -14, -14, 0, up=("n", "ff")),
    _side(0, 14, -14, -14, 14),
    _side(7, 14, 0, 0, 14, up=("f", "nf")),
    _side(14, 14, 14, 14, 14),
    _side(7, 14, 0, 0, 14, up=("f", "nf")),
    _side(0, 14, -14, -14, 14),
    _side(-7, 0, -14, -14, 0, up=("n", "ff")),
    loop="round", yaw=66)


def _leo(x, hand, hand2, foot, foot2):
    """Low and long: elbows bent by the ribs, knees bent out to the side just off the floor."""
    return pose((x - 20, 30), 3, (*hand, 19), (*foot, 26), hand2=(*hand2, -19), foot2=(*foot2, -26), elbow=-1, flare=22,
                knee_flare=72, toe=-62, toe2=-62, head=10, move=480)


add("crawl.leopard",
    _leo(0, (50, 2), (22, 2), (-75, 10), (-47, 10)),
    _leo(14, (50, 2), (51, 13), (-46, 22), (-47, 10)),
    _leo(28, (50, 2), (78, 2), (-19, 10), (-47, 10)),
    _leo(42, (79, 13), (78, 2), (-19, 10), (10, 22)),
    loop="round", travel=56, yaw=44)

# ------------------------------------------------------------------ timed cardio


def _step(near_leg, far_leg, near_arm, far_arm, hip=87, torso=90, move=300, **kw):
    return pose((0, hip), torso, near_arm, near_leg, hand2=far_arm, foot2=far_leg, move=move, elbow=-1,
                elbow2=-1, **kw)


_down = (0, 4)
_fwd, _bwd, _hang = angles(298, 12), angles(244, 268), angles(268, 282)
add("cardio_timed.march",
    _step(angles(338, 264), _down, _bwd, _fwd, toe=-20, toe2=0, hold=60, move=420),
    _step((3, 9), _down, _hang, _hang, toe=-25, toe2=0, move=420),
    _step(_down, angles(338, 264), _fwd, _bwd, toe=0, toe2=-20, hold=60, move=420),
    _step(_down, (3, 9), _hang, _hang, toe=0, toe2=-25, move=420),
    loop="round", yaw=40)

_run_fwd, _run_back = angles(305, 45), angles(232, 318)
add("cardio_timed.high_knees",
    _step(angles(4, 262), (-4, 10), _run_back, _run_fwd, hip=92, torso=91, toe=-30, toe2=-58, move=190),
    _step((2, 20), (-4, 17), angles(262, 350), angles(278, 8), hip=97, torso=91, toe=-55, toe2=-55, move=190),
    _step((-4, 10), angles(4, 262), _run_fwd, _run_back, hip=92, torso=91, toe=-58, toe2=-30, move=190),
    _step((-4, 17), (2, 20), angles(278, 8), angles(262, 350), hip=97, torso=91, toe=-55, toe2=-55, move=190),
    loop="round", yaw=36)


def _jack(x, hip, hx, hy, near, far, move, toe=(-36, 216), **kw):
    # knee_flare turns the soft knees towards us, over the feet, so the legs do not bow out.
    return pose((x, hip), 90, (x + hx, hy), near, hand2=(x - hx, hy), foot2=far, elbow=1, elbow2=-1,
                knee=1, knee2=-1, knee_flare=84, toe=toe[0], toe2=toe[1], move=move, **kw)


_closed = _jack(0, 86.5, 25, 84, (8, 5), (-8, 5), 380)
_half_n = _jack(5, 86, 68, 135, (23, 13), (-8, 5), 380)
_wide_n = _jack(9, 83.5, 16, 191, (33, 5), (-10, 5), 380, hold=120)
_half_f = _jack(-5, 86, 68, 135, (8, 5), (-23, 13), 380)
_wide_f = _jack(-9, 83.5, 16, 191, (10, 5), (-33, 5), 380, hold=120)
add("cardio_timed.step_jack", _closed, _half_n, _wide_n, _half_n, _closed, _half_f, _wide_f, _half_f,
    view="front", loop="round")

add("cardio_timed.jumping_jacks",
    _jack(0, 86, 26, 83, (8, 6), (-8, 6), 210),
    _jack(0, 95, 68, 135, (16, 15), (-16, 15), 210),
    _jack(0, 83.5, 14, 191, (24, 6), (-24, 6), 210),
    view="front")


def _climb(near, far, rise=0, turn=45, **kw):
    hip, s = plank(21.1, _TOES)
    h = (hip[0], hip[1] + rise)
    deg = math.degrees(math.asin((s[1] - h[1]) / 50))
    # Knees turned a little out, so neither scrapes the floor while the feet swap with a light hop.
    return pose(h, deg, (s[0] + 1, 2), near, hand2=(s[0] + 1, 2), foot2=far, elbow=-1, toe=-60, toe2=-60, move=240,
                knee_flare=turn, **kw)


add("cardio_timed.mountain_climber",
    _climb((-6, 22), _TOES),
    _climb((-46, 38), (-66, 30), rise=6, turn=55),
    _climb(_TOES, (-6, 22)),
    _climb((-66, 30), (-46, 38), rise=6, turn=55),
    loop="round", yaw=28)
