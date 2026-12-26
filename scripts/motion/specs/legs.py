"""Legs: squat, hinge, calf, lunge, explosive, standing hinge, step, inner thigh, outer hip, lower leg,
glute kickback, bench squat and hamstring curl chains."""
import math

from rig import angles, motion, polar, pose

MOTIONS = {}

DOWN = angles(270, 270)
AHEAD = angles(0, 0)


def shoulder(hip, torso):
    return polar(hip, torso, 50)


def on_hips(torso=90):
    """Hands resting on the hips, turning with the trunk."""
    return angles(240 + torso - 90, 320 + torso - 90)


def crossed(torso=90):
    """Hands crossed on the chest."""
    return angles(torso + 210, torso + 25)


# --------------------------------------------------------------------------------------------- squat
# Holding a door frame: the hands stay on it, feet flat.
MOTIONS["squat.assisted"] = motion(
    pose((0, 87), 90, (42, 106), (0, 4), elbow=-1, toe=0, hold=300),
    pose((-28, 38), 66, (42, 106), (0, 4), elbow=-1, toe=0, hold=250),
    props=[("pole", 45)],
)
MOTIONS["squat.wall_sit"] = motion(
    pose((-2, 72), 90, angles(268, 272), (40, 4), toe=0, elbow=-1, hold=200, move=1400),
    pose((-2, 45), 90, angles(268, 275), (40, 4), toe=0, elbow=-1, hold=2600, move=1400),
    props=[("wall", -13)],
)
MOTIONS["squat.full"] = motion(
    pose((0, 87), 90, angles(272, 275), (0, 4), toe=0, elbow=-1, hold=300),
    pose((-28, 37), 55, AHEAD, (0, 4), toe=0, elbow=-1, hold=250),
)
# Long stride, back heel up; straight down until the back knee nearly touches.
MOTIONS["squat.split"] = motion(
    pose((-3, 76), 90, on_hips(), (38, 4), foot2=(-47, 14), toe=0, toe2=-70, elbow=-1, hold=250),
    pose((-3, 49), 88, on_hips(), (38, 4), foot2=(-47, 14), toe=0, toe2=-70, elbow=-1, hold=250),
)
# Back foot laces down on the bench.
MOTIONS["squat.bulgarian"] = motion(
    pose((-5, 80), 86, on_hips(86), (24, 4), foot2=(-50, 39), toe=0, toe2=182, elbow=-1, hold=250),
    pose((-14, 47), 78, on_hips(78), (24, 4), foot2=(-50, 39), toe=0, toe2=182, elbow=-1, hold=250),
    props=[("bench", -76, -42, 0, 35)],
)
MOTIONS["squat.assisted_pistol"] = motion(
    pose((-1, 87), 90, (38, 104), (0, 4), foot2=angles(292, 292), toe=0, toe2=15, elbow=-1, hold=300, move=1400),
    pose((-22, 29), 62, (38, 104), (0, 4), foot2=angles(3, 3), toe=0, toe2=75, elbow=-1, hold=300, move=900),
    props=[("pole", 41)],
)


# The rear foot (near side) is held behind by the hand on the same side.
def shrimp(hip, torso, thigh, shin, free_arm, **kw):
    foot = polar(polar(hip, thigh, 42), shin, 41)
    return pose(hip, torso, foot, angles(thigh, shin), hand2=free_arm, foot2=(0, 4), toe2=0, elbow=-1,
                elbow2=-1, knee2=1, **kw)


MOTIONS["squat.shrimp"] = motion(
    shrimp((0, 87), 90, 264, 104, angles(300, 340), hold=300, move=1300),
    shrimp((-13, 46), 62, 251, 90, AHEAD, hold=300, move=900),
)
MOTIONS["squat.pistol"] = motion(
    pose((0, 87), 90, angles(290, 300), angles(294, 294), foot2=(0, 4), toe=15, toe2=0, elbow=-1, hold=300, move=1400),
    pose((-22, 27), 52, AHEAD, angles(5, 5), foot2=(0, 4), toe=75, toe2=0, elbow=-1, hold=350, move=900),
)

# --------------------------------------------------------------------------------------------- hinge
# Lying on the back, head left. Shoulders stay at (-50, 9), arms flat on the floor.
FLAT = (4, 2)
MOTIONS["hinge.bridge"] = motion(
    pose((0, 9), 180, FLAT, (38, 4), toe=0, hold=250),
    pose((-4, 28), 202, FLAT, (38, 4), toe=0, head=-22, hold=700),
)
MOTIONS["hinge.single_bridge"] = motion(
    pose((0, 9), 180, FLAT, (38, 4), foot2=angles(48, 48), toe=0, toe2=110, hold=250),
    pose((-4, 28), 202, FLAT, (38, 4), foot2=angles(48, 48), toe=0, toe2=110, head=-22, hold=800),
)
# Shoulder blades on the bench edge; level from shoulders to knee at the top.
MOTIONS["hinge.hip_thrust"] = motion(
    pose((-10.6, 11.2), 142, angles(300, 335), (43, 4), foot2=angles(85, 345), toe=0, head=-22, hold=250),
    pose((0, 42), 180, angles(340, 8), (43, 4), foot2=angles(55, 330), toe=0, head=-30, hold=600),
    props=[("bench", -82, -45, 0, 33)],
)
# Hips stay up while both heels slide in and out.
MOTIONS["hinge.slider_curl"] = motion(
    pose((-2, 22), 196, FLAT, (74, 6), toe=55, head=-16, hold=200, move=1300),
    pose((-6, 31), 208, FLAT, (36, 6), toe=40, head=-28, hold=300, move=1300),
    props=[("slider_feet",)],
)


# Kneeling with the knee fixed at (0, 6); straight from knee to head at `lean` degrees above the floor.
def nordic(lean, hand, **kw):
    hip = polar((0, 6), lean, 42)
    return pose(hip, lean, hand, angles(lean + 180, 176), toe=200, **kw)


ANCHOR = ("bench", -50, -33, 12, 24)
MOTIONS["hinge.nordic_negative"] = motion(
    nordic(90, (17, 84), elbow=-1, hold=300, move=2200),
    nordic(48, (80, 56), elbow=-1, move=1800),
    nordic(13, (93, 2), elbow=-1, hold=200, move=600),
    nordic(32, (93, 2), elbow=-1, move=900),
    props=[ANCHOR], loop="round",
)
MOTIONS["hinge.nordic"] = motion(
    nordic(90, (16, 82), elbow=-1, hold=300, move=1800),
    nordic(56, (74, 66), elbow=-1, move=900),
    nordic(24, (101, 27), elbow=-1, hold=200, move=1400),
    props=[ANCHOR],
)

# --------------------------------------------------------------------------------------------- calf
# The ball of the foot stays at (11, 3); only the heel moves.
MOTIONS["calf.two_leg"] = motion(
    pose((-2, 87), 90, DOWN, (-2, 4), toe=0, elbow=-1, hold=200, move=700),
    pose((4.5, 97.3), 90, DOWN, (4.5, 14.3), toe=-60, elbow=-1, hold=600, move=1200),
)
# Balls of the feet on the step edge, heels dropping below it.
MOTIONS["calf.elevated"] = motion(
    pose((0, 98.5), 90, DOWN, (0.2, 15.5), toe=25, elbow=-1, hold=400, move=800),
    pose((4.5, 114.6), 90, DOWN, (4.5, 31.6), toe=-55, elbow=-1, hold=500, move=1400),
    props=[("bench", 6, 48, 0, 18)],
)
MOTIONS["calf.single"] = motion(
    pose((-2, 87), 90, (43, 122), (-2, 4), hand2=DOWN, foot2=angles(268, 190), toe=0, elbow=-1, hold=200, move=700),
    pose((4.5, 97.3), 90, (43, 122), (4.5, 14.3), hand2=DOWN, foot2=angles(268, 190), toe=-60, elbow=-1, hold=600, move=1200),
    props=[("wall", 45)],
)
MOTIONS["calf.single_elevated"] = motion(
    pose((0, 98.5), 90, on_hips(), (0.2, 15.5), foot2=angles(266, 188), toe=25, elbow=-1, hold=400, move=800),
    pose((4.5, 114.6), 90, on_hips(), (4.5, 31.6), foot2=angles(266, 188), toe=-55, elbow=-1, hold=500, move=1500),
    props=[("bench", 6, 48, 0, 18)],
)
MOTIONS["calf.pogo"] = motion(
    pose((1, 94.5), 89, angles(262, 345), (2.6, 13), toe=-50, elbow=-1, hold=40, move=220),
    pose((3, 108), 90, angles(268, 350), (3, 26), toe=-68, elbow=-1, hold=0, move=220),
)

# --------------------------------------------------------------------------------------------- lunge
# The front (near) foot never moves; the far foot steps back.
MOTIONS["lunge.reverse"] = motion(
    pose((0, 87), 90, on_hips(), (0, 4), foot2=(0, 4), toe=0, toe2=0, elbow=-1, hold=250, move=500),
    pose((-16, 76), 87, on_hips(), (0, 4), foot2=(-48, 22), toe=0, toe2=-45, elbow=-1, move=600),
    pose((-41, 49), 88, on_hips(), (0, 4), foot2=(-85, 14), toe=0, toe2=-70, elbow=-1, hold=250, move=800),
)


def walk(hip, near, far, toe, toe2, **kw):
    return pose(hip, 89, on_hips(), near, foot2=far, toe=toe, toe2=toe2, elbow=-1, **kw)


# Walking on the spot: the legs take turns in front.
MOTIONS["lunge.walking"] = motion(
    walk((0, 49), (41, 4), (-44, 14), 0, -70, hold=200, move=700),
    walk((2, 85), (2, 4), (-10, 20), 0, -40, move=700),
    walk((0, 49), (-44, 14), (41, 4), -70, 0, hold=200, move=700),
    walk((2, 85), (-10, 20), (2, 4), -40, 0, move=700),
    loop="round",
)


# Facing us, hands clasped in front of the chest.
def wide(hip, near, far, torso=90, toe=-30, toe2=210, **kw):
    chest = polar(hip, torso, 34)
    return pose(hip, torso, (chest[0] + 3, chest[1]), near, hand2=(chest[0] - 3, chest[1]), foot2=far,
                elbow=1, elbow2=-1, knee=1, knee2=-1, toe=toe, toe2=toe2, **kw)


MOTIONS["lunge.lateral"] = motion(
    wide((-29, 87), (-19, 4), (-39, 4), hold=250, move=500),
    wide((-10, 77), (38, 15), (-39, 4), move=600),
    wide((33, 54), (78, 4), (-39, 4), torso=86, hold=350, move=900),
    view="front",
)
MOTIONS["lunge.cossack"] = motion(
    wide((-28, 29), (58, 4), (-58, 4), torso=94, toe=90, toe2=210, hold=300, move=1100),
    wide((0, 63), (58, 4), (-58, 4), move=1100),
    wide((28, 29), (58, 4), (-58, 4), torso=86, toe=-30, toe2=90, hold=300, move=1100),
    view="front",
)
# Straight from knees to shoulders, leaning back as the knees travel forward over the toes.
MOTIONS["lunge.sissy"] = motion(
    pose((-2, 87), 90, (40, 108), (-2, 4), hand2=DOWN, toe=0, elbow=-1, hold=250, move=1200),
    pose((13, 76), 122, (41, 108), (4, 14), hand2=angles(262, 285), toe=-57.5, elbow=-1, hold=250, move=900),
    props=[("wall", 44)],
)

# --------------------------------------------------------------------------------------------- explosive
MOTIONS["explosive.snap_down"] = motion(
    pose((4.5, 97), 90, angles(82, 88), (4.5, 14.3), toe=-60, elbow=-1, hold=250, move=230),
    pose((-22, 63), 56, angles(222, 235), (-2, 4), toe=0, elbow=-1, hold=900, move=900),
)
MOTIONS["explosive.jump_squat"] = motion(
    pose((-24, 48), 52, angles(215, 225), (-2, 4), toe=0, elbow=-1, hold=100, move=300),
    pose((3, 96), 88, angles(20, 45), (3, 13), toe=-55, elbow=-1, move=250),
    pose((1, 121), 90, angles(78, 92), (-1, 41), toe=-70, elbow=-1, hold=60, move=300),
)


def box(hip, torso, arm, near, far=None, toe=0, toe2=0, **kw):
    return pose(hip, torso, arm, near, foot2=far or near, toe=toe, toe2=toe2, elbow=-1, **kw)


MOTIONS["explosive.box_jump"] = motion(
    box((-32, 56), 55, angles(215, 228), (-10, 4), hold=200, move=320),
    box((8, 108), 72, angles(30, 55), (22, 58), toe=-30, toe2=-30, move=320),
    box((30, 82), 58, AHEAD, (52, 39), hold=450, move=700),
    box((51, 122), 90, DOWN, (52, 39), hold=350, move=600),
    box((30, 102), 82, angles(285, 300), (14, 40), (52, 39), toe=-30, move=550),
    box((9, 80), 80, angles(290, 310), (-6, 4), (18, 41), toe2=-30, move=600),
    props=[("bench", 30, 86, 0, 35)], loop="round",
)
MOTIONS["explosive.broad_jump"] = motion(
    pose((-86, 53), 48, angles(212, 225), (-62, 4), toe=0, elbow=-1, hold=150, move=330),
    pose((-4, 92), 65, angles(25, 40), (-10, 36), toe=-40, elbow=-1, move=330),
    pose((40, 52), 55, angles(350, 5), (64, 4), toe=0, elbow=-1, hold=700, move=700),
    pose((62, 87), 90, DOWN, (64, 4), toe=0, elbow=-1, hold=250, move=800),
    pose((-12, 85), 90, DOWN, (-26, 4), foot2=(2, 14), toe=0, toe2=-20, elbow=-1, move=800),
    loop="round",
)
# Push-up positions with the toes planted and a straight line from heels to shoulders.
TOES = (-84, 9)
PUSH_BOTTOM = dict(hip=(-1.3, 16.2), torso=5, hand=(44, 2), foot=TOES, elbow=-1, toe=-60)
PUSH_TOP = dict(hip=(-6.6, 39), torso=21.2, hand=(44, 2), foot=TOES, elbow=-1, toe=-60)
MOTIONS["explosive.clap_push"] = motion(
    pose(**PUSH_BOTTOM, hold=120, move=280),
    pose(**PUSH_TOP, move=200),
    pose((-9.4, 45.4), 26, (42, 45), TOES, elbow=-1, toe=-60, hold=80, move=260),
)
MOTIONS["explosive.explosive_pull"] = motion(
    pose((0, 95), 90, (0, 200), angles(268, 264), elbow=-1, hold=300, move=300),
    pose((-6, 130), 88, (0, 200), angles(275, 258), elbow=-1, move=200),
    pose((2, 160), 104, (0, 200), angles(282, 255), elbow=-1, hold=200, move=1500),
    props=[("bar", 0, 200)], floor=False,
)
# Hands and toes leave the floor together, arms reaching forward.
MOTIONS["explosive.superman"] = motion(
    pose(**PUSH_BOTTOM, hold=150, move=280),
    pose(**PUSH_TOP, move=280),
    pose((-6, 62), 4, (98, 70), (-88.5, 57), elbow=-1, head=12, toe=190, hold=80, move=320),
)

# --------------------------------------------------------------------------------------------- standing hinge
MOTIONS["standing_hinge.wall_touch"] = motion(
    pose((0, 87), 90, on_hips(), (0, 4), toe=0, elbow=-1, hold=300, move=1100),
    pose((-21, 77), 40, on_hips(40), (0, 4), toe=0, elbow=-1, hold=400, move=900),
    props=[("wall", -30)],
)
MOTIONS["standing_hinge.good_morning"] = motion(
    pose((0, 87), 90, crossed(), (0, 4), toe=0, elbow=-1, hold=250, move=1400),
    pose((-22, 78), 8, crossed(8), (0, 4), toe=0, elbow=-1, hold=250, move=900),
)
# Front (near) foot flat, back foot a half step behind on its toes.
MOTIONS["standing_hinge.staggered"] = motion(
    pose((0, 85), 90, DOWN, (4, 4), foot2=(-20, 11), toe=0, toe2=-50, elbow=-1, hold=250, move=1400),
    pose((-16, 77), 24, DOWN, (4, 4), foot2=(-20, 11), toe=0, toe2=-50, elbow=-1, hold=300, move=900),
)


def single_leg(hip, torso, hand, free, hand2=None, **kw):
    return pose(hip, torso, hand, (0, 4), hand2=hand2, foot2=free, toe=0, elbow=-1, **kw)


MOTIONS["standing_hinge.supported_single"] = motion(
    single_leg((0, 87), 90, DOWN, angles(262, 250), hand2=(49, 108), hold=300, move=1400),
    single_leg((-19, 80), 22, DOWN, angles(202, 202), hand2=(49, 108), toe2=290, hold=400, move=1100),
    props=[("wall", 51)],
)
MOTIONS["standing_hinge.single"] = motion(
    single_leg((-1, 87), 90, DOWN, angles(262, 250), hold=300, move=1400),
    single_leg((-9, 83), 10, DOWN, angles(190, 190), toe2=278, hold=400, move=1100),
)
# Arms out to the sides: drawn one below and one above the trunk.
MOTIONS["standing_hinge.t_hold"] = motion(
    single_leg((-5, 85), 45, angles(265, 265), angles(225, 225), hand2=angles(95, 95), toe2=312, hold=200, move=1600),
    single_leg((-8, 83), 2, angles(262, 262), angles(182, 182), hand2=angles(98, 98), toe2=270, hold=2600, move=1600),
)
MOTIONS["standing_hinge.long_lever"] = motion(
    single_leg((-1, 87), 90, angles(86, 86), angles(262, 252), hold=300, move=3000),
    single_leg((-9, 83), 8, angles(8, 8), angles(188, 188), toe2=276, hold=300, move=3000),
)

# --------------------------------------------------------------------------------------------- step
STEP = ("bench", 20, 70, 0, 18)


def climb(hip, torso, near, far, hand, toe=0, toe2=0, **kw):
    return pose(hip, torso, hand, near, foot2=far, toe=toe, toe2=toe2, elbow=-1, **kw)


def step_up(hands, props, down=800):
    low, lift, place, drive, top = hands
    return motion(
        climb((0, 87), 90, (0, 4), (0, 4), low, hold=250, move=500),
        climb((1, 86), 86, (15, 34), (0, 4), lift, toe=-10, move=500),
        climb((10, 81), 74, (36, 22), (0, 4), place, move=700),
        climb((28, 99), 82, (36, 22), (16, 32), drive, toe2=-30, move=down),
        climb((34, 105), 90, (36, 22), (34, 22), top, hold=350, move=down),
        props=props,
    )


RAIL = [("parallel", 29, 108), ("bench", 73, 76, 0, 108)]
MOTIONS["step.supported_up"] = step_up([(30, 108)] * 5, [STEP, *RAIL])
MOTIONS["step.up"] = step_up([DOWN, angles(280, 300), angles(285, 320), angles(280, 300), DOWN], [STEP], down=900)


def step_down(hand_top, hand_low, props, torso):
    return motion(
        pose((24, 105), 90, hand_top, (24, 22), foot2=(42, 24), toe=0, toe2=8, elbow=-1, hold=300, move=2800),
        pose((11, 83), torso, hand_low, (24, 22), foot2=(45, 8), toe=0, toe2=28, elbow=-1, hold=200, move=1100),
        props=props,
    )


MOTIONS["step.supported_down"] = step_down((50, 120), (50, 120), [("bench", -20, 36, 0, 18), ("pole", 52)], 76)
MOTIONS["step.down"] = step_down(AHEAD, AHEAD, [("bench", -20, 36, 0, 18)], 70)


# Facing us, stepping up sideways with the near foot.
def side_step(hip, near, far, **kw):
    x, y = hip
    return pose(hip, 90, (x + 21, y - 2), near, hand2=(x - 21, y - 2), foot2=far, elbow=1, elbow2=-1,
                knee=1, knee2=-1, toe=-30, toe2=210, **kw)


MOTIONS["step.lateral_up"] = motion(
    side_step((-6, 87), (2, 4), (-14, 4), hold=250, move=500),
    side_step((-6, 86), (15, 32), (-14, 4), move=500),
    side_step((6, 83), (32, 22), (-14, 4), move=700),
    side_step((20, 99), (32, 22), (3, 30), move=700),
    side_step((24, 105), (32, 22), (16, 22), hold=350, move=900),
    props=[("bench", 11, 62, 0, 18)], view="front",
)


# The far foot stays on the edge of the step; the near heel goes down beside it.
def side_down(hip, near, **kw):
    x, y = hip
    return pose(hip, 90, (x + 30, y + 3), near, hand2=(x - 30, y + 3), foot2=(3, 22), elbow=1, elbow2=-1,
                knee=1, knee2=-1, toe=-30, toe2=210, **kw)


MOTIONS["step.lateral_down"] = motion(
    side_down((9, 105), (25, 24), hold=300, move=2800),
    side_down((13, 86), (31, 5), hold=200, move=1100),
    props=[("bench", -48, 14, 0, 18)], view="front",
)

# --------------------------------------------------------------------------------------------- inner thigh
# Lying, knees bent, a cushion between them: the far knee closes onto it.
MOTIONS["inner_thigh.squeeze"] = motion(
    pose((0, 9), 180, FLAT, (38, 4), foot2=(48, 4), toe=0, toe2=0, hold=300, move=1100),
    pose((0, 9), 180, FLAT, (38, 4), foot2=(39, 4), toe=0, toe2=0, hold=2600, move=1100),
    props=[("bench", 18, 34, 36, 50)],
)
# On the side, head left. Orange: the straight bottom leg; grey: the top leg with its foot planted in front.
MOTIONS["inner_thigh.side_lift"] = motion(
    pose((0, 12), 180, (-8, 3), (82, 6), hand2=(-103, 5), foot2=(40, 4), toe=-10, toe2=0, head=-8, hold=250, move=900),
    pose((0, 12), 180, (-8, 3), (80, 30), hand2=(-103, 5), foot2=(40, 4), toe=5, toe2=0, head=-8, hold=500, move=900),
)


# Side plank on the forearm with the top knee on the bench. The hand stays at (-77, 2); lowering the hips
# tips the upper arm and keeps the knee on the seat.
def copenhagen(hip_y, bottom_leg, **kw):
    knee, elbow = (41.7, 41.0), (-50.0, 2.0)
    hip = (knee[0] - math.sqrt(42 ** 2 - (knee[1] - hip_y) ** 2), hip_y)
    dx, dy = hip[0] - elbow[0], hip[1] - elbow[1]
    d = math.hypot(dx, dy)
    along = (28 ** 2 - 50 ** 2 + d * d) / (2 * d)
    off = math.sqrt(28 ** 2 - along ** 2)
    neck = (elbow[0] + (dx * along - dy * off) / d, elbow[1] + (dy * along + dx * off) / d)
    torso = math.degrees(math.atan2(neck[1] - hip[1], neck[0] - hip[0]))
    thigh = math.degrees(math.atan2(knee[1] - hip[1], knee[0] - hip[0]))
    leg = angles(thigh, 0)
    resting = angles(torso + 182, torso + 182)
    return pose(hip, torso, (-77, 2), leg, hand2=resting, foot2=bottom_leg, elbow=1, head=-8, toe=10, toe2=0, **kw)


SEAT = ("bench", 34, 92, 0, 35)
MOTIONS["inner_thigh.assisted"] = motion(
    copenhagen(22, (76, 4), hold=200, move=1500),
    copenhagen(36, (76, 4), hold=2600, move=1500),
    props=[SEAT],
)
MOTIONS["inner_thigh.short"] = motion(
    copenhagen(19, angles(346, 0), hold=200, move=1500),
    copenhagen(37, angles(338, 354), hold=2600, move=1500),
    props=[SEAT],
)
MOTIONS["inner_thigh.short_raise"] = motion(
    copenhagen(37, angles(340, 354), hold=350, move=2000),
    copenhagen(15, angles(350, 0), hold=250, move=2000),
    props=[SEAT],
)

# --------------------------------------------------------------------------------------------- outer hip


# Facing us, one hand on the wall at the left; the outside (near) leg lifts.
def side_raise_stand(near, toe, **kw):
    return pose((0, 87), 90, (11, 92), near, hand2=(-50, 112), foot2=(-9, 4), elbow=1, elbow2=1,
                knee=1, knee2=-1, toe=toe, toe2=210, **kw)


MOTIONS["outer_hip.standing_raise"] = motion(
    side_raise_stand((10, 4), -30, hold=250, move=900),
    side_raise_stand((60, 23), -20, hold=350, move=1300),
    props=[("wall", -53)], view="front",
)


# On the side, knees bent, feet together: only the top (orange) knee opens.
def clam(thigh, shin, **kw):
    return pose((0, 12), 180, (-8, 3), angles(thigh, shin), hand2=(-103, 5), foot2=angles(355, 157), head=-8,
                toe=150, toe2=150, **kw)


MOTIONS["outer_hip.clamshell"] = motion(
    clam(355, 157, hold=300, move=900),
    clam(36, 191, hold=450, move=1100),
)


# Bottom (grey) knee bent, straight top leg lifting.
def side_lying(leg, toe, **kw):
    return pose((0, 14), 180, (-8, 3), angles(leg, leg), hand2=(-103, 5), foot2=angles(351, 142), head=-9,
                toe=toe, toe2=120, **kw)


MOTIONS["outer_hip.side_raise"] = motion(
    side_lying(0, -75, hold=250, move=900),
    side_lying(38, -40, hold=400, move=1300),
)


# On the step on the far leg; the near hip drops and lifts.
def hike(torso, near_y, **kw):
    a = math.radians(torso - 90)
    hip = (-9 + 8 * math.cos(a), 105 + 8 * math.sin(a))
    x, y = hip
    return pose(hip, torso, (x + 12, y + 6), (10, near_y), hand2=(-47, 122), foot2=(-9, 22), elbow=1, elbow2=1,
                knee=1, knee2=-1, toe=-30, toe2=210, head=90 - torso, **kw)


MOTIONS["outer_hip.hip_hike"] = motion(
    hike(91, 25, hold=450, move=1200),
    hike(80, 19, hold=300, move=1200),
    props=[("bench", -46, 1, 0, 18), ("wall", -50)], view="front",
)


# Facing us beside a wall at the right: the near knee lifts and presses into it.
def press(thigh, shin, **kw):
    return pose((0, 87), 90, angles(285, 245), angles(thigh, shin), hand2=angles(255, 295), foot2=angles(270, 270),
                toe=-30, toe2=210, **kw)


MOTIONS["outer_hip.wall_press"] = motion(
    press(292, 265, hold=200, move=1300),
    press(355, 265, hold=2600, move=1300),
    props=[("wall", 58)], view="front",
)


# Side plank on the forearm (hand at (-77, 2)) and the bottom knee; the top (orange) leg rises.
def knee_plank(leg, **kw):
    return pose((-1.7, 17), 165, (-77, 2), angles(leg, leg), hand2=angles(347, 347), foot2=angles(345, 125),
                elbow=1, head=-10, toe=leg - 80, toe2=110, **kw)


MOTIONS["outer_hip.knee_lift"] = motion(
    knee_plank(358, hold=300, move=900),
    knee_plank(33, hold=450, move=1200),
)


def full_plank(leg, **kw):
    return pose((-1.0, 21), 169.6, (-77, 2), angles(leg, leg), hand2=angles(352, 352), foot2=angles(349.6, 349.6),
                elbow=1, head=-10, toe=leg - 80, toe2=40, **kw)


MOTIONS["outer_hip.full_lift"] = motion(
    full_plank(353, hold=300, move=900),
    full_plank(25, hold=450, move=1200),
)

# --------------------------------------------------------------------------------------------- lower leg
MOTIONS["lower_leg.bent_knee"] = motion(
    pose((-7, 79), 80, (47, 120), (-2, 4), toe=0, elbow=-1, hold=200, move=800),
    pose((-0.5, 89.3), 80, (47, 120), (4.5, 14.3), toe=-60, elbow=-1, hold=500, move=1500),
    props=[("wall", 49)],
)
MOTIONS["lower_leg.tiptoe_hold"] = motion(
    pose((-2, 87), 90, (47, 124), (-2, 4), toe=0, elbow=-1, hold=200, move=1100),
    pose((4.5, 97.5), 90, (47, 124), (4.5, 14.5), toe=-60, elbow=-1, hold=2600, move=1100),
    props=[("wall", 49)],
)


def calf_wall(hip, near, far, toe, toe2, **kw):
    return pose(hip, 90, (47, 122), near, foot2=far, toe=toe, toe2=toe2, elbow=-1, **kw)


# Up on both, one foot away, slowly down on the other.
MOTIONS["lower_leg.two_up_one_down"] = motion(
    calf_wall((-2, 87), (-2, 4), (-2, 4), 0, 0, hold=300, move=800),
    calf_wall((4.5, 97.3), (4.5, 14.3), (4.5, 14.3), -60, -60, hold=200, move=500),
    calf_wall((4.5, 97.3), (4.5, 14.3), (-24, 36), -60, -100, hold=250, move=3400),
    calf_wall((-2, 87), (-2, 4), (-30, 28), 0, -100, hold=200, move=600),
    props=[("wall", 49)], loop="round",
)
MOTIONS["lower_leg.wall_sit_raise"] = motion(
    pose((-2, 52), 90, angles(268, 275), (40, 4), toe=0, elbow=-1, hold=300, move=800),
    pose((-2, 52), 90, angles(268, 275), (44.6, 13.5), toe=-52, elbow=-1, hold=500, move=1200),
    props=[("wall", -13)],
)
MOTIONS["lower_leg.single_bent_knee"] = motion(
    pose((-7, 79), 80, (47, 120), (-2, 4), foot2=angles(285, 185), toe=0, elbow=-1, hold=200, move=800),
    pose((-0.5, 89.3), 80, (47, 120), (4.5, 14.3), foot2=angles(285, 185), toe=-60, elbow=-1, hold=500, move=1600),
    props=[("wall", 49)],
)

# --------------------------------------------------------------------------------------------- glute kickback


# Face down, head right, forehead on the hands.
def prone(thigh, shin, **kw):
    return pose((0, 9), 0, angles(352, 168), angles(thigh, shin), foot2=angles(180, 180), head=-4, toe2=195, **kw)


MOTIONS["glute_kickback.prone_lift"] = motion(
    prone(180, 92, hold=250, move=800),
    prone(167, 80, hold=600, move=900),
)


# Hands and knees: the far knee stays under the hip.
def quadruped(thigh, shin, toe, **kw):
    return pose((0, 48), 10, (50, 2), angles(thigh, shin), foot2=angles(270, 180), elbow=-1, head=4, toe=toe,
                toe2=190, **kw)


MOTIONS["glute_kickback.kneeling"] = motion(
    quadruped(270, 180, 190, hold=250, move=900),
    quadruped(184, 96, None, hold=450, move=1100),
)
MOTIONS["glute_kickback.straight_leg"] = motion(
    quadruped(208, 208, 222, hold=250, move=900),
    quadruped(181, 181, 250, hold=450, move=1100),
)
MOTIONS["glute_kickback.plank_lift"] = motion(
    pose(**PUSH_TOP, hold=300, move=900),
    pose((-6.6, 39), 21.2, (44, 2), (-88.8, 27.5), foot2=TOES, elbow=-1, toe=-105, toe2=-60, hold=700, move=900),
)
MOTIONS["glute_kickback.raised_plank_lift"] = motion(
    pose((-4.8, 51.6), 5, (47, 2), (-87, 44.4), elbow=-1, toe=-35, hold=300, move=900),
    pose((-4.8, 51.6), 5, (47, 2), (-86.5, 64), foot2=(-87, 44.4), elbow=-1, toe=-100, toe2=-35, hold=700, move=900),
    props=[("bench", -108, -70, 0, 35)],
)

# --------------------------------------------------------------------------------------------- bench squat
CHAIR = ("bench", -60, -20, 0, 37)
MOTIONS["bench_squat.sit_stand"] = motion(
    pose((4, 87), 90, angles(280, 290), (6, 4), toe=0, elbow=-1, hold=300, move=1000),
    pose((-24, 50), 54, AHEAD, (6, 4), toe=0, elbow=-1, move=500),
    pose((-30, 46), 80, AHEAD, (6, 4), toe=0, elbow=-1, hold=350, move=500),
    props=[CHAIR],
)


def staggered(hip, torso, arm, **kw):
    return pose(hip, torso, arm, (-4, 4), foot2=(22, 4), toe=0, toe2=0, elbow=-1, **kw)


# Orange: the rear (working) leg.
MOTIONS["bench_squat.staggered"] = motion(
    staggered((3, 85), 90, angles(280, 290), hold=300, move=1100),
    staggered((-23, 50), 52, AHEAD, move=500),
    staggered((-29, 46), 76, AHEAD, hold=350, move=500),
    props=[CHAIR],
)


def kickstand(hip, torso, arm, **kw):
    return pose(hip, torso, arm, (4, 4), foot2=(16, 12), toe=0, toe2=-55, elbow=-1, **kw)


MOTIONS["bench_squat.kickstand"] = motion(
    kickstand((3, 87), 90, angles(280, 290), hold=300, move=1100),
    kickstand((-23, 50), 50, AHEAD, move=500),
    kickstand((-29, 46), 76, AHEAD, hold=350, move=500),
    props=[CHAIR],
)


def one_leg(hip, torso, arm, thigh, shin, **kw):
    return pose(hip, torso, arm, (4, 4), foot2=angles(thigh, shin), toe=0, elbow=-1, **kw)


MOTIONS["bench_squat.supported"] = motion(
    one_leg((3, 87), 90, (37, 106), 288, 278, hold=300, move=1400),
    one_leg((-24, 50), 58, (37, 106), 355, 338, move=700),
    one_leg((-29, 46), 76, (37, 106), 8, 345, hold=350, move=700),
    props=[CHAIR, ("pole", 40)],
)
MOTIONS["bench_squat.full"] = motion(
    one_leg((3, 87), 90, angles(290, 300), 290, 290, toe2=15, hold=300, move=1400),
    one_leg((-23, 50), 46, AHEAD, 2, 2, toe2=75, move=700),
    one_leg((-29, 46), 72, AHEAD, 8, 8, toe2=80, hold=350, move=700),
    props=[CHAIR],
)


# --------------------------------------------------------------------------------------------- ham curl
def lying(hip_y, near, far=None, toe=35, toe2=35, **kw):
    """Shoulders stay at (-50, 9) on the floor; the hips are as high as hip_y."""
    a = math.degrees(math.asin(max(0, hip_y - 9) / 50))
    hip = (-50 + 50 * math.cos(math.radians(a)), hip_y)
    return pose(hip, 180 + a, FLAT, near, foot2=far or near, toe=toe, toe2=toe2, head=-a, **kw)


MOTIONS["ham_curl.heel_bridge"] = motion(
    lying(9, (52, 5), hold=250, move=1300),
    lying(27.5, (52, 5), hold=2600, move=1300),
)
MOTIONS["ham_curl.walkout"] = motion(
    lying(29, (40, 5), hold=250, move=400),
    lying(29, (49, 15), (40, 5), move=400),
    lying(27, (57, 5), (40, 5), move=400),
    lying(27, (57, 5), (57, 15), move=400),
    lying(23, (57, 5), (73, 5), move=400),
    lying(20, (73, 5), (73, 5), hold=350, move=400),
)
MOTIONS["ham_curl.negative"] = motion(
    lying(31, (36, 6), hold=350, move=4000),
    lying(9, (83, 6), toe=60, toe2=60, hold=250, move=1000),
    lying(9, (36, 6), hold=200, move=700),
    props=[("slider_feet",)], loop="round",
)
MOTIONS["ham_curl.alternating"] = motion(
    lying(23, (73, 6), move=900),
    lying(25, (38, 6), (73, 6), hold=150, move=900),
    lying(23, (73, 6), move=900),
    lying(25, (73, 6), (38, 6), hold=150, move=900),
    props=[("slider_feet",)], loop="round",
)
MOTIONS["ham_curl.single_negative"] = motion(
    lying(30, (38, 6), hold=250, move=600),
    lying(30, (38, 6), (26, 50), toe2=110, hold=200, move=3200),
    lying(11, (81, 6), (28, 46), toe=60, toe2=110, hold=250, move=900),
    lying(9, (38, 6), hold=200, move=700),
    props=[("bench", 28, 94, 0, 1.5)], loop="round",
)
