"""Stretching, mobility, crawls, wrist and neck preparation, balance and timed cardio."""
from rig import angles, motion, polar, pose

MOTIONS = {}


def add(step, *poses, **scene):
    MOTIONS[step] = motion(*poses, **scene)


def shoulder(hip, torso, length=50):
    return polar(hip, torso, length)


def near(point, dx=0, dy=0):
    return (point[0] + dx, point[1] + dy)


def kneel(knee, a):
    """The hip over a planted knee, the thigh rising at angle a, and that leg with its shin back along the floor."""
    return polar(knee, a, 42), angles(a + 180, 180)


def seiza(torso=90, hand=None, hand2=None, **more):
    """Sitting back on the heels, side on."""
    n = shoulder((0, 22), torso)
    hand = hand or near(n, 16, -44)
    return pose((0, 22), torso, hand, angles(340, 180), hand2=hand2, toe=180, **more)


def crossed(torso=90, hand=(32, 16), hand2=(-32, 16), **more):
    """Sitting cross-legged, facing us."""
    more.setdefault("elbow", 1)
    more.setdefault("elbow2", -1)
    return pose((0, 14), torso, hand, angles(356, 184), hand2=hand2, foot2=angles(184, 356), toe=200, toe2=340, **more)


# ---- flex_lower -------------------------------------------------------------------------------------------------

add("flex_lower.deep_squat",
    pose((-16, 56), 66, (40, 90), (0, 4), toe=0, elbow=-1, hold=150, move=1400),
    pose((-20, 23), 68, (22, 56), (0, 4), toe=0, elbow=-1, hold=2600, move=1400))

_hip, _back = kneel((0, 6), 68)
add("flex_lower.couch",
    pose(_hip, 62, (48, 46), (60, 4), foot2=angles(248, 93), toe=0, toe2=100, elbow=-1, hold=150, move=1500),
    pose(_hip, 91, (48, 52), (60, 4), foot2=angles(248, 93), toe=0, toe2=100, elbow=-1, hold=2600, move=1500),
    props=[("wall", -9)])

add("flex_lower.pike_fold",
    pose((-7, 86.5), 15, (30, 52), (0, 4), toe=0, elbow=-1, hold=150, move=1500),
    pose((-9, 86.5), -60, (28, 3), (0, 4), toe=0, elbow=-1, head=-4, hold=2600, move=1500))

add("flex_lower.compression",
    pose((0, 9), 62, (40, 3), angles(-2, -2), toe=75, elbow=-1, hold=250, move=900),
    pose((0, 9), 60, (40, 3), angles(16, 16), toe=55, elbow=-1, hold=450, move=900))

add("flex_lower.pancake",
    pose((0, 10), 70, (34, 4), angles(0, 0), foot2=angles(14, 14), toe=90, toe2=104, elbow=1, hold=150, move=1600),
    pose((0, 10), 13, (101, 4), angles(0, 0), foot2=angles(14, 14), toe=90, toe2=104, elbow=1, head=14, hold=2600, move=1600))

add("flex_lower.front_split",
    pose((0, 37), 80, (26, 40), (70, 6), foot2=(-68, 9), toe=80, toe2=205, elbow=-1, hold=150, move=1600),
    pose((0, 13), 70, (27, 3), (82, 6), foot2=(-82, 8), toe=90, toe2=180, elbow=-1, hold=2600, move=1600))

add("flex_lower.middle_split",
    pose((0, 36), 90, (18, 38), (85, 6), hand2=(-18, 38), foot2=(-85, 6), elbow=1, elbow2=-1, knee=1, knee2=-1,
         toe=80, toe2=100, hold=150, move=1600),
    pose((0, 12), 90, (23, 10), (90.5, 6), hand2=(-23, 10), foot2=(-90.5, 6), elbow=1, elbow2=-1, knee=1, knee2=-1,
         toe=80, toe2=100, hold=2600, move=1600),
    view="front")

# ---- flex_upper -------------------------------------------------------------------------------------------------


def _rock(a, torso):
    hip, leg = kneel((-21, 6), a)
    return pose(hip, torso, (28, 2), leg, toe=180, elbow=-1, hold=250, move=1300)


add("flex_upper.wrist_rocks", _rock(108, 11.5), _rock(73, 9.5))

_arm = [292, 352, 52, 112, 176, 236]
add("flex_upper.dislocate",
    *[pose((0, 86), 90, angles(a, a), (0, 4), hand2=angles(a + 6, a + 6), toe=0,
           hold=250 if a in (292, 236) else 0, move=550) for a in _arm],
    props=[("band_hands",)])

add("flex_upper.wall_slide",
    pose((0, 86), 90, angles(325, 93), (11, 4), hand2=angles(215, 87), foot2=(-11, 4), knee=1, knee2=-1,
         toe=-36, toe2=216, hold=300, move=1500),
    pose((0, 86), 90, angles(68, 100), (11, 4), hand2=angles(112, 80), foot2=(-11, 4), knee=1, knee2=-1,
         toe=-36, toe2=216, hold=300, move=1500),
    view="front", props=[("bench", -62, 62, 0, 200)])

_hip, _leg = kneel((-22, 6), 90)
add("flex_upper.puppy",
    pose(_hip, 10, (28, 2), _leg, toe=180, elbow=1, hold=150, move=1600),
    pose(_hip, -27, (71, 2), _leg, toe=180, elbow=1, head=14, hold=2600, move=1600))

# ---- mobility_prep_upper ----------------------------------------------------------------------------------------


def _circle(dx, dy):
    return pose((0, 86), 90, (69 + dx, 137 + dy), (11, 4), hand2=(-69 - dx, 137 + dy), foot2=(-11, 4),
                elbow=-1, elbow2=1, knee=1, knee2=-1, toe=-36, toe2=216, move=350)


add("mobility_prep_upper.arm_circles",
    _circle(-1, 13), _circle(1, 0), _circle(-1, -13), _circle(0, 0), view="front", loop="round")

# Seen from above, lying on a mat on one side, head to the left, knees forward (up the picture).
_n = (-50, 60)
_MAT = ("bench", -100, 80, -10, 130)


def _book(hand, head=0, hold=0):
    return pose((0, 60), 180, hand, angles(98, 8), hand2=near(_n, 6, 54), foot2=angles(88, 2), elbow=1, elbow2=-1,
                head=head, toe=60, toe2=60, hold=hold, move=1200)


add("mobility_prep_upper.open_book",
    _book(near(_n, -4, 54), head=-8, hold=300),
    _book(near(_n, -8, 0)),
    _book(near(_n, -4, -54), head=10, hold=500),
    floor=False, props=[_MAT])

_hip, _leg = kneel((-21, 6), 90)
add("mobility_prep_upper.cat_cow",
    pose(_hip, 12, (28, 2), _leg, toe=180, elbow=-1, curve=12, head=-45, hold=600, move=1600),
    pose(_hip, 11, (28, 2), _leg, toe=180, elbow=-1, curve=-10, head=34, hold=600, move=1600))

add("mobility_prep_upper.scapular_pushup",
    pose((-4, 43), 17, (45, 2), (-80, 9), elbow=-1, toe=-60, curve=8, head=-12, hold=350, move=900),
    pose((-4, 43), 17, (45, 2), (-80, 9), elbow=-1, toe=-60, curve=-8, head=6, hold=350, move=900))

# ---- mobility_prep_lower ----------------------------------------------------------------------------------------


def _ankle_rock(a):
    hip, leg = kneel((-16, 6), a)
    return pose(hip, 90, near(hip, 6, 8), (30, 4), foot2=leg, toe=0, toe2=180, elbow=-1, hold=300, move=1100)


add("mobility_prep_lower.ankle_rocks", _ankle_rock(86), _ankle_rock(57))


def _hip_circle(thigh, shin):
    return pose((0, 87), 90, (12, 93), angles(thigh, shin), hand2=(-12, 93), foot2=angles(270, 270), elbow=1,
                elbow2=-1, toe=-36, toe2=216, move=600)


add("mobility_prep_lower.hip_circles",
    _hip_circle(356, 262), _hip_circle(330, 244), _hip_circle(292, 236), _hip_circle(320, 280),
    view="front", loop="round")


def _swing(thigh, shin, hold=0):
    return pose((0, 87), 90, (51, 126), angles(thigh, shin), hand2=(3, 93), foot2=(0, 4), toe2=0, elbow=-1,
                hold=hold, move=550)


add("mobility_prep_lower.leg_swings",
    _swing(232, 226, 100), _swing(277, 260), _swing(324, 318, 100), props=[("wall", 55)])


def _lunge(hand, hand2, head=0, hold=300):
    return pose((-2, 34), 22, hand, (42, 4), hand2=hand2, foot2=(-80, 9), toe=0, toe2=-60, elbow=-1,
                head=head, hold=hold, move=1100)


add("mobility_prep_lower.lunge_rotation",
    _lunge((50, 2), (43, 2), head=0, hold=300),
    _lunge(angles(8, 40), (43, 2), head=10, hold=0),
    _lunge(angles(96, 96), (43, 2), head=22, hold=600))

# ---- stretch_lower ----------------------------------------------------------------------------------------------

add("stretch_lower.calf_wall",
    pose((-10, 80), 75, (58, 122), (14, 4), foot2=(-44, 4), toe=0, toe2=0, elbow=-1, hold=150, move=1500),
    pose((-3, 75), 71, (58, 118), (14, 4), foot2=(-44, 4), toe=0, toe2=0, elbow=-1, hold=2600, move=1500),
    props=[("wall", 62)])

add("stretch_lower.lying_hamstring",
    pose((0, 9), 180, (3, 25), angles(92, 5), foot2=angles(0, 0), toe=90, toe2=90, elbow=-1, hold=150, move=1600),
    pose((0, 9), 180, (3, 25), angles(80, 79), foot2=angles(0, 0), toe=170, toe2=90, elbow=-1, hold=2600, move=1600))


def _quad(hand, foot, toe, hold, hip=(0, 86)):
    return pose(hip, 90, hand, foot, hand2=(14, 90), foot2=(0, 4), toe=toe, toe2=0, elbow=-1, hold=hold, move=1400)


add("stretch_lower.standing_quad",
    _quad((3, 82), angles(268, 182), 190, 150),
    _quad((-19, 84), angles(257, 105), 130, 2600, hip=(1, 86)))

add("stretch_lower.figure_four",
    pose((0, 9), 180, (4, 3), (20, 45), foot2=(40, 5), knee=-1, knee2=1, toe=20, toe2=0, elbow=-1,
         hold=150, move=1600),
    pose((0, 9), 180, (-3, 30), (-4, 55), foot2=angles(94, 2), knee=-1, toe=20, toe2=80, elbow=-1,
         hold=2600, move=1600))


def _butterfly(thigh, torso, hold):
    return pose((0, 14), torso, (7, 11), angles(thigh, 189 + (thigh - 3) * 0.81), hand2=(-7, 11),
                foot2=angles(180 - thigh, 351 - (thigh - 3) * 0.81), elbow=1, elbow2=-1, toe=230, toe2=310,
                hold=hold, move=1600)


add("stretch_lower.butterfly", _butterfly(24, 90, 150), _butterfly(3, 90, 2600), view="front")


def _flexor(a, torso, hold):
    hip, leg = kneel((-20, 6), a)
    return pose(hip, torso, near(hip, 7, 7), (38, 4), foot2=leg, toe=0, toe2=180, elbow=-1, hold=hold, move=1500)


add("stretch_lower.hip_flexor", _flexor(96, 90, 150), _flexor(62, 93, 2600))

_h1, _l1 = kneel((-20, 6), 66)
_h2, _l2 = kneel((-20, 6), 97)
add("stretch_lower.half_split",
    pose(_h1, 20, (36, 6), (44, 5), foot2=_l1, toe=60, toe2=180, elbow=-1, hold=150, move=1600),
    pose(_h2, 13, (35, 3), (48, 6), foot2=_l2, toe=105, toe2=180, elbow=-1, head=4, hold=2600, move=1600))

# ---- stretch_upper ----------------------------------------------------------------------------------------------


def _cross(hand, hand2, hold, elbow2):
    return pose((0, 86), 90, hand, (11, 4), hand2=hand2, foot2=(-11, 4), elbow=-1, elbow2=elbow2, knee=1, knee2=-1,
                toe=-36, toe2=216, hold=hold, move=1400)


add("stretch_upper.cross_body",
    _cross((28, 84), angles(262, 250), 150, 1),
    _cross((-38, 130), angles(248, 100), 2600, 1),
    view="front")


def _doorway(hip, torso, hold, head):
    n = shoulder(hip, torso)
    elbow = (0, 134)
    up = angles(_dir(n, elbow), 90)
    return pose(hip, torso, up, (44, 4), hand2=near(n, 6, -54), foot2=(-2, 9), toe=0, toe2=-55, head=head,
                hold=hold, move=1400)


def _dir(a, b):
    import math
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360


add("stretch_upper.doorway_chest",
    _doorway((22, 83), 90, 150, 0),
    _doorway((27, 82), 87, 2600, 3),
    props=[("pole", -5)])


def _wrist(helper, elbow2, hold, move=1300):
    return pose((0, 86), 90, (54, 136), (5, 4), hand2=helper, foot2=(-5, 4), toe=0, toe2=0, elbow=-1, elbow2=elbow2,
                hold=hold, move=move)


add("stretch_upper.wrist_palm_up",
    _wrist((28, 108), -1, 150),
    _wrist((52, 127), -1, 2600))
add("stretch_upper.wrist_palm_down",
    _wrist((30, 120), -1, 150),
    _wrist((52, 142), -1, 2600))

add("stretch_upper.upper_back",
    seiza(90, (28, 56), elbow=-1, hold=150, move=1500),
    seiza(96, (50, 66), elbow=-1, curve=10, head=-30, hold=2600, move=1500))

add("stretch_upper.side_reach",
    crossed(90, angles(20, 70), (-36, 12), hold=150, move=1600),
    crossed(112, angles(118, 156), (-46, 6), curve=5, head=8, hold=2600, move=1600),
    view="front")


def _twist(a, b, c, d, head, hold):
    return pose((0, 60), 90, angles(0, 0), angles(a, b), hand2=angles(180, 180), foot2=angles(c, d), head=head,
                toe=b + 40, toe2=d + 40, hold=hold, move=1800)


# Seen from above.
add("stretch_upper.lying_twist",
    _twist(285, 262, 255, 248, 0, 150),
    _twist(357, 270, 342, 258, 14, 2600),
    view="front", floor=False, props=[("bench", -80, 80, -30, 140)])

# ---- hip_mobility -----------------------------------------------------------------------------------------------


def _ninety(torso, hold, back=(190, 170), hand=(36, 20), move=1500, head=0):
    """Facing us: the near leg is in front, its shin across the body; the far leg's shin goes out and back."""
    return pose((0, 22), torso, hand, angles(340, 180), hand2=(-hand[0], hand[1]), foot2=angles(*back), elbow=1,
                elbow2=-1, toe=200, toe2=back[1] - 30, hold=hold, move=move, head=head)


add("hip_mobility.supported_sit", _ninety(92, 150), _ninety(90, 2600), view="front")


def _lean(torso, hand, hold, head=0):
    return pose((0, 14), torso, hand, angles(356, 186), foot2=angles(192, 170), toe=200, toe2=180, elbow=-1,
                hold=hold, move=1600, head=head)


add("hip_mobility.lean",
    _lean(78, (32, 14), 150),
    _lean(34, (78, 3), 2600, head=8))


# Turning both knees over: each ankle circles its own hip by a little, which swings the knee smoothly from one
# side (ankle below the hip) through upright (ankle beside it) to the other (ankle behind, above it).
def _switch(a, hand, hand2, hold, head):
    dx, dy = polar((0, 0), a, 16)
    return pose((0, 24), 90, hand, (8 + dx, 24 + dy), hand2=hand2, foot2=(-8 + dx, 24 + dy), elbow=1, elbow2=-1,
                knee=1, knee2=1, toe=215, toe2=215, hold=hold, move=900, head=head)


def _switches(hand, hand2):
    return [_switch(a, hand, hand2, hold, head) for a, hold, head in ((277, 350, -6), (15, 0, 0), (113, 350, 6))]


add("hip_mobility.switch", *_switches((37, 22), (-37, 22)), view="front")
add("hip_mobility.free_switch", *_switches((8, 58), (-8, 58)), view="front")

add("hip_mobility.back_knee_lift",
    _ninety(90, 300, move=1100),
    _ninety(93, 600, back=(170, 146), move=1100),
    view="front")

# ---- ankle_mobility ---------------------------------------------------------------------------------------------

add("ankle_mobility.bent_knee_calf",
    pose((-9, 79), 80, (50, 118), (10, 4), foot2=(-24, 4), toe=0, toe2=0, elbow=-1, hold=150, move=1500),
    pose((-12, 63), 76, (50, 104), (10, 4), foot2=(-24, 4), toe=0, toe2=0, elbow=-1, hold=2600, move=1500),
    props=[("wall", 54)])


def _knee_wall(hip, torso, hold):
    return pose(hip, torso, (30, 118), (0, 4), foot2=(-36, 9), toe=0, toe2=-60, elbow=-1, hold=hold, move=1100)


add("ankle_mobility.knee_to_wall",
    _knee_wall((-13, 79), 87, 250),
    _knee_wall((-3, 64), 86, 500),
    props=[("wall", 33)])

add("ankle_mobility.heel_raised_squat",
    pose((-15, 60), 68, (42, 94), (0, 13), toe=-37, elbow=-1, hold=150, move=1400),
    pose((-17, 29), 75, (24, 65), (0, 13), toe=-37, elbow=-1, hold=2600, move=1400),
    props=[("bench", -13, 4, 0, 7)])

add("ankle_mobility.squat_shift",
    pose((-22, 25), 70, (48, 62), (0, 4), toe=0, elbow=-1, hold=300, move=1300),
    pose((-7, 23), 75, (48, 62), (0, 4), toe=0, elbow=-1, hold=300, move=1300),
    props=[("pole", 52)])

# ---- upper_back_rotation ----------------------------------------------------------------------------------------


def _chair(turn, hold):
    """Arms crossed on the chest; the arms and head swing round to one side."""
    s = turn * 15
    return pose((0, 68), 90 - turn * 3, (-7 + s, 108), (17, 4), hand2=(7 + s, 101), foot2=(-17, 4), elbow=1,
                elbow2=-1, knee=1, knee2=-1, toe=-36, toe2=216, head=-turn * 11, hold=hold, move=1300)


add("upper_back_rotation.chair_rotation",
    _chair(-1, 450), _chair(0, 0), _chair(1, 450), view="front", props=[("bench", -24, 24, 0, 59)])


# On the mat like the open book, but the straight arm sweeps round past the head.
def _sweep(a, head, hold):
    return pose((0, 60), 180, angles(a, a), angles(98, 8), hand2=angles(96, 96), foot2=angles(88, 2), head=head,
                toe=60, toe2=60, hold=hold, move=800)


add("upper_back_rotation.arm_circle",
    _sweep(92, -8, 300), _sweep(142, -4, 0), _sweep(194, 0, 0), _sweep(238, 6, 0), _sweep(276, 10, 450),
    floor=False, props=[_MAT])


def _elbow(side, head, hold):
    """One hand behind the head; side is which way the elbow points: -1 down, 1 up, between them it passes by."""
    hip, leg = kneel((-21, 6), 90)
    n = shoulder(hip, 10.5)
    skull = polar(n, 10.5 + head * 0.5, 16)
    return pose(hip, 10.5, polar(skull, 100, 8), leg, hand2=(28, 2), toe=180, elbow=side, elbow2=-1, head=head,
                hold=hold, move=900)


add("upper_back_rotation.elbow_rotation",
    _elbow(-1, -18, 350), _elbow(0.1, 0, 0), _elbow(1, 24, 450))

# ---- crawl ------------------------------------------------------------------------------------------------------


def _baby(hand, hand2, thigh, thigh2, lift=0, lift2=0):
    """Hands-and-knees crawl: thigh angles from the hip; lift raises that shin and knee."""
    return pose((-21, 48), 10, hand, angles(thigh, 180 - lift), hand2=hand2, foot2=angles(thigh2, 180 - lift2),
                toe=180, toe2=180, elbow=-1, move=420)


add("crawl.hands_knees",
    _baby((39, 2), (17, 2), 253, 288),
    _baby((28, 2), (30, 11), 279, 268, lift=10),
    _baby((17, 2), (39, 2), 288, 253),
    _baby((30, 11), (28, 2), 268, 279, lift2=10),
    loop="round")


def _bear(hand=(28, 2), hand2=(28, 2), foot=(-52, 9), foot2=(-52, 9), hip=(-22, 52), torso=6, head=0, **more):
    more.setdefault("move", 450)
    return pose(hip, torso, hand, foot, hand2=hand2, foot2=foot2, toe=-55, toe2=-55, elbow=-1, head=head, **more)


add("crawl.bear_hold",
    _bear(hip=(-22, 47), foot=(-54, 9), foot2=(-54, 9), hold=200, move=1200),
    _bear(hold=2600, move=1200))

add("crawl.bear_lift",
    _bear(hand=(34, 15), foot2=(-55, 20), hold=400, move=700),
    _bear(hold=100, move=700),
    _bear(hand2=(34, 15), foot=(-55, 20), hold=400, move=700))

_walk = [
    _bear(hand=(40, 2), hand2=(17, 2), foot=(-61, 9), foot2=(-42, 9)),
    _bear(hand=(29, 2), hand2=(29, 13), foot=(-52, 19), foot2=(-52, 9)),
    _bear(hand=(17, 2), hand2=(40, 2), foot=(-42, 9), foot2=(-61, 9)),
    _bear(hand=(29, 13), hand2=(29, 2), foot=(-52, 9), foot2=(-52, 19)),
]
add("crawl.forward", *_walk, loop="round")

# The same steps run the other way, looking down and back past the hands.
add("crawl.backward",
    *[dict(p, head=-28) for p in (_walk[0], _walk[3], _walk[2], _walk[1])],
    loop="round")


def _spider(x, hr, hl, fr, fl):
    """Seen from above: the body at x, and how far each hand and foot has stepped sideways."""
    return pose((x, 80), 90, (38 + hr, 158), (30 + fr, 36), hand2=(-38 + hl, 158), foot2=(-30 + fl, 36),
                elbow=-1, elbow2=1, knee=1, knee2=-1, toe=60, toe2=120, hold=100, move=450)


add("crawl.lateral",
    _spider(0, 0, 0, 0, 0),
    _spider(10, 24, 0, 24, 0),
    _spider(24, 24, 24, 24, 24),
    view="front", floor=False, props=[("bench", -75, 100, -15, 195)])


def _leopard(hand, hand2, foot, foot2):
    """Low and long: the steps with the feet are short, so the knees skim the floor without touching it."""
    return pose((-24, 38), -2, hand, foot, hand2=hand2, foot2=foot2, toe=-55, toe2=-55, elbow=-1, head=10, move=450)


_out, _mid, _in = (-102, 10), (-97, 18), (-93, 11)
add("crawl.leopard",
    _leopard((42, 2), (16, 2), _out, _in),
    _leopard((29, 2), (32, 12), _mid, (-97, 11)),
    _leopard((16, 2), (42, 2), _in, _out),
    _leopard((32, 12), (29, 2), (-97, 11), _mid),
    loop="round")

# ---- wrist_prep -------------------------------------------------------------------------------------------------


def _wrist_circle(dx, dy):
    return seiza(90, (31 + dx, 54 + dy), (39 + dx, 58 + dy), elbow=-1, move=300)


add("wrist_prep.circles",
    _wrist_circle(0, 7), _wrist_circle(7, 0), _wrist_circle(0, -7), _wrist_circle(-7, 0), loop="round")


def _openers(hand, hand2):
    return pose((0, 86), 90, hand, (5, 4), hand2=hand2, foot2=(-5, 4), toe=0, toe2=0, elbow=-1, hold=350, move=500)


add("wrist_prep.hand_openers", _openers((45, 130), (43, 128)), _openers((53, 141), (52, 122)))


def _turns(a):
    return pose((0, 86), 90, angles(268, a), (5, 4), hand2=angles(262, a + 7), foot2=(-5, 4), toe=0, toe2=0, hold=350,
                move=800)


add("wrist_prep.forearm_turns", _turns(14), _turns(346))


def _tilt(x):
    return crossed(90, (x, 42), (-x, 42), hold=350, move=900)


add("wrist_prep.side_tilts", _tilt(8), _tilt(22), view="front")


def _palms(y, hold):
    return crossed(90, (3, y), (-3, y), hold=hold, move=1600)


add("wrist_prep.palms_together", _palms(52, 150), _palms(30, 2600), view="front")


def _sit_back(hand, torso, a=122, hold=300, move=800):
    hip, leg = kneel((-21, 6), a)
    return pose(hip, torso, hand, leg, toe=180, elbow=-1, hold=hold, move=move)


add("wrist_prep.floor_press", _sit_back((24, 2), 12), _sit_back((24, 2), 8, a=108, hold=600))
add("wrist_prep.finger_lifts", _sit_back((28, 2), 9, a=130), _sit_back((28, 8), 9, a=130, hold=600, move=600))

# ---- neck_prep --------------------------------------------------------------------------------------------------

add("neck_prep.chin_tuck",
    seiza(90, head=-24, hold=350, move=900),
    seiza(90, head=8, hold=600, move=900))


def _neck_tilt(head, hold=450):
    return crossed(90, head=head, hold=hold, move=1100)


add("neck_prep.side_tilt", _neck_tilt(44), _neck_tilt(0, 0), _neck_tilt(-44), view="front")


def _neck_turn(head, hold=450):
    return pose((0, 86), 90, (25, 84), (11, 4), hand2=(-25, 84), foot2=(-11, 4), elbow=1, elbow2=-1, knee=1,
                knee2=-1, toe=-36, toe2=216, head=head, hold=hold, move=1100)


add("neck_prep.turn", _neck_turn(9), _neck_turn(0, 0), _neck_turn(-9), view="front")

add("neck_prep.look_up_down",
    seiza(90, head=-48, hold=450, move=1100),
    seiza(90, head=0, move=1100),
    seiza(90, head=42, hold=450, move=1100))

# ---- balance ----------------------------------------------------------------------------------------------------


def _tandem(x, torso):
    return pose((x, 86), torso, angles(283, 300), (14, 4), hand2=angles(258, 275), foot2=(-5, 4), toe=0, toe2=0,
                hold=2600 if torso == 90 else 200, move=1400)


add("balance.tandem_stance", _tandem(4, 91), _tandem(5, 90), props=[("wall", 46)])


def _one_leg(hand, hand2, foot, torso, hold, toe=None, stand=(0, 4), move=1400):
    return pose((0, stand[1] + 82), torso, hand, foot, hand2=hand2, foot2=stand, toe=toe, toe2=0, elbow=-1,
                hold=hold, move=move)


add("balance.wall_stance",
    _one_leg((50, 118), angles(268, 278), angles(276, 258), 91, 200),
    _one_leg((50, 118), angles(268, 278), angles(272, 208), 90, 2600),
    props=[("wall", 53)])

add("balance.single_stance",
    _one_leg(angles(285, 305), angles(255, 275), angles(280, 260), 90, 200),
    _one_leg(angles(300, 320), angles(240, 262), angles(324, 252), 90, 2600),
    props=[("wall", 58)])

add("balance.soft_surface",
    _one_leg(angles(285, 305), angles(255, 275), angles(276, 250), 90, 200, stand=(0, 10)),
    _one_leg(angles(330, 346), angles(214, 232), angles(296, 226), 89, 2600, stand=(0, 10)),
    props=[("wall", 58), ("bench", -13, 19, 0, 6)])


def _clock(foot, torso, hold):
    return pose((0, 82), torso, angles(285, 305), foot, hand2=angles(255, 275), foot2=(0, 4), toe=-45, toe2=0,
                elbow=-1, hold=hold, move=800)


add("balance.clock_reach",
    _clock((42, 11), 93, 350),
    _clock((5, 14), 90, 0),
    _clock((-42, 11), 86, 350),
    _clock((-9, 20), 90, 150),
    loop="round", props=[("wall", 60)])


def _look(head, hold):
    return pose((0, 87), 90, angles(292, 280), angles(270, 270), hand2=angles(248, 260), foot2=angles(252, 298),
                toe=-36, toe2=216, head=head, hold=hold, move=1400)


add("balance.head_turn", _look(13, 700), _look(-13, 700), view="front", props=[("wall", 52)])

# ---- cardio_timed -----------------------------------------------------------------------------------------------


def _step(near_leg, far_leg, near_arm, far_arm, hip=86, torso=90, move=300):
    return pose((0, hip), torso, near_arm, near_leg, hand2=far_arm, foot2=far_leg, move=move)


_down, _back, _fwd = (0, 4), angles(245, 285), angles(305, 25)
add("cardio_timed.march",
    _step(angles(342, 268), _down, angles(250, 285), angles(310, 355)),
    _step(_down, _down, angles(272, 300), angles(268, 296)),
    _step(_down, angles(342, 268), angles(310, 355), angles(250, 285)),
    _step(_down, _down, angles(268, 296), angles(272, 300)),
    loop="round")

add("cardio_timed.high_knees",
    _step(angles(8, 262), (-3, 9), angles(232, 320), angles(325, 55), hip=89, torso=91, move=200),
    _step((2, 16), (-3, 16), angles(262, 345), angles(285, 15), hip=94, torso=91, move=200),
    _step((-3, 9), angles(8, 262), angles(325, 55), angles(232, 320), hip=89, torso=91, move=200),
    _step((-3, 16), (2, 16), angles(285, 15), angles(262, 345), hip=94, torso=91, move=200),
    loop="round")


def _jack(x, hip, hx, hy, rx, ry, lx, ly, move):
    return pose((x, hip), 90, (x + hx, hy), (rx, ry), hand2=(x - hx, hy), foot2=(lx, ly), elbow=1, elbow2=-1,
                knee=1, knee2=-1, toe=-36, toe2=216, move=move)


add("cardio_timed.step_jack",
    _jack(0, 86, 27, 84, 10, 5, -10, 5, 450),
    _jack(9, 81, 40, 176, 40, 6, -10, 5, 450),
    _jack(0, 86, 27, 84, 10, 5, -10, 5, 450),
    _jack(-9, 81, 40, 176, 10, 5, -40, 6, 450),
    view="front", loop="round")

add("cardio_timed.jumping_jacks",
    _jack(0, 86, 27, 84, 10, 6, -10, 6, 220),
    _jack(0, 93, 68, 135, 23, 14, -23, 14, 220),
    _jack(0, 81, 34, 185, 36, 6, -36, 6, 220),
    view="front")


def _climb(foot, foot2, hip=43, torso=16):
    return pose((-4, hip), torso, (47, 2), foot, hand2=(47, 2), foot2=foot2, toe=-55, toe2=-55, elbow=-1, move=280)


add("cardio_timed.mountain_climber",
    _climb((-4, 15), (-80, 9)),
    _climb((-56, 28), (-56, 28), hip=48, torso=12),
    _climb((-80, 9), (-4, 15)))
