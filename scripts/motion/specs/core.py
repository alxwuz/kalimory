"""Core chains: core, leg_raise, l_sit, side, bridge, rollout, rotation, back_ext, crunch, plank_ramp,
front_core, twist_control, anti_rotation."""
import math

from rig import angles, motion, polar, pose

MOTIONS = {}


def add(step, *poses, **kw):
    MOTIONS[step] = motion(*poses, **kw)


# A straight limb rotating: the half degree says which way it may bend on the way between two poses.
def leg(a):
    return angles(a, a - 0.5)


def arm(a):
    return angles(a, a + 0.5)


def plus(a, d):
    return (a[0] + d[0], a[1] + d[1])


def plank(deg, ankle=(-84, 9)):
    """Hip and shoulder of a straight body rising at deg from the ankles."""
    hip = polar(ankle, deg, 82.9)
    return hip, polar(hip, deg, 50)


def chord(curve):
    return 2 * math.sqrt(625 - curve * curve * 0.9)


# ---------------------------------------------------------------- core

def _bug(near_hand=90, far_hand=90, near_leg=None, far_leg=None, **kw):
    up = angles(90, 0)
    return pose((0, 9), 180, angles(near_hand, near_hand + 0.5), near_leg or up, hand2=arm(far_hand),
                foot2=far_leg or up, toe=80, toe2=80, **kw)


add("core.dead_bug",
    _bug(hold=300, move=1100),
    _bug(near_hand=170, far_leg=leg(10), hold=350, move=1100),
    _bug(hold=300, move=1100),
    _bug(far_hand=170, near_leg=leg(10), hold=350, move=1100),
    loop="round")

_toes = (-84, 9)
_fore = dict(hand=(74, 3), elbow=-1, toe=-62)
_hip, _ = plank(9.5)
add("core.plank",
    pose((-2.6, 17.5), 16, foot=_toes, knee=1, **_fore, hold=200, move=1000),
    pose(_hip, 9.5, foot=_toes, knee=1, **_fore, hold=2600))

add("core.hollow_tuck",
    pose((0, 9), 180, arm(2), (44, 5), toe=0, elbow=-1, hold=250, move=1100),
    pose((0, 10), 160, arm(8), angles(106, 0), curve=5, head=-8, toe=10, hold=2600, move=900))

add("core.hollow",
    pose((0, 9), 180, arm(180), leg(2), toe=25, hold=250, move=1100),
    pose((0, 11), 160, arm(163), leg(15), curve=5, head=-4, toe=15, hold=2600, move=900))

# ---------------------------------------------------------------- leg raise

_side_hands = dict(hand=(4, 3), elbow=-1)

add("leg_raise.lying_knee",
    pose((0, 9), 180, foot=(58, 9), toe=20, **_side_hands, hold=250, move=1000),
    pose((-3, 15), 187, foot=angles(126, 4), toe=40, curve=4, **_side_hands, hold=300, move=1200))

add("leg_raise.lying_leg",
    *[pose((0, 9), 180, foot=leg(a), toe=a + 15, **_side_hands, hold=h, move=m)
      for a, h, m in ((7, 250, 400), (35, 0, 400), (63, 0, 400), (91, 300, 800))])


def hang(arm_deg, torso, curve=0, grip=(0, 200)):
    """The hip of a body hanging on straight arms; arm_deg points from shoulder to hand."""
    shoulder = polar(grip, arm_deg + 180, 54.98)
    return polar(shoulder, torso + 180, chord(curve))


def _hang(arm_deg, torso, foot, toe, curve=0, **kw):
    return pose(hang(arm_deg, torso, curve), torso, (0, 200), foot, toe=toe, curve=curve, elbow=-1, **kw)


_bar = dict(props=[("bar", 0, 200)], floor=False)

add("leg_raise.hanging_knee",
    _hang(90, 90, leg(269), 300, hold=300, move=900),
    _hang(80, 107, angles(42, 262), 300, curve=6, head=-10, hold=300, move=1200),
    **_bar)

add("leg_raise.hanging_leg",
    _hang(90, 90, leg(270), 290, hold=300, move=350),
    _hang(86, 94, leg(300), 312, hold=0, move=350),
    _hang(82, 99, leg(331), 340, curve=2, hold=0, move=350),
    _hang(78, 104, leg(362), 10, curve=4, head=-8, hold=350, move=600),
    **_bar)

add("leg_raise.toes_to_bar",
    _hang(90, 90, leg(270), 290, hold=300, move=260),
    _hang(83, 96, leg(306), 316, hold=0, move=260),
    _hang(76, 102, leg(342), 350, curve=2, hold=0, move=260),
    _hang(70, 110, leg(378), 26, curve=4, hold=0, move=260),
    _hang(65, 119, leg(415), 50, curve=5, head=-5, hold=0, move=260),
    _hang(60, 126, leg(453), 30, curve=5, head=-8, hold=300, move=500),
    **_bar)

# ---------------------------------------------------------------- L-sit

_lfeet = dict(foot=(82.6, 6), toe=78)
add("l_sit.foot_supported",
    pose((0, 9), 66, (14, 2), curve=4, elbow=-1, **_lfeet, hold=300, move=1100),
    pose((0, 13.5), 63, (14, 2), curve=4, head=8, elbow=-1, **_lfeet, hold=2600, move=900))

_tuck = angles(68, 315)
add("l_sit.tuck",
    pose((-8, 10.7), 76, (0, 2), (22, 5), toe=0, curve=8, elbow=-1, hold=300, move=1100),
    pose((-4, 11), 85, (0, 2), _tuck, toe=-12, curve=8, head=5, elbow=-1, hold=2600, move=900))

add("l_sit.one_leg",
    pose((-4, 11), 85, (0, 2), _tuck, foot2=_tuck, toe=-12, toe2=-12, curve=8, head=5, elbow=-1, hold=350,
         move=1000),
    pose((-4, 11), 85, (0, 2), leg(2), foot2=_tuck, toe=12, toe2=-12, curve=8, head=5, elbow=-1, hold=2600,
         move=900))

add("l_sit.full",
    pose((-5, 45.6), 84, (0, 40), _tuck, toe=-20, curve=3, elbow=-1, hold=300, move=1100),
    pose((-5, 45.6), 84, (0, 40), leg(1), toe=-8, curve=3, head=4, elbow=-1, hold=2600, move=900),
    props=[("parallel", 0, 38)])

add("l_sit.v_sit",
    pose((-11, 9), 83, (-8, 2), leg(3), toe=15, curve=6, elbow=-1, hold=500, move=1400),
    pose((0, 10.4), 115, (-8, 2), leg(56), toe=62, curve=3, head=-20, elbow=-1, hold=2600, move=1400))

# ---------------------------------------------------------------- side plank (seen from the front)

_SHOULDER = (129, 31)


def side_body(deg, ankle=(0, 5), shoulder=_SHOULDER, length=83):
    """Hip and torso angle of a side plank whose bottom leg rises at deg to a planted shoulder."""
    socket = polar(ankle, deg, length)
    torso = math.degrees(math.atan2(shoulder[1] - socket[1], shoulder[0] - socket[0])) + 8
    return polar(socket, torso + 90, 8), torso


def _side(deg, top_hand=None, top_foot=None, ankle=(0, 5), shoulder=_SHOULDER, straight=False,
          foot=None, toe=195, toe2=195, top_bent=False, knee2=-1, **kw):
    hip, torso = side_body(deg, ankle, shoulder)
    hand = (shoulder[0], 2) if straight else (shoulder[0] + 27, 3)
    on_hip = polar(polar(hip, torso, 13), torso + 90, 9)
    if not top_bent:
        # The top leg lies straight on the bottom one (or along top_foot's direction from its hip).
        socket = polar(hip, torso + 90, 8)
        aim = top_foot or (ankle[0] - 3, ankle[1] + 14)
        top_foot = polar(socket, math.degrees(math.atan2(aim[1] - socket[1], aim[0] - socket[0])), 82.9)
    return pose(hip, torso, hand, foot or ankle, hand2=top_hand or on_hip, foot2=top_foot, elbow=-1,
                elbow2=-1, knee=1, knee2=knee2, toe=toe, toe2=toe2, **kw)


def _knee_side(deg, hold, move):
    hip, torso = side_body(deg, ankle=(46, 6), length=42)
    on_hip = polar(polar(hip, torso, 13), torso + 90, 9)
    bottom = angles(deg + 180, 152)
    top = angles(180 + deg + 1, 146)
    return pose(hip, torso, (156, 3), bottom, hand2=on_hip, foot2=top, elbow=-1, elbow2=-1, toe=165, toe2=160,
                hold=hold, move=move)


add("side.knee_plank", _knee_side(3, 300, 1100), _knee_side(21, 2600, 900), view="front")

add("side.plank",
    _side(4, hold=300, move=1100),
    _side(14.3, hold=2600, move=900),
    view="front")

add("side.hip_lift",
    _side(5, hold=200, move=900),
    _side(22, hold=350, move=1200),
    view="front")

_STAR = (125, 57.6)
_hip, _t = side_body(26, shoulder=_STAR)
_top_shoulder = polar(polar(_hip, _t, 50), _t + 90, 15)
add("side.star",
    _side(26, shoulder=_STAR, straight=True, hold=300, move=1100),
    _side(26, shoulder=_STAR, straight=True, top_hand=polar(_top_shoulder, 94, 54.9),
          top_foot=polar(polar(_hip, _t + 90, 8), 172, 82.9), toe2=160, hold=2600, move=1100),
    view="front")

# ---------------------------------------------------------------- bridge

add("bridge.table",
    pose((0, 9), 128, (-59.8, 2), (41, 4), toe=0, elbow=-1, hold=300, move=1200),
    pose((0, 53), 177, (-59.8, 2), (41, 4), toe=0, elbow=-1, head=-8, hold=2600, move=900))

_box = [("bench", -112, -83, 0, 32)]
add("bridge.angled",
    pose((0, 9), 180, (-85, 34), (38, 5), toe=0, elbow=-1, hold=300, move=1300),
    pose((-10, 56), 155, (-85, 34), (38, 5), toe=0, elbow=-1, curve=-12, head=-8, hold=2600, move=900),
    props=_box)

_hands, _feet = (-64, 2), (30, 4)
_flat = dict(hand=_hands, foot=_feet, toe=0, elbow=-1)
add("bridge.full",
    pose((0, 9), 180, **_flat, hold=300, move=1300),
    pose((-18, 62), 187, **_flat, curve=-14, head=8, hold=2600, move=900))

add("bridge.push_up",
    pose((0, 9), 180, **_flat, hold=200, move=600),
    pose((-4, 36), 195, **_flat, curve=-7, head=-12, hold=150, move=800),
    pose((-18, 62), 187, **_flat, curve=-14, head=8, hold=500, move=1300))

_stand = dict(foot2=_feet, toe2=0, hand=_hands, elbow=-1, curve=-13, head=8)
add("bridge.one_leg",
    pose((-18, 62.2), 187, foot=_feet, toe=0, **_stand, hold=400, move=1000),
    pose((-17, 62.2), 187, foot=leg(86), toe=100, **_stand, hold=2600, move=1100))

# ---------------------------------------------------------------- rollout


def _roll(thigh, torso, **kw):
    """Kneeling with the knees at (0, 6); thigh points from knee to hip, the arms stay long."""
    hip = polar((0, 6), thigh, 42)
    shoulder = polar(hip, torso, 50)
    hand = (shoulder[0] + math.sqrt(max(54.95 ** 2 - (shoulder[1] - 2) ** 2, 4)), 2)
    return pose(hip, torso, hand, angles(thigh + 180, 177), elbow=-1, toe=187, **kw)


add("rollout.kneeling",
    _roll(101, 10, hold=250, move=450),
    _roll(74, 12, hold=0, move=450),
    _roll(46, 15, hold=0, move=450),
    _roll(19, 17, hold=350, move=600),
    props=[("slider_hands",)])

_BENCH_S = (-50, 49)
_flag_bench = [("bench", -84, 62, 0, 39)]


def _flag(deg, foot=None, toe=None, **kw):
    """Shoulders resting on the bench, the body raised deg above it."""
    hip = polar(_BENCH_S, deg, 50)
    return pose(hip, deg + 180, (-76, 41), foot or leg(deg), toe=deg + 8 if toe is None else toe, head=-deg,
                elbow=-1, **kw)


_bent = angles(100, 352)
add("rollout.tuck_dragon",
    _flag(0, _bent, 10, hold=300, move=600),
    _flag(28, angles(122, 350), 15, hold=0, move=600),
    _flag(56, angles(140, 345), 30, hold=2600, move=900),
    props=_flag_bench)

add("rollout.dragon_negative",
    _flag(64, hold=300, move=900),
    _flag(46, hold=0, move=900),
    _flag(28, hold=0, move=900),
    _flag(9, hold=350, move=600),
    _flag(6, _bent, 10, hold=100, move=600),
    _flag(58, angles(140, 345), 30, hold=100, move=600),
    props=_flag_bench, loop="round")


def _standing_roll(deg, torso, **kw):
    hip = polar((0, 9), deg, 82.8)
    shoulder = polar(hip, torso, 50)
    hand = (shoulder[0] + math.sqrt(max(54.95 ** 2 - (shoulder[1] - 2) ** 2, 14 ** 2)), 2)
    return pose(hip, torso, hand, (0, 9), elbow=-1, toe=-60, **kw)


add("rollout.standing",
    _standing_roll(92, -56, hold=300, move=420),
    _standing_roll(70, -40, hold=0, move=420),
    _standing_roll(48, -24, hold=0, move=420),
    _standing_roll(27, -9, hold=0, move=420),
    _standing_roll(7, 5, hold=350, move=600),
    props=[("slider_hands",)])

add("rollout.dragon",
    _flag(64, hold=350, move=650),
    _flag(46, hold=0, move=650),
    _flag(28, hold=0, move=650),
    _flag(9, hold=250, move=600),
    props=_flag_bench)

# ---------------------------------------------------------------- rotation


def _twist(s, hold, move):
    """Facing us, sitting with the knees up: both hands go down beside one hip."""
    hand = (36 * s, 18)
    return pose((0, 11), 90 - 16 * s, plus(hand, (3, 1)), angles(66, 256), hand2=plus(hand, (-3, -1)),
                foot2=angles(114, 284), elbow=1, elbow2=-1, toe=-15, toe2=195, head=-10 * s, hold=hold, move=move)


add("rotation.russian_twist", _twist(1, 250, 900), _twist(-1, 250, 900), view="front")


def _wiper(a, hold, move):
    """Seen from behind the head: the back lies towards us, arms out wide, the legs sweep above the hips."""
    return pose((0, 62), 270, (-70, 12), leg(a), hand2=(70, 12), foot2=leg(a), elbow=1, elbow2=-1,
                toe=a, toe2=a, hold=hold, move=move)


add("rotation.lying_wiper",
    *[_wiper(a, h, 420) for a, h in ((146, 300), (118, 0), (90, 0), (62, 0), (34, 300))],
    view="front", floor=False)

_wide_bar = dict(props=[("bar_wide", -45, 45, 200)], view="front", floor=False)


def _hanger(foot, foot2, toe, toe2, **kw):
    return pose((0, 94.8), 90, (24, 199), foot, hand2=(-24, 199), foot2=foot2, elbow=-1, elbow2=1, toe=toe,
                toe2=toe2, **kw)


# Knees straight up the middle is drawn twice, a hair apart, so that each side's knees bend upwards on the way.
add("rotation.hanging_knee_wiper",
    _hanger(angles(50, 290), angles(58, 290), 300, 300, hold=250, move=450),
    _hanger(angles(90, 270.1), angles(90, 270.1), 285, 255, hold=0, move=20),
    _hanger(angles(90, 269.9), angles(90, 269.9), 285, 255, hold=0, move=450),
    _hanger(angles(122, 250), angles(130, 250), 240, 240, hold=250, move=450),
    **_wide_bar)

add("rotation.hanging_wiper",
    *[_hanger(leg(a), leg(a), a, a, hold=h, move=420)
      for a, h in ((48, 300), (69, 0), (90, 0), (111, 0), (132, 300))],
    **_wide_bar)

# ---------------------------------------------------------------- back extension


def _dog(near=False, far=False, **kw):
    """On hands and knees; near = near arm and far leg reach, far = the other pair."""
    down = (50, 2)
    knee = angles(270, 178)
    return pose((0, 49), 9, arm(8) if near else down, leg(179) if far else knee,
                hand2=arm(8) if far else down, foot2=leg(179) if near else knee,
                elbow=-1, toe=182 if far else 187, toe2=182 if near else 187, head=-4, **kw)


add("back_ext.bird_dog",
    _dog(hold=250, move=900),
    _dog(near=True, hold=600, move=900),
    _dog(hold=250, move=900),
    _dog(far=True, hold=600, move=900),
    loop="round")

add("back_ext.superman",
    pose((0, 9), 0, angles(0, 1), leg(180), toe=180, head=-4, hold=300, move=1000),
    pose((0, 9), 18, angles(21, 22), leg(167), toe=165, curve=-4, head=-20, hold=2600, move=900))


def _angel(a, hold, move):
    """Seen from above, head to the right: a is how far the arms have swept, -80 by the hips, 80 overhead."""
    bend = -0.5 if a < 0 else 0.5
    return pose((0, 0), 0, angles(a - 90, a + bend - 90), leg(183), hand2=angles(90 - a, 90 - a - bend),
                foot2=angles(177, 177.5), toe=190, toe2=170, hold=hold, move=move)


add("back_ext.snow_angel",
    *[_angel(a, h, 450) for a, h in ((-78, 350), (-47, 0), (-16, 0), (16, 0), (47, 0), (78, 350))],
    view="front", floor=False, props=[("bench", -105, 112, -74, 74)])

add("back_ext.long_lever",
    pose((0, 9), 0, angles(0, 1), leg(180), toe=180, head=-6, hold=300, move=1200),
    pose((0, 9), 15, angles(17, 18), leg(180), toe=180, curve=-3, head=-16, hold=600, move=2500))


def _extension(torso, **kw):
    return pose((0, 71), torso, angles(torso - 130, torso + 22), (-82.8, 71), elbow=-1, toe=182, **kw)


add("back_ext.bench_extension",
    _extension(-55, hold=200, move=1100),
    _extension(1, hold=400, move=2200),
    props=[("bench", -92, -4, 0, 62), ("bench", -92, -74, 76, 85)])


def _hyper(a, hold, move):
    return pose((0, 72), 0, (50, 40), leg(a), elbow=-1, toe=a, head=-4, hold=hold, move=move)


add("back_ext.reverse_hyper",
    _hyper(231, 250, 550),
    _hyper(206, 0, 550),
    _hyper(181, 500, 1100),
    props=[("bench", -3, 84, 0, 63)])

# ---------------------------------------------------------------- crunch

_bent_feet = dict(foot=(42, 4), toe=0)

add("crunch.thigh_slide",
    pose((0, 9), 180, (3, 22), **_bent_feet, elbow=1, hold=250, move=1100),
    pose((0, 9), 146, (15, 36), **_bent_feet, elbow=1, curve=6, head=-6, hold=350, move=1400))


def _cross(torso):
    return angles(torso - 165, torso - 12)


add("crunch.reverse",
    pose((0, 9), 180, (4, 3), angles(94, 355), toe=30, elbow=-1, hold=250, move=1000),
    pose((-3, 17), 190, (4, 3), angles(120, 25), toe=50, curve=5, elbow=-1, hold=300, move=1400))

add("crunch.crossed_arm",
    pose((0, 9), 180, _cross(180), **_bent_feet, hold=250, move=1100),
    pose((0, 9), 151, _cross(151), **_bent_feet, curve=6, head=-6, hold=500, move=1400))

add("crunch.double",
    pose((0, 9), 180, _cross(180), **_bent_feet, hold=250, move=1000),
    pose((-2, 14), 150, _cross(150), angles(122, 6), toe=40, curve=8, head=-6, hold=350, move=1400))

add("crunch.long_lever",
    pose((0, 9), 180, angles(180, 180.5), **_bent_feet, hold=250, move=3000),
    pose((0, 9), 154, angles(152, 152.5), **_bent_feet, curve=5, head=-3, hold=300, move=3000))

add("crunch.hip_lift",
    pose((0, 9), 180, (4, 3), leg(90), toe=180, elbow=-1, hold=250, move=900),
    pose((-1, 21), 194, (4, 3), leg(90), toe=180, curve=3, head=-10, elbow=-1, hold=350, move=1400))

_long = dict(foot=(82.8, 6), toe=80)
add("crunch.roll_up",
    pose((0, 9), 180, angles(180, 180.5), **_long, hold=300, move=1600),
    pose((0, 9), 150, angles(90, 90.5), **_long, curve=8, head=-8, hold=0, move=1600),
    pose((0, 9), 115, angles(20, 20.5), **_long, curve=10, head=-8, hold=0, move=1600),
    pose((0, 9), 90, angles(0, 0.5), **_long, hold=500, move=1600))

# ---------------------------------------------------------------- plank ramp

_wall = dict(hand=(71, 149), elbow=-1)
add("plank_ramp.wall",
    pose((36.8, 85), 80, foot=(22, 4), toe=0, **_wall, hold=400, move=1200),
    pose(polar((0, 9), 70, 82.9), 70, foot=(0, 9), toe=-40, **_wall, hold=2600, move=900),
    props=[("wall", 75)])

_ledge = dict(hand=(50, 42), elbow=-1, toe=-60)
_hip, _ = plank(41.4, (-50, 9))
add("plank_ramp.incline",
    pose((6.7, 72), 30, foot=(-45, 9), **_ledge, hold=300, move=1200),
    pose(_hip, 41.4, foot=(-50, 9), **_ledge, hold=2600, move=900),
    props=[("bench", 44, 84, 0, 40)])


def _kneel_leg(hip, knee=(-36.5, 6), shin=175):
    return angles(math.degrees(math.atan2(knee[1] - hip[1], knee[0] - hip[0])), shin)


_hand = dict(hand=(40, 2), elbow=-1, toe=200)
add("plank_ramp.knee_high",
    pose((-30, 45), 5, foot=_kneel_leg((-30, 45)), **_hand, hold=300, move=1100),
    pose(polar((-36.5, 6), 33.7, 42), 33.7, foot=_kneel_leg(polar((-36.5, 6), 33.7, 42)), **_hand,
         hold=2600, move=900))

_hand = dict(hand=(67, 3), elbow=-1, toe=200)
_down = (-48.5 + 41.7, 10)
_up = polar((-48.5, 6), 15.8, 42)
add("plank_ramp.knee_forearm",
    pose(_down, 25, foot=_kneel_leg(_down, (-48.5, 6)), **_hand, hold=300, move=1100),
    pose(_up, 15.8, foot=_kneel_leg(_up, (-48.5, 6)), **_hand, hold=2600, move=900))

_H = (46, 2)
_S_HIP, _ = plank(21.2)
_S = plank(21.2)[1]


def _high(hand=_H, hand2=None, foot=_toes, foot2=None, toe=-60, toe2=-60, hip=_S_HIP, torso=21.2, **kw):
    return pose(hip, torso, hand, foot, hand2=hand2 or _H, foot2=foot2 or _toes, elbow=-1, toe=toe, toe2=toe2, **kw)


add("plank_ramp.high",
    pose((-6.6, 27), 31, _H, _toes, elbow=-1, toe=-60, hold=200, move=1000),
    pose(_S_HIP, 21.2, _H, _toes, elbow=-1, toe=-60, hold=2600))

_tap = (_S[0] - 1, _S[1] - 11)
add("plank_ramp.shoulder_tap",
    _high(hold=250, move=600),
    _high(hand=_tap, hold=300, move=600),
    _high(hold=250, move=600),
    _high(hand2=_tap, hold=300, move=600),
    loop="round")

_low_hip, _low_s = plank(9.5)
_mid_hip, _ = plank(16)
_elbow_down, _placed = (74, 3), (47, 2)
_pl = dict(foot=_toes, toe=-60, elbow=-1)
add("plank_ramp.up_down",
    pose(_low_hip, 9.5, _elbow_down, **_pl, hold=300, move=600),
    pose(_mid_hip, 16, _placed, hand2=_elbow_down, **_pl, hold=100, move=600),
    pose(_S_HIP, 21.2, _placed, **_pl, hold=300, move=600),
    pose(_mid_hip, 16, _elbow_down, hand2=_placed, **_pl, hold=100, move=600),
    loop="round")

# ---------------------------------------------------------------- front core


def _slb(near=0, far=0, **kw):
    """near/far: how far (0..1) that arm has gone overhead; the leg on the other side lowers with it."""
    return pose((0, 9), 180, arm(90 + 80 * near), leg(90 - 70 * far), hand2=arm(90 + 80 * far),
                foot2=leg(90 - 70 * near), toe=105 - 70 * far, toe2=105 - 70 * near, **kw)


add("front_core.straight_leg_bug",
    _slb(near=1, hold=350, move=650),
    _slb(near=0.5, hold=0, move=650),
    _slb(hold=200, move=650),
    _slb(far=0.5, hold=0, move=650),
    _slb(far=1, hold=350, move=650))

_ll_hip, _ = plank(7.9)
add("front_core.long_lever",
    pose(_low_hip, 9.5, (74, 3), _toes, elbow=-1, toe=-60, hold=400, move=1300),
    pose(_ll_hip, 7.9, (88.7, 3), _toes, elbow=-1, toe=-60, hold=2600, move=1000))


def _walk(deg, near, far, **kw):
    hip, _ = plank(deg)
    return pose(hip, deg, (near, 2), _toes, hand2=(far, 2), foot2=_toes, elbow=-1, toe=-60, toe2=-60, **kw)


add("front_core.walkout",
    _walk(21.2, 46, 46, hold=300, move=450),
    _walk(19.4, 65, 46, hold=0, move=450),
    _walk(17.6, 65, 65, hold=0, move=450),
    _walk(14.5, 83, 65, hold=0, move=450),
    _walk(14, 83, 83, hold=500, move=450))


def _saw(shoulder_x, deg, **kw):
    ankle_x = shoulder_x - 132.9 * math.cos(math.radians(deg))
    hip, _ = plank(deg, (ankle_x, 9))
    return pose(hip, deg, (74, 3), (ankle_x, 9), elbow=-1, toe=-65, **kw)


add("front_core.body_saw",
    _saw(52, 9.2, hold=300, move=1100),
    _saw(31, 8, hold=300, move=1100),
    props=[("slider_feet",)])

# ---------------------------------------------------------------- twist control

_reach = plus(_S, (54.9, 1))
add("twist_control.plank_reach",
    _high(hold=250, move=800),
    _high(hand=_reach, hold=500, move=800),
    _high(hold=250, move=800),
    _high(hand2=_reach, hold=500, move=800),
    loop="round")


def _knee_in(tucked, **kw):
    hip, torso = side_body(14.3)
    socket = polar(hip, torso + 90, 8)
    if not tucked:
        return _side(14.3, knee2=1, **kw)
    return _side(14.3, top_foot=plus(socket, (4, -2)), top_bent=True, knee2=1, toe2=230, **kw)


add("twist_control.knee_tuck", _knee_in(False, hold=300, move=1100), _knee_in(True, hold=350, move=1100),
    view="front")

_lift_leg = polar(_S_HIP, 192, 82.9)
_lift_hand = (73, 15)
add("twist_control.arm_leg_reach",
    _high(hold=250, move=800),
    _high(hand=_lift_hand, foot2=_lift_leg, toe2=195, hold=700, move=800),
    _high(hold=250, move=800),
    _high(hand2=_lift_hand, foot=_lift_leg, toe=195, hold=700, move=800),
    loop="round")

_low_box = [("bench", -15, 12, 0, 24)]
_up_feet = dict(ankle=(-4, 30), toe=205, toe2=195)

add("twist_control.feet_raised",
    _side(-4.5, **_up_feet, hold=300, move=1100),
    _side(3, **_up_feet, hold=2600, move=900),
    view="front", props=_low_box)

add("twist_control.raised_hip_lift",
    _side(3, **_up_feet, hold=350, move=1000),
    _side(-5.5, **_up_feet, hold=200, move=1300),
    view="front", props=_low_box)

# ---------------------------------------------------------------- anti rotation
# Seen from the side: the post stands beyond the figure (so its end of the band sits a little higher),
# and the band runs from it to the hands.


def _press(hip, chest_y, out, feet, **kw):
    hand = (hip[0] + 53.7, chest_y) if out else (hip[0] + 15, chest_y - 2)
    return pose(hip, 90, hand, elbow=-1, **feet, **kw)


def _band(post, y):
    return dict(props=[("pole", post), ("band_hand", post, y)])


_half = dict(foot=(44, 4), toe=0, foot2=angles(270, 178), toe2=187)

add("anti_rotation.half_kneeling_hold",
    _press((0, 48), 86, False, _half, hold=400, move=1100),
    _press((0, 48), 86, True, _half, hold=2600, move=1100),
    **_band(34, 100))

add("anti_rotation.half_kneeling_press",
    _press((0, 48), 86, False, _half, hold=300, move=900),
    _press((0, 48), 86, True, _half, hold=600, move=900),
    **_band(34, 100))

_stood = dict(foot=(0, 4), toe=0)
add("anti_rotation.standing_press",
    _press((-4, 85), 123, False, _stood, hold=300, move=900),
    _press((-4, 85), 123, True, _stood, hold=600, move=900),
    **_band(30, 137))

_split = dict(foot=(27, 4), toe=0, foot2=(-33, 9), toe2=-40)
add("anti_rotation.split_press",
    _press((-3, 79), 117, False, _split, hold=300, move=900),
    _press((-3, 79), 117, True, _split, hold=600, move=900),
    **_band(31, 131))
