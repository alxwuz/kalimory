"""Animations: the core group."""
import math

import rig
from rig import angles, motion, polar

MOTIONS = {}


def pose(*args, **kw):
    """rig.pose with both feet pointing the same way unless the far one is given."""
    if kw.get("toe") is not None:
        kw.setdefault("toe2", kw["toe"])
    return rig.pose(*args, **kw)


def add(step, *poses, **kw):
    MOTIONS[step] = motion(*poses, **kw)
    return MOTIONS[step]


def chord(curve=0):
    return rig.chord_of(curve)


def aim(m, targets):
    """Turn elbows and knees so they land where they should. targets: {limb: point or [point per pose]},
    limbs 0, 1 = arms, 2, 3 = legs."""
    for k, where in targets.items():
        key, i = ("elbows", k) if k < 2 else ("knees", k - 2)
        last = None
        for n, p in enumerate(m["poses"]):
            want = where[n] if isinstance(where, list) else where
            if want is None:
                last = p[key][i]
                continue

            def miss(deg):
                p[key][i] = deg
                s = rig.solve(p, m)
                return math.dist(s["arms" if k < 2 else "legs"][i][1], want)

            best = min(range(-180, 181, 2), key=miss)
            while last is not None and best - last > 180:
                best -= 360
            while last is not None and best - last < -180:
                best += 360
            p[key][i] = last = best


def at(origin, angle, length, z=None):
    """A point from another by angle and length, with a depth if given."""
    x, y = polar(origin[:2], angle, length)
    return (x, y) if z is None else (x, y, z)


# ---------------------------------------------------------------- core


def _dead(near=0.0, far=0.0, **kw):
    """Knees bent over the hips; near/far: how far (0..1) that arm has gone overhead, with the other leg reaching out."""
    def leg(t):
        return angles(90 - 80 * t, 0.5 + 9 * t)
    return pose((0, 9), 180, angles(90 + 80 * near, 90.5 + 80 * near), leg(far),
                hand2=angles(90 + 80 * far, 90.5 + 80 * far), foot2=leg(near),
                toe=88 - 70 * far, toe2=88 - 70 * near, **kw)


add("core.dead_bug",
    _dead(hold=250, move=600),
    _dead(near=.5, move=600),
    _dead(near=1, hold=400, move=600),
    _dead(near=.5, move=600),
    _dead(hold=250, move=600),
    _dead(far=.5, move=600),
    _dead(far=1, hold=400, move=600),
    _dead(far=.5, move=600),
    loop="round", yaw=36)


def _tuck_hollow(lift, legs, arm_deg, hold, move, curve, **kw):
    ankle = legs
    return pose((0, 9), 180 - lift, angles(arm_deg, arm_deg + .5), (*ankle, 4), foot2=(*ankle, -4), curve=curve,
                hold=hold, move=move, **kw)


_in = at(at((0, 9), 108, 42), 4, 41)
add("core.hollow_tuck",
    _tuck_hollow(0, (48, 6), 1, 400, 900, 0, toe=0),
    _tuck_hollow(21, _in, 8, 2600, 900, 5, head=-9, nod=8, toe=15),
    _tuck_hollow(20, _in, 8, 200, 900, 5, head=-9, nod=8, toe=15),
    yaw=22)


def _hollow(lift, legs, arm_deg, hold, move, curve=0, **kw):
    ankle = at((0, 9), legs, 82.8)
    return pose((0, 9), 180 - lift, angles(arm_deg, arm_deg + .5), (*ankle, 3), foot2=(*ankle, -3), toe=legs + 8,
                curve=curve, hold=hold, move=move, **kw)


add("core.hollow",
    _hollow(0, 1, 180, 400, 1000),
    _hollow(19, 16, 163, 2600, 900, 5, head=-4, nod=5),
    _hollow(18, 15, 164, 200, 900, 5, head=-4, nod=5),
    yaw=18)

# ---------------------------------------------------------------- leg raise

_hips = dict(hand=(2, 3, 20), hand2=(2, 3, -20), elbow=-1, flare=35)


def _lying(lift, ankle, *, curve=0, **kw):
    """Shoulders stay on the floor at x = -50; lift = degrees the hips have curled up."""
    c = chord(curve)
    hip = (-50 + c * math.cos(math.radians(lift)), 9 + c * math.sin(math.radians(lift)))
    return pose(hip, 180 + lift, foot=(*ankle(hip), 4), foot2=(*ankle(hip), -4), curve=curve, **_hips, **kw)


def _bent(thigh, shin):
    return lambda hip: at(at(hip, thigh, 42), shin, 41)


add("leg_raise.lying_knee",
    _lying(0, lambda h: (48, 6), toe=0, hold=300, move=500),
    _lying(0, _bent(92, 350), toe=15, move=500),
    _lying(11, _bent(130, 8), curve=5, toe=40, hold=350, move=800),
    _lying(0, _bent(92, 350), toe=15, move=800),
    loop="round")


def _straight(a, **kw):
    return _lying(0, lambda h: at(h, a, 82.8), toe=a + 8, **kw)


add("leg_raise.lying_leg",
    _straight(5, hold=250, move=360),
    _straight(33, move=360),
    _straight(61, move=360),
    _straight(91, hold=350, move=600),
    _straight(69, move=600),
    _straight(47, move=600),
    _straight(26, move=600),
    loop="round")


def hang_hip(arm_deg, torso, curve=0, grip=(0, 200), reach=54.9):
    """The hip of a body hanging on straight arms; arm_deg points from shoulder to hand."""
    return polar(polar(grip, arm_deg + 180, reach), torso + 180, chord(curve))


def _hang(arm_deg, torso, thigh, shin=None, toe=None, curve=0, **kw):
    """Side view under a bar, legs by the directions of thigh and shin, feet together."""
    hip = hang_hip(arm_deg, torso, curve)
    ankle = at(at(hip, thigh, 41.95), thigh - 0.5 if shin is None else shin, 40.95)
    return pose(hip, torso, (0, 200), (*ankle, 4), foot2=(*ankle, -4), toe=(thigh + 15) if toe is None else toe,
                curve=curve, elbow=-1, **kw)


_bar = dict(props=[("bar", 0, 200)], floor=False, yaw=20)

add("leg_raise.hanging_knee",
    _hang(90, 90, 270, hold=350, move=450),
    _hang(85, 97, 330, 265, 300, curve=2, move=450),
    _hang(78, 110, 43, 265, 300, curve=7, nod=8, hold=400, move=700),
    _hang(85, 97, 330, 265, 300, curve=2, move=700),
    loop="round", **_bar)

add("leg_raise.hanging_leg",
    _hang(90, 90, 270, toe=285, hold=350, move=360),
    _hang(86, 94, 301, move=360),
    _hang(82, 99, 332, curve=2, move=360),
    _hang(77, 106, 366, curve=4, nod=6, hold=400, move=550),
    _hang(82, 99, 332, curve=2, move=550),
    _hang(86, 94, 301, move=550),
    loop="round", **_bar)

add("leg_raise.toes_to_bar",
    _hang(90, 90, 270, toe=285, hold=300, move=260),
    _hang(83, 96, 310, move=260),
    _hang(76, 104, 350, curve=2, move=260),
    _hang(69, 114, 390, curve=4, move=260),
    _hang(64, 129, 456, 453, toe=20, curve=6, nod=8, hold=400, move=450),
    _hang(69, 114, 390, curve=4, move=450),
    _hang(76, 104, 350, curve=2, move=450),
    _hang(83, 96, 310, move=450),
    loop="round", **_bar)

# ---------------------------------------------------------------- L-sit


def _support(hand_x, hand_y, arm_deg, torso, curve=0, reach=54.7):
    """The hip of a body propped on straight arms; arm_deg points from the hand to the shoulder."""
    return polar(polar((hand_x, hand_y), arm_deg, reach), torso + 180, chord(curve))


def _lsit(hip, torso, hand, near, far, toe, toe2=None, z=17, **kw):
    return pose(hip, torso, (*hand, z), near, hand2=(*hand, -z), foot2=far, toe=toe,
                toe2=toe if toe2 is None else toe2, elbow=-1, **kw)


_seat = dict(near=(72, 6, 4), far=(72, 6, -4), toe=82)
add("l_sit.foot_supported",
    _lsit((-8, 9), 74, (11, 2), curve=4, hold=500, move=1000, **_seat),
    _lsit(_support(11, 2, 89, 59, 8), 59, (11, 2), curve=8, head=6, nod=-6, hold=2600, move=900, **_seat),
    yaw=22)


def _knees(hip, thigh, shin):
    return at(at(hip, thigh, 42), shin, 41)


def _both(hip, thigh, shin, z=4):
    a = _knees(hip, thigh, shin)
    return (*a, z), (*a, -z)


_T = _support(0, 2, 87, 52, 11)
_tuck_n, _tuck_f = _both(_T, 58, 293)
add("l_sit.tuck",
    _lsit((-10, 10), 72, (0, 2), (24, 5, 4), (24, 5, -4), 0, curve=6, hold=400, move=900),
    _lsit(_T, 52, (0, 2), _tuck_n, _tuck_f, -15, curve=9, head=6, nod=-8, hold=2600, move=900),
    yaw=24)

_out = (*at(_T, 2, 82.8), 7)
add("l_sit.one_leg",
    _lsit(_T, 52, (0, 2), _tuck_n, _tuck_f, -15, curve=9, head=6, hold=500, move=900),
    _lsit(_T, 52, (0, 2), _out, _tuck_f, 14, -15, curve=9, head=6, nod=-8, hold=2600, move=1000),
    yaw=30)

_P = (-5, 45.6)
_pt_n, _pt_f = _both(_P, 58, 300)


def _ell(a, **kw):
    end = at(_P, a, 82.8)
    return _lsit(_P, 84, (0, 40), (*end, 3), (*end, -3), a + 6, z=15, curve=3, **kw)


_half = _knees(_P, 25, 340)
add("l_sit.full",
    _lsit(_P, 84, (0, 40), _pt_n, _pt_f, -30, z=15, curve=3, hold=350, move=700),
    _lsit(_P, 84, (0, 40), (*_half, 3), (*_half, -3), -10, z=15, curve=3, move=700),
    _ell(2, head=4, hold=2600, move=900),
    props=[("parallel", 0, 38)], yaw=34)


def _vee(arm_deg, torso, legs, curve, **kw):
    hip = _support(-8, 2, arm_deg, torso, curve)
    end = at(hip, legs, 82.8)
    return _lsit(hip, torso, (-8, 2), (*end, 3), (*end, -3), legs + 6, curve=curve, **kw)


add("l_sit.v_sit",
    _vee(87, 68, 2, 10, hold=600, move=700),
    _vee(98, 92, 30, 7, move=700),
    _vee(111, 114, 58, 5, head=-22, hold=2600, move=1000),
    yaw=20)

add("l_sit.manna",
    _vee(108, 110, 52, 6, head=-12, hold=400, move=600),
    _vee(104, 130, 84, 6, head=-18, move=600),
    _vee(99, 150, 112, 5, head=-24, move=600),
    _vee(93, 186, 138, 3, head=-32, move=600),
    _vee(88, 206, 168, 2, head=-40, hold=2600, move=1200),
    yaw=20)

# ---------------------------------------------------------------- front lever
# Straight arms; the hips stay close under the bar, so the arms slope back to it.


def _lever(sx, torso, near, far=None, curve=0, out=-3, out2=None, toe=None, toe2=None, **kw):
    """Hanging with the shoulders at x = sx. near/far: (thigh, shin) directions."""
    arm_deg = math.degrees(math.acos(-sx / 54.9))
    far = far or near
    return pose(hang_hip(arm_deg, torso, curve), torso, (0, 200), angles(*near, out),
                foot2=angles(*far, out if out2 is None else out2), elbow=-1, curve=curve,
                toe=near[1] + 12 if toe is None else toe, toe2=far[1] + 12 if toe2 is None else toe2, **kw)


def _down(**kw):
    """A still, active hang: the start of a lever."""
    return _lever(0, 90, (270, 269.5), toe=285, toe2=285, **kw)


_high = dict(props=[("bar", 0, 200)], floor=False, yaw=16)
TUCKED = (150, 335)

add("front_lever.tuck",
    _lever(-10, 128, (100, 300), curve=6, hold=300, move=1000),
    _lever(-22, 176, TUCKED, curve=8, nod=10, hold=2600, move=1300),
    **_high)

add("front_lever.adv_tuck",
    _lever(-24, 178, TUCKED, curve=7, nod=10, hold=300, move=800),
    _lever(-30, 180, (90, 0), nod=10, hold=2600, move=1300),
    **_high)

add("front_lever.one_leg",
    _lever(-26, 177, TUCKED, curve=6, nod=10, hold=300, move=800),
    _lever(-34, 180, (0, 359.5), TUCKED, toe=8, toe2=347, nod=10, hold=2600, move=1300),
    **_high)

add("front_lever.straddle",
    _lever(-28, 178, TUCKED, curve=6, out=14, nod=10, hold=200, move=900),
    _lever(-37, 180, (-5, -5.5), (6, 5.5), out=40, toe=3, toe2=14, nod=10, hold=2600, move=1400),
    props=[("bar", 0, 200)], floor=False, yaw=22)

add("front_lever.full",
    _lever(-30, 178, (90, 0), curve=3, nod=10, hold=200, move=900),
    _lever(-43, 180, (0, 359.5), toe=8, toe2=8, curve=2, nod=10, hold=2600, move=1500),
    **_high)

# ---------------------------------------------------------------- back lever


def _cat(arm_deg, torso, thigh, shin, curve=0, reach=54.6, out=-3, **kw):
    """Anywhere on the way round a skin the cat."""
    return pose(hang_hip(arm_deg, torso, curve, reach=reach), torso, (0, 200), angles(thigh, shin, out),
                elbow=-1, curve=curve, toe=shin + 20, **kw)


_hung = dict(props=[("bar", 0, 200)], floor=False, yaw=26)
_GERMAN = (114, 402, 264, 258)

add("back_lever.skin_the_cat",
    _cat(90, 90, 270, 269.5, hold=300, move=600),
    _cat(83, 135, 55, 280, curve=8, move=550),
    _cat(79, 180, 128, 325, curve=9, move=550),
    _cat(79, 225, 180, 15, curve=9, move=550),
    _cat(81, 270, 225, 55, curve=9, move=600),
    _cat(95, 315, 262, 130, curve=8, move=700),
    _cat(108, 360, 275, 215, curve=5, move=800),
    _cat(*_GERMAN, nod=6, hold=700, move=1200),
    **_hung)

add("back_lever.german_hang",
    _cat(95, 315, 262, 130, curve=8, hold=400, move=900),
    _cat(108, 360, 275, 215, curve=5, move=900),
    _cat(*_GERMAN, nod=6, hold=2600, move=1600),
    _cat(115, 403, 265, 260, nod=6, hold=300, move=1600),
    **_hung)


def _back(sx, torso, near, far=None, curve=0, out=-3, toe=None, toe2=None, **kw):
    """Behind the bar with the shoulders at x = sx."""
    arm_deg = math.degrees(math.acos(-sx / 54.6))
    far = far or near
    return pose(hang_hip(arm_deg, torso, curve, reach=54.6), torso, (0, 200), angles(*near, out),
                foot2=angles(*far, out), elbow=-1, curve=curve, toe=near[1] if toe is None else toe,
                toe2=far[1] if toe2 is None else toe2, **kw)


def _inverted(**kw):
    """Upside down and tucked under the bar: where a back lever is lowered from."""
    return _back(-12, 270, (228, 55), curve=8, **kw)


_FOLD = (322, 190)

add("back_lever.tuck",
    _inverted(hold=300, move=900),
    _back(6, 315, (270, 135), curve=8, move=900),
    _back(24, 360, _FOLD, curve=8, head=10, hold=2600, move=1400),
    **_hung)

add("back_lever.adv_tuck",
    _inverted(hold=300, move=800),
    _back(8, 317, (272, 135), curve=8, move=800),
    _back(26, 358, _FOLD, curve=7, head=10, hold=300, move=900),
    _back(30, 360, (270, 180), head=10, hold=2600, move=1400),
    **_hung)

add("back_lever.one_leg",
    _inverted(hold=300, move=800),
    _back(10, 318, (255, 120), curve=8, move=800),
    _back(28, 358, _FOLD, curve=6, head=10, hold=300, move=900),
    _back(34, 360, (180, 179.5), _FOLD, toe=172, toe2=190, head=10, hold=2600, move=1400),
    props=[("bar", 0, 200)], floor=False, yaw=30)

add("back_lever.straddle",
    _inverted(hold=300, move=800),
    _back(14, 318, (228, 90), curve=6, out=16, move=900),
    _back(38, 360, (186, 185.5), (173, 172.5), out=40, toe=178, toe2=165, head=10, hold=2600, move=1500),
    props=[("bar", 0, 200)], floor=False, yaw=22)

add("back_lever.full",
    _inverted(hold=300, move=800),
    _back(16, 315, (132, 131.5), move=900),
    _back(33, 340, (158, 157.5), head=6, move=700),
    _back(43, 360, (180, 179.5), toe=172, toe2=172, head=10, hold=2600, move=1600),
    props=[("bar", 0, 200)], floor=False, yaw=18)


def _hef(hip, torso, legs=(268, 262), curve=0, **kw):
    """Bar behind the back, hands underneath it a little wider than the shoulders."""
    return pose(hip, torso, (0, 200, 21), angles(*legs, -3), hand2=(0, 200, -21), elbow=-1, curve=curve,
                toe=legs[1] - 20, flare=8, **kw)


_LOW = hang_hip(112, 50, reach=54.0)
_hef_path = [(_LOW, 50, (262, 256), 0), ((5, 133), 66, (264, 256), -3), ((19, 160), 85, (270, 262), -4),
             ((17, 184), 85, (276, 270), 0), ((10, 204), 90, (277, 272), 0)]
add("back_lever.hefesto",
    *[_hef(*_hef_path[i][:3], curve=_hef_path[i][3], hold=h, move=mv)
      for i, h, mv in ((0, 400, 800), (1, 0, 800), (2, 0, 800), (3, 0, 800), (4, 600, 900), (3, 0, 900), (2, 0, 900),
                       (1, 0, 900))],
    props=[("bar", 0, 200)], floor=False, yaw=30, loop="round")

# ---------------------------------------------------------------- side plank (facing us, head to the right)

_S = (131, 31)


def _line(ankle, shoulder, sag, leg=83.0):
    """Hip and torso of a side plank: the bottom leg from the ankle, the hip `sag` degrees off a straight line."""
    base = math.degrees(math.atan2(shoulder[1] - ankle[1], shoulder[0] - ankle[0]))
    socket = polar(ankle, base + sag, leg)
    torso = math.degrees(math.atan2(shoulder[1] - socket[1], shoulder[0] - socket[0])) + 8.5
    return polar(socket, torso + 90, 8), torso


def _joints(hip, torso):
    """Top hip socket, neck, top shoulder."""
    neck = polar(hip, torso, 50)
    return polar(hip, torso + 90, 8), neck, polar(neck, torso + 90, 15.5)


def _on_hip(hip, torso):
    return (*polar(polar(hip, torso, 8), torso + 90, 13), 5)


def _side(sag, *, ankle=(0, 5), top_hand=None, top_foot=None, straight=False, shoulder=_S, **kw):
    hip, torso = _line(ankle, shoulder, sag)
    socket, neck, top = _joints(hip, torso)
    # The forearm points at us, square to the body; a straight arm goes to the floor under the shoulder.
    hand = (shoulder[0], 2, 0) if straight else (shoulder[0], 3, 27)
    if top_foot is None:
        aim_at = (ankle[0] - 2, ankle[1] + 8)
        way = math.degrees(math.atan2(aim_at[1] - socket[1], aim_at[0] - socket[0]))
        top_foot = (*polar(socket, way, 82.5), 0)
    return pose(hip, torso, hand, (*ankle, 0), hand2=top_hand or _on_hip(hip, torso), foot2=top_foot,
                elbow=-1, elbow2=-1, knee=1, knee2=-1, **kw)


def _propped(m, shoulder=_S):
    """The support elbow on the floor, straight under the shoulder."""
    aim(m, {0: (shoulder[0], 3, 0)})


def _knee_side(sag, **kw):
    knee = (42, 6)
    hip, torso = _line(knee, _S, sag, 42)
    low = polar(hip, torso - 90, 8)
    top = polar(hip, torso + 90, 8)
    way = math.degrees(math.atan2(knee[1] - low[1], knee[0] - low[0]))
    second = polar(top, way - 3, 42)
    p = pose(hip, torso, (_S[0], 3, 27), (knee[0] - 8, 7, -40), hand2=_on_hip(hip, torso),
             foot2=(second[0] - 8, second[1] + 1, -40), elbow=-1, elbow2=-1, toe=185, toe2=185, **kw)
    return p, (*knee, 0), (*second, 0)


_a, _k1, _k2 = _knee_side(-17, hold=400, move=900)
_b, _k3, _k4 = _knee_side(0, hold=2600, move=900)
_m = add("side.knee_plank", _a, _b, view="front", yaw=12)
_propped(_m)
aim(_m, {2: [_k1, _k3], 3: [_k2, _k4]})

_propped(add("side.plank",
             _side(-6.5, hold=400, move=900),
             _side(0, hold=2600, move=900),
             view="front", yaw=14))

_propped(add("side.hip_lift",
             _side(7, hold=350, move=750),
             _side(-1.5, move=750),
             _side(-10, hold=200, move=500),
             _side(-1.5, move=500),
             view="front", yaw=14, loop="round"))

_ST = (123, 57)
_h, _t = _line((0, 5), _ST, 0)
_sock, _neck, _top = _joints(_h, _t)
_star = dict(straight=True, shoulder=_ST)
add("side.star",
    _side(0, hold=500, move=900, **_star),
    _side(0, top_hand=(*polar(_top, _t + 58, 54.8), 4), top_foot=(*polar(_sock, _t + 180 - 16, 82.8), 0),
          move=900, **_star),
    _side(0, top_hand=(*polar(_top, 92, 54.8), 0), top_foot=(*polar(_sock, _t + 180 - 32, 82.8), 0),
          toe2=190, hold=2600, move=1100, **_star),
    view="front", yaw=14)

# ---------------------------------------------------------------- human flag (facing us, the pole on the left)

POLE = [("pole", 0)]
_TOP, _LOWH = (0, 160), (0, 40)


def _flag_neck(torso):
    """Where the neck goes so that both arms stay straight on a pole, the body at this angle."""
    x, y = 34.0, 100.0
    off = polar((0, 0), torso - 90, 15.5)
    for _ in range(60):
        for hand, s in ((_TOP, 1), (_LOWH, -1)):
            sx, sy = x + s * off[0], y + s * off[1]
            d = math.hypot(sx - hand[0], sy - hand[1])
            k = (54.6 - d) / d
            x, y = x + (sx - hand[0]) * k * .7, y + (sy - hand[1]) * k * .7
    return x, y


def _flag(torso, near, far=None, out=0, out2=None, toe=None, toe2=None, **kw):
    """near = the upper leg (thigh, shin), far = the lower one."""
    far = far or near
    return pose(polar(_flag_neck(torso), torso, -50), torso, _TOP, angles(*near, out), hand2=_LOWH,
                foot2=angles(*far, out if out2 is None else out2), elbow=1, elbow2=-1, knee=1, knee2=1,
                toe=near[1] if toe is None else toe, toe2=far[1] if toe2 is None else toe2, **kw)


def _flag_tuck(torso, **kw):
    return _flag(torso, (torso + 30, torso + 165), out=28, toe=torso + 185, toe2=torso + 185, **kw)


_pole = dict(props=POLE, view="front", yaw=14)

add("human_flag.tuck",
    _flag_tuck(138, hold=300, move=800),
    _flag_tuck(158, move=800),
    _flag_tuck(180, nod=4, hold=2600, move=1100),
    **_pole)

add("human_flag.one_leg",
    _flag_tuck(140, hold=300, move=800),
    _flag_tuck(180, hold=300, move=900),
    _flag(180, (0, 359.5), (210, 345), out=0, out2=28, toe=350, toe2=5, nod=4, hold=2600, move=1100),
    **_pole)

add("human_flag.straddle",
    _flag_tuck(140, hold=300, move=800),
    _flag_tuck(176, hold=200, move=900),
    _flag(180, (27, 26.5), (333, 332.5), toe=22, toe2=338, nod=4, hold=2600, move=1100),
    **_pole)

add("human_flag.full",
    _flag_tuck(138, hold=300, move=800),
    _flag(156, (333, 332.5), (324, 323.5), move=900),
    _flag(180, (0, 359.5), toe=356, toe2=4, nod=4, hold=2600, move=1300),
    **_pole)


def _upright(neck, feet, **kw):
    """Side on to the pole: the outer arm reaches over to the top grip, the inner arm pushes on the low one."""
    return pose((neck[0], neck[1] - 50), 90, (0, 183, -13), (feet[0] + 6, feet[1]), hand2=(0, 95),
                foot2=(feet[0] - 6, feet[1]), elbow=-1, elbow2=1, knee=1, knee2=-1, toe=-72, toe2=252,
                head=-6, **kw)


add("human_flag.vertical",
    _upright((21, 141), (22, 8), hold=500, move=800),
    _upright((21, 149), (23, 17), hold=2600, move=900),
    props=POLE, view="front", yaw=20)

# ---------------------------------------------------------------- rollout

_KN = (0, 6)


def _roll(thigh, torso, curve=2, **kw):
    """Kneeling with the knees planted; thigh points from knee to hip, the arms stay long."""
    hip = polar(_KN, thigh, 42)
    shoulder = polar(hip, torso, chord(curve))
    hand = (shoulder[0] + math.sqrt(max(54.6 ** 2 - (shoulder[1] - 2) ** 2, 4)), 2)
    return pose(hip, torso, hand, (-40.9, 8), elbow=-1, toe=187, curve=curve, head=-2, **kw)


add("rollout.kneeling",
    _roll(98, 14, 3, hold=400, move=600),
    _roll(72, 13, move=600),
    _roll(46, 14, move=600),
    _roll(24, 16, hold=350, move=450),
    _roll(46, 15, move=450),
    _roll(72, 14, 3, move=450),
    loop="round", props=[("slider_hands",)], yaw=24)


def _standing_roll(deg, torso, curve=2, **kw):
    hip = polar((0, 9), deg, 82.8)
    shoulder = polar(hip, torso, chord(curve))
    hand = (shoulder[0] + math.sqrt(max(54.6 ** 2 - (shoulder[1] - 2) ** 2, 14 ** 2)), 2)
    return pose(hip, torso, hand, (0, 9), elbow=-1, toe=-60, curve=curve, head=-2, **kw)


add("rollout.standing",
    _standing_roll(93, -55, 4, hold=350, move=550),
    _standing_roll(72, -41, 3, move=550),
    _standing_roll(50, -25, 3, move=550),
    _standing_roll(29, -10, move=550),
    _standing_roll(9, 5, hold=350, move=450),
    _standing_roll(29, -10, move=450),
    _standing_roll(50, -25, 3, move=450),
    _standing_roll(72, -41, 3, move=450),
    loop="round", props=[("slider_hands",)], yaw=22)

_BENCH_S = (-50, 49)
_flag_bench = [("bench", -84, 62, 0, 39)]


def _dragon(deg, legs=None, **kw):
    """Shoulders on the bench, hands holding it behind the head, the body raised deg above it."""
    hip = polar(_BENCH_S, deg, 50)
    if legs:
        end = at(at(hip, legs[0], 42), legs[1], 41)
        toe = legs[1] + 20
    else:
        end, toe = at(hip, deg, 82.8), deg + 8
    return pose(hip, deg + 180, (-75, 41, 15), (*end, 3), hand2=(-75, 41, -15), foot2=(*end, -3), toe=toe,
                head=-deg, elbow=-1, flare=12, **kw)


add("rollout.tuck_dragon",
    _dragon(0, (100, 352), hold=400, move=700),
    _dragon(26, (122, 350), move=700),
    _dragon(52, (140, 345), hold=2600, move=1000),
    props=_flag_bench, yaw=22)

add("rollout.dragon_negative",
    _dragon(70, hold=500, move=750),
    _dragon(53, move=750),
    _dragon(37, move=750),
    _dragon(21, move=750),
    _dragon(6, hold=300, move=500),
    _dragon(8, (105, 350), move=600),
    _dragon(56, (140, 345), hold=150, move=600),
    props=_flag_bench, loop="round", yaw=22)

add("rollout.dragon",
    _dragon(72, hold=400, move=450),
    _dragon(52, move=450),
    _dragon(31, move=450),
    _dragon(10, hold=250, move=350),
    _dragon(31, move=350),
    _dragon(52, move=350),
    props=_flag_bench, loop="round", yaw=18)

# ---------------------------------------------------------------- rotation


def _twist(side, **kw):
    """Sitting leaning back, the hands taken to one side of the hips (1 = near, -1 = far, 0 = middle)."""
    hand = (14, 38, 0) if side == 0 else (1, 22, side * 31)
    return pose((0, 10), 121, (hand[0] + 1, hand[1], hand[2] + 3), (50, 4, 5), hand2=(hand[0] - 1, hand[1], hand[2] - 3),
                foot2=(50, 4, -5), toe=0, elbow=-1, flare=22, twist=-38 * side, look=26 * side, curve=1, **kw)


add("rotation.russian_twist",
    _twist(1, hold=300, move=500),
    _twist(0, move=500),
    _twist(-1, hold=300, move=500),
    _twist(0, move=500),
    loop="round", yaw=52)


def _sweep(m, degs, reach=84.3):
    """Put the feet straight out from each hip socket, turned degs from upright to the near side."""
    for p, deg in zip(m["poses"], degs):
        a = math.radians(deg)
        for i, leg in enumerate(rig.solve(p, m)["legs"]):
            x, y, z = leg[0]
            k = -3 if i == 0 else 3
            p["feet"][i] = (x, y + reach * math.cos(a) - k * math.sin(a), z + reach * math.sin(a) + k * math.cos(a))


def _wiper(deg, **kw):
    """Lying, legs up; deg = how far they have gone over, + to the near side."""
    r, a = 84.3, math.radians(deg)
    feet = [(0, 9 + r * math.cos(a), s * 3 + r * math.sin(a)) for s in (1, -1)]
    return pose((0, 9), 180, (-49, 3, 69), feet[0], hand2=(-49, 3, -69), foot2=feet[1], elbow=-1, flare=80,
                hip_twist=-.3 * deg, toe=92, **kw)


_m = add("rotation.lying_wiper",
    _wiper(60, hold=350, move=450),
    _wiper(40, move=450),
    _wiper(20, move=450),
    _wiper(0, move=450),
    _wiper(-20, move=450),
    _wiper(-40, move=450),
    _wiper(-60, hold=350, move=450),
    yaw=58)
_sweep(_m, (60, 40, 20, 0, -20, -40, -60))

_wide = dict(props=[("bar_wide", -45, 45, 200)], view="front", floor=False)


def _knee_wiper(deg, **kw):
    """Facing us, knees up at chest height, turned deg to the picture's right."""
    a = math.radians(deg)
    feet = [(s * 6 + 20 * math.sin(a), 86, 6 + 14 * math.cos(a)) for s in (1, -1)]
    return pose((0, 97, 6), 90, (22, 199, 0), feet[0], hand2=(-22, 199, 0), foot2=feet[1], elbow=-1, elbow2=1,
                knee=1, knee2=1, knee_flare=90 - deg, tilt=-10, nod=8, hip_twist=-.45 * deg, toe=262, toe2=278, **kw)


add("rotation.hanging_knee_wiper",
    *[_knee_wiper(d, hold=h, move=420) for d, h in ((62, 300), (31, 0), (0, 0), (-31, 0), (-62, 300))],
    yaw=18, **_wide)


def _high_wiper(deg, **kw):
    """Facing us, leaning back with the hips high, straight legs up to the bar and turned deg."""
    r, a = 84.3, math.radians(deg)
    feet = [(s * 3 + r * math.sin(a), 114 + r * math.cos(a), 39) for s in (1, -1)]
    return pose((0, 114, 37), 90, (22, 199, 0), feet[0], hand2=(-22, 199, 0), foot2=feet[1], elbow=-1, elbow2=1,
                tilt=-50, nod=20, hip_twist=-.35 * deg, toe=90 - deg, toe2=90 - deg, **kw)


_ds = (60, 40, 20, 0, -20, -40, -60)
_m = add("rotation.hanging_wiper",
         *[_high_wiper(d, hold=300 if abs(d) == 60 else 0, move=450) for d in _ds], yaw=26, **_wide)
for _p, _d in zip(_m["poses"], _ds):
    _a = math.radians(_d)
    for _i, _leg in enumerate(rig.solve(_p, _m)["legs"]):
        _x, _y, _z = _leg[0]
        _k = -3 if _i == 0 else 3
        _p["feet"][_i] = (_x + 84.3 * math.sin(_a) + _k * math.cos(_a), _y + 84.3 * math.cos(_a) - _k * math.sin(_a), _z + 2)

# ---------------------------------------------------------------- front core


def _bug(near=0.0, far=0.0, **kw):
    """near/far: how far (0..1) that arm has gone overhead; the leg on the other side lowers with it."""
    return pose((0, 9), 180, angles(90 + 82 * near, 90.5 + 82 * near), angles(90 - 80 * far, 89.5 - 80 * far),
                hand2=angles(90 + 82 * far, 90.5 + 82 * far), foot2=angles(90 - 80 * near, 89.5 - 80 * near),
                toe=108 - 80 * far, toe2=108 - 80 * near, **kw)


add("front_core.straight_leg_bug",
    _bug(near=1, hold=450, move=800),
    _bug(near=0.5, move=800),
    _bug(hold=250, move=800),
    _bug(far=0.5, move=800),
    _bug(far=1, hold=450, move=800),
    yaw=36)

_TOES = (-84, 9)


def _on_forearms(shoulder, elbow, hip=None, ankle=None, **kw):
    """Forearms flat with the elbow planted; straight from the ankles unless a hip is given."""
    ankle = ankle or _TOES
    if hip is None:
        d = math.dist(shoulder, ankle)
        deg = math.degrees(math.atan2(shoulder[1] - ankle[1], shoulder[0] - ankle[0]))
        hip = polar(ankle, deg, min(d - 50, 82.9))
    torso = math.degrees(math.atan2(shoulder[1] - hip[1], shoulder[0] - hip[0]))
    return pose(hip, torso, (elbow[0] + 27, 3, 11), (*ankle, 7), hand2=(elbow[0] + 27, 3, -11), foot2=(*ankle, -7),
                elbow=-1, toe=-62, head=2, **kw)


def _elbows(m, elbow):
    aim(m, {0: (elbow[0], elbow[1], 15.5), 1: (elbow[0], elbow[1], -15.5)})


def _shoulder_for(elbow, ankle, length=132.9):
    """Where the shoulder is for a straight body of this length, resting on the elbow."""
    best = min(range(0, 1200), key=lambda k: abs(math.dist(polar(elbow, 60 + k * .05, 28), ankle) - length))
    return polar(elbow, 60 + best * .05, 28)


_PEL = (48, 3)
_m = add("core.plank",
         _on_forearms(_shoulder_for(_PEL, _TOES, 130), _PEL, hip=(-2, 10), hold=500, move=900),
         _on_forearms(_shoulder_for(_PEL, _TOES), _PEL, hold=2600, move=1000),
         _on_forearms(polar(_shoulder_for(_PEL, _TOES), 90, .8), _PEL, hold=200, move=1000),
         yaw=24)
_elbows(_m, _PEL)

_EL = (59, 3)
_m = add("front_core.long_lever",
         _on_forearms(_shoulder_for(_EL, _TOES, 130), _EL, hip=(-2, 10), hold=500, move=900),
         _on_forearms(_shoulder_for(_EL, _TOES), _EL, curve=2, hold=2600, move=1000),
         yaw=22)
_elbows(_m, _EL)


def _walk(deg, near, far, near_y=2, far_y=2, **kw):
    hip = polar(_TOES, deg, 82.9)
    return pose(hip, deg, (near, near_y, 16), (*_TOES, 7), hand2=(far, far_y, -16), foot2=(*_TOES, -7),
                elbow=-1, toe=-60, head=2, flare=65, **kw)


add("front_core.walkout",
    _walk(21.2, 48, 48, hold=350, move=300),
    _walk(20.3, 57, 48, near_y=10, move=300),
    _walk(19.4, 66, 48, move=300),
    _walk(17.5, 66, 65, far_y=10, move=300),
    _walk(15.6, 66, 82, move=300),
    _walk(14.9, 74, 82, near_y=10, move=300),
    _walk(14.2, 82, 82, hold=500, move=300),
    yaw=34)

_SEL = (48, 3)


def _saw(back, **kw):
    """The shoulders `back` behind the elbows; the feet slide with them."""
    shoulder = (_SEL[0] - back, 3 + math.sqrt(28 ** 2 - back ** 2))
    ankle = (shoulder[0] - math.sqrt(132.6 ** 2 - (shoulder[1] - 9) ** 2), 9)
    return _on_forearms(shoulder, _SEL, ankle=ankle, **kw)


_m = add("front_core.body_saw", _saw(-6, hold=300, move=1100), _saw(5, move=600), _saw(15, hold=300, move=1100),
         props=[("slider_feet",)], yaw=24)
_elbows(_m, _SEL)

# ---------------------------------------------------------------- twist control

_PH = polar(_TOES, 21.2, 82.9)
_PS = polar(_TOES, 21.2, 132.9)
_HX = _PS[0] - 1


def _plank(hand=None, hand2=None, foot=None, foot2=None, toe=-60, toe2=-60, **kw):
    """A high plank, hands under the shoulders and feet wide."""
    return pose(_PH, 21.2, hand or (_HX, 2, 16), foot or (*_TOES, 24), hand2=hand2 or (_HX, 2, -16),
                foot2=foot2 or (*_TOES, -24), elbow=-1, toe=toe, toe2=toe2, head=2, **kw)


def _ahead(z):
    return (*polar(_PS, 2, 54.7), z)


add("twist_control.plank_reach",
    _plank(hold=300, move=800),
    _plank(hand=_ahead(13), hold=900, move=800),
    _plank(hold=300, move=800),
    _plank(hand2=_ahead(-13), hold=900, move=800),
    loop="round", yaw=42)

_up_leg = polar(_PH, 191.5, 82.8)


def _up_hand(z):
    return (_HX + 37, 16, z)


add("twist_control.arm_leg_reach",
    _plank(hold=300, move=700),
    _plank(hand=_up_hand(16), foot2=(*_up_leg, -20), toe2=215, hold=900, move=700),
    _plank(hold=300, move=700),
    _plank(hand2=_up_hand(-16), foot=(*_up_leg, 20), toe=215, hold=900, move=700),
    loop="round", yaw=36)


def _knee_in(tuck, **kw):
    """Side plank; tuck 0..1 draws the top knee up toward the chest."""
    hip, torso = _line((0, 5), _S, 0)
    socket, _, _ = _joints(hip, torso)
    straight = (*polar(socket, math.degrees(math.atan2(16 - socket[1], -2 - socket[0])), 82.5), 0)
    knee_s = (*polar(socket, torso + 182, 42), 0)
    knee_t = (socket[0] + 33, socket[1] - 2, 26)
    ankle_t = (socket[0] - 2, socket[1] - 12, 34)

    def between(a, b):
        return tuple(x + (y - x) * tuck for x, y in zip(a, b))

    # Halfway the knee comes forward toward us at hip height, so it never drops to the floor.
    bulge = 4 * tuck * (1 - tuck)
    knee = tuple(k + lift * bulge for k, lift in zip(between(knee_s, knee_t), (6, 12, 22)))
    return _side(0, top_foot=between(straight, ankle_t), **kw), knee


_ps = [_knee_in(0, hold=350, move=600), _knee_in(.5, move=600), _knee_in(1, hold=400, move=700), _knee_in(.5, move=700)]
_m = add("twist_control.knee_tuck", *[p for p, _ in _ps], view="front", yaw=18, loop="round")
_propped(_m)
aim(_m, {3: [k for _, k in _ps]})
# The straight leg keeps the knee turn of the bent one, so it starts bending forward.
_m["poses"][0]["knees"][1] = _m["poses"][1]["knees"][1]

_low_box = [("bench", -18, 10, 0, 24)]
_UP = (-4, 30)

_propped(add("twist_control.feet_raised",
             _side(-7.5, ankle=_UP, hold=500, move=900),
             _side(0, ankle=_UP, hold=2600, move=900),
             view="front", yaw=16, props=_low_box))

_propped(add("twist_control.raised_hip_lift",
             _side(.5, ankle=_UP, hold=400, move=1300),
             _side(-3.5, ankle=_UP, move=300),
             _side(-7.5, ankle=_UP, hold=250, move=900),
             _side(-3.5, ankle=_UP, move=200),
             view="front", yaw=16, props=_low_box, loop="round"))

# ---------------------------------------------------------------- anti rotation
# Facing us, side-on to the post on the left: the hands press straight out toward us.


def _press(hip, out, feet, **kw):
    y = hip[1] + 37
    z = 52.5 if out else 15
    return pose(hip, 90, (3, y, z), feet[0], hand2=(-3, y, z), foot2=feet[1], elbow=-1, elbow2=1, **kw)


def _press_motion(step, hip, feet, knees, poses, toes=(None, None)):
    post = -82
    ps = [_press(hip, out, feet, toe=toes[0], toe2=toes[1], hold=h, move=mv) for out, h, mv in poses]
    y = hip[1] + 37
    m = add(step, *ps, view="front", yaw=-50, props=[("pole", post), ("band_hand", post, y)])
    neck_y = hip[1] + 50
    elbows = [None if out else ((17, neck_y - 26, -1), (-17, neck_y - 26, -1)) for out, _, _ in poses]
    aim(m, {0: [e and e[0] for e in elbows], 1: [e and e[1] for e in elbows]})
    aim(m, {2: knees[0], 3: knees[1]})
    # A straight arm keeps the elbow turn of the bent one, so it does not spin on the way.
    for side in (0, 1):
        turn = next((p["elbows"][side] for p, (out, _, _) in zip(m["poses"], poses) if not out), None)
        for p, (out, _, _) in zip(m["poses"], poses):
            if out and turn is not None:
                p["elbows"][side] = turn


# The knee nearest the post is down, the outside foot is flat in front.
_half_feet = ((11, 4, 40), (-10, 10, -40))
_half_knees = ((10, 45, 41), (-9, 6, 1))

_press_motion("anti_rotation.half_kneeling_hold", (0, 48), _half_feet, _half_knees,
              [(False, 500, 1100), (True, 2600, 1100)], toes=(None, 262))

_press_motion("anti_rotation.half_kneeling_press", (0, 48), _half_feet, _half_knees,
              [(False, 350, 900), (True, 800, 900)], toes=(None, 262))

_press_motion("anti_rotation.standing_press", (0, 84), ((11, 4, 0), (-11, 4, 0)), ((10, 45, 12), (-10, 45, 12)),
              [(False, 350, 900), (True, 800, 900)])

_press_motion("anti_rotation.split_press", (0, 78), ((11, 4, 25), (-11, 8, -27)), ((11, 40, 27), (-11, 37, -2)),
              [(False, 350, 900), (True, 800, 900)], toes=(None, 270))
