"""Animations: the legs group."""
import math

from rig import angles, motion, pose

MOTIONS = {}


def add(name, *poses, **kw):
    MOTIONS[name] = motion(*poses, **kw)


def on_hips(x, y, z=0):
    """Hands resting on the hips, elbows out and back."""
    return dict(hand=(x + 1, y + 7, z + 12), hand2=(x + 1, y + 7, z - 12), elbow=-1, flare=65)


def feet(x, y=4, wide=13):
    return dict(foot=(x, y, wide), foot2=(x, y, -wide))


# --------------------------------------------------------------------------------------------- squat
# Both hands on a door frame, feet a little wider than the hips, knees following the toes.
def assisted(hip, torso, **kw):
    return pose(hip, torso, (39, 101, 4), hand2=(39, 101, -4), elbow=-1, flare=10, **feet(0), toe=0, toe2=0, splay=14, knee_flare=18, **kw)


add("squat.assisted",
    assisted((0, 86), 90, hold=350, move=1500),
    assisted((-29, 40), 72, head=10, hold=350, move=1100),
    props=[("pole", 43)], yaw=34)


# Slide down the wall until the thighs are level, then hold.
def sit(hip_y, **kw):
    return pose((-2, hip_y), 90, angles(268, 274, 6), foot=(40, 4, 11), foot2=(40, 4, -11), toe=0, toe2=0, elbow=-1, splay=8, **kw)


add("squat.wall_sit",
    sit(76, hold=300, move=1700),
    sit(45.5, hold=2600, move=900),
    sit(46, hold=600, move=1300),
    props=[("wall", -13)], yaw=34)

add("squat.full",
    pose((0, 86.5), 90, angles(268, 274, 6), elbow=-1, **feet(0), toe=0, toe2=0, splay=14, knee_flare=18, hold=350, move=750),
    pose((-13, 66), 71, angles(315, 326, 3), elbow=-1, **feet(0), toe=0, toe2=0, splay=14, knee_flare=20, head=10, move=750),
    pose((-29, 38), 55, angles(354, 2), elbow=-1, **feet(0), toe=0, toe2=0, splay=14, knee_flare=22, head=22, hold=300, move=1100),
    yaw=36)


# Long stride, back heel up: straight down until the back knee nearly touches.
def split(y, torso, **kw):
    return pose((-4, y), torso, foot=(36, 4, 10), foot2=(-46, 13, -10), toe=0, toe2=-68, **on_hips(-4, y), **kw)


add("squat.split",
    split(73, 89, hold=300, move=1400),
    split(46, 86, hold=300, move=1000),
    yaw=30)


# Laces of the back foot on a bench: a slight forward lean, straight down.
def bulgarian(x, y, torso, **kw):
    return pose((x, y), torso, foot=(26, 4, 10), foot2=(-55, 41.5, -10), toe=0, toe2=184, head=(90 - torso) * 0.6,
                **on_hips(x, y), **kw)


add("squat.bulgarian",
    bulgarian(-2, 78, 85, hold=300, move=1500),
    bulgarian(-14, 45, 74, hold=300, move=1000),
    props=[("bench", -76, -46, 0, 37)], yaw=30)


# One-leg squat holding a pole: the near leg works, the far leg goes straight out in front.
def a_pistol(hip, torso, free, toe2, **kw):
    return pose(hip, torso, (38, 100, 7), (0, 4, 6), hand2=(38, 100, -1), foot2=free, toe=0, toe2=toe2, elbow=-1,
                flare=12, splay=8, **kw)


add("squat.assisted_pistol",
    a_pistol((0, 86), 90, angles(294, 294, 4), 20, hold=350, move=900),
    a_pistol((-13, 60), 74, angles(335, 335, 7), 50, head=8, move=900),
    a_pistol((-24, 31), 67, angles(2, 2, 9), 82, head=12, hold=350, move=1200),
    props=[("pole", 42)], yaw=36)


# Shrimp: the far leg works; the near foot is held behind by the hand on the same side.
def shrimp(hip, torso, held, toe, free_arm, **kw):
    return pose(hip, torso, (held[0] + 1, held[1] + 2, held[2] + 2), held, hand2=free_arm, foot2=(0, 4, -5), toe=toe,
                toe2=0, elbow=-1, flare=8, **kw)


add("squat.shrimp",
    shrimp((0, 86), 89, (-15, 80, 9), 150, angles(312, 340), hold=350, move=900),
    shrimp((-12, 66), 72, (-21, 64, 9), 165, angles(342, 358), head=10, move=900),
    shrimp((-22, 45), 58, (-29, 43, 9), 170, angles(356, 6), head=22, hold=300, move=1100),
    yaw=30)


def pistol(hip, torso, arm, free, toe2, curve=0, **kw):
    return pose(hip, torso, arm, (0, 4, 6), foot2=free, toe=0, toe2=toe2, elbow=-1, flare=12, splay=8, knee_flare=14,
                knee_flare2=0, curve=curve, **kw)


add("squat.pistol",
    pistol((-1, 86), 89, angles(290, 300, 6), angles(296, 296, 4), 20, hold=350, move=900),
    pistol((-14, 60), 68, angles(335, 345, 2), angles(338, 338, 8), 50, head=10, move=900),
    pistol((-23, 26), 52, angles(354, 2), angles(7, 7, 10), 88, curve=-3, head=26, hold=350, move=1100),
    yaw=34)


# Facing us: the free leg (far) threads behind the standing leg and reaches out past it without touching.
def dragon(hip, lean, foot2, hands, toe2, flare2, **kw):
    (x, y, z), (hx, hy, hz) = hip, hands
    return pose(hip, 90, (x + hx, y + hy, hz), (8, 4, 0), hand2=(x - hx, y + hy, hz), foot2=foot2, tilt=lean,
                elbow=-1, elbow2=1, flare=0, knee=1, knee_flare=78, knee2=-1, knee_flare2=flare2, toe=-42, toe2=toe2, **kw)


add("squat.dragon",
    dragon((4, 84, 0), 6, (13, 18, -17), (62, 42, 22), 250, 40, hold=300, move=900),
    dragon((1, 63, -8), 20, (31, 17, -22), (62, 44, 30), 300, 20, nod=-8, move=900),
    dragon((-3, 38, -13), 32, (60, 13, -22), (60, 44, 42), 355, 10, nod=-18, hold=350, move=1200),
    view="front", yaw=18)


# --------------------------------------------------------------------------------------------- lunge
# The near foot never moves; the far foot steps back onto its toes.
def reverse(x, y, torso, back, toe2, **kw):
    return pose((x, y), torso, foot=(0, 4, 9), foot2=(*back, -9), toe=0, toe2=toe2, **on_hips(x, y), **kw)


add("lunge.reverse",
    reverse(0, 86.5, 90, (0, 4), 0, hold=300, move=380),
    reverse(-12, 80, 87, (-38, 23), -40, move=380),
    reverse(-25, 75, 86, (-76, 15), -68, move=700),
    reverse(-39, 47, 85, (-83, 13), -70, hold=300, move=1000),
    yaw=30)


# Walking forward, one stride of 90 for each leg. The front foot stays where it lands until it is the back foot and its
# heel has come up: the ball keeps its place, so the ankle then stands 7 further on.
def walk(x, y, near, far, toe, toe2, **kw):
    return pose((x, y), 88, foot=(*near, 9), foot2=(*far, -9), toe=toe, toe2=toe2, **on_hips(x, y), **kw)


add("lunge.walking",
    walk(0, 47, (40, 4), (-43, 13), 0, -70, hold=200, move=600),
    walk(26, 72, (40, 4), (-12, 17), 0, -62, move=350),
    walk(45, 84.5, (40, 4), (37, 24), 0, -30, move=350),
    walk(66, 76, (42, 8), (96, 15), -28, 4, move=550),
    walk(90, 47, (47, 13), (130, 4), -70, 0, hold=200, move=600),
    walk(116, 72, (78, 17), (130, 4), -62, 0, move=350),
    walk(135, 84.5, (127, 24), (130, 4), -30, 0, move=350),
    walk(156, 76, (186, 15), (132, 8), 4, -28, move=550),
    loop="round", travel=180, yaw=34)


# Facing us, hands together in front of the chest; the far foot stays, the near foot steps out.
def lateral(hip, near, lean, **kw):
    x, y, z = hip
    return pose(hip, 90, (x + 4, y + 30, z + 30), near, hand2=(x - 4, y + 30, z + 30), foot2=(-46, 4, 0), tilt=lean,
                elbow=1, elbow2=-1, flare=20, knee=1, knee2=-1, splay=12, **kw)


add("lunge.lateral",
    lateral((-33, 87, 0), (-20, 4, 0), 0, knee_flare=60, hold=300, move=380),
    lateral((-27, 82, -3), (9, 17, 0), 6, knee_flare=60, move=380),
    lateral((-8, 73, -8), (45, 4, 0), 12, knee_flare=60, move=800),
    lateral((17, 52, -22), (45, 4, 0), 28, knee_flare=72, knee_flare2=8, nod=-14, hold=350, move=1000),
    view="front", yaw=22)


# Wide stance: all the way down over one leg, the other straight with its toes up.
def cossack(x, y, z, lean, toe, toe2, flares, **kw):
    return pose((x, y, z), 90, (x + 4, y + 32, z + 34), (54, 4, 0), hand2=(x - 4, y + 32, z + 34), foot2=(-54, 4, 0),
                tilt=lean, elbow=1, elbow2=-1, flare=15, knee=1, knee2=-1, toe=toe, toe2=toe2, splay=0,
                knee_flare=flares[0], knee_flare2=flares[1], nod=-lean * 0.5, **kw)


add("lunge.cossack",
    cossack(-28, 29, -13, 25, 84, None, (0, 58), hold=350, move=1200),
    cossack(0, 58, -10, 20, None, None, (35, 35), move=1200),
    cossack(28, 29, -13, 25, None, 96, (58, 0), hold=350, move=1200),
    view="front", yaw=24)


# The body stays a straight line from knees to head; the knees go forward as the heels lift. The far hand holds a post.
def sissy(knee_up, lean, hand, **kw):
    """knee_up: the angle of the shin from the floor; lean: the angle from knee to head."""
    ankle = (4, 14.3)
    knee = (ankle[0] + 41 * math.cos(math.radians(knee_up)), ankle[1] + 41 * math.sin(math.radians(knee_up)))
    hip = (knee[0] + 42 * math.cos(math.radians(lean)), knee[1] + 42 * math.sin(math.radians(lean)))
    return pose((*hip, 34), lean, hand, (*ankle, 42), hand2=(20, 104, 4), foot2=(*ankle, 26), elbow=-1, flare=10,
                toe=-60, toe2=-60, **kw)


add("lunge.sissy",
    sissy(90, 90, angles(268, 274, 8), hold=350, move=800),
    sissy(68, 108, angles(268, 274, 8), head=-6, move=800),
    sissy(48, 124, angles(268, 274, 8), head=-18, hold=350, move=1100),
    props=[("pole", 24)], yaw=18)


# --------------------------------------------------------------------------------------------- calf
# The ball of the foot stays put; only the heel moves.
FLAT_HEEL, HIGH_HEEL = (-2, 4), (4.6, 15.2)


def stand(ankle, hip_y, toe, **kw):
    return pose((ankle[0], hip_y), 90, angles(268, 274, 7), ankle, toe=toe, elbow=-1, splay=4, **kw)


add("calf.two_leg",
    stand(FLAT_HEEL, 86.8, 0, hold=250, move=800),
    stand(HIGH_HEEL, 98, -60, hold=600, move=1300),
    yaw=-32)


# Balls of the feet on the edge of the step, heels dropping below it. A post to hold for balance.
def on_step(ankle, toe, **kw):
    return pose((ankle[0], ankle[1] + 82.8), 90, angles(268, 274, 7), ankle, hand2=(34, 116, -12), toe=toe, elbow=-1,
                splay=4, **kw)


add("calf.elevated",
    on_step((0.4, 15), 26, hold=450, move=900),
    on_step((4.8, 31.8), -56, hold=500, move=1500),
    props=[("bench", 7, 48, 0, 18), ("pole", 38)], yaw=-30)


def one_calf(ankle, hip_y, toe, **kw):
    return pose((ankle[0], hip_y), 90, (41, 122, 12), (*ankle, 4), hand2=angles(266, 278, 7), foot2=angles(266, 182),
                toe=toe, elbow=-1, splay=4, **kw)


add("calf.single",
    one_calf(FLAT_HEEL, 86.8, 0, hold=250, move=900),
    one_calf(HIGH_HEEL, 98, -60, hold=600, move=1400),
    props=[("wall", 44)], yaw=-30)


def one_on_step(ankle, toe, **kw):
    y = ankle[1] + 82.8
    return pose((ankle[0], y), 90, foot=(*ankle, 4), foot2=angles(264, 184), toe=toe, splay=4,
                **on_hips(ankle[0], y), **kw)


add("calf.single_elevated",
    one_on_step((0.4, 15), 26, hold=450, move=900),
    one_on_step((4.8, 31.8), -56, hold=600, move=1600),
    props=[("bench", 7, 48, 0, 18)], yaw=-42)


def hop(y, ankle_y, toe, **kw):
    return pose((3.5, y), 90, foot=(3.5, ankle_y, 8), foot2=(3.5, ankle_y, -8), toe=toe, toe2=toe, splay=4,
                **on_hips(3.5, y), **kw)


add("calf.pogo",
    hop(92.5, 12.5, -52, move=110),
    hop(97.5, 15.2, -62, move=140),
    hop(108, 26, -70, move=140),
    yaw=30)


# --------------------------------------------------------------------------------------------- step
# Forward step-up: whole foot on the step, lean over it, drive up, bring the other foot, and go back the same way.
def climb(hip, torso, near, far, arms, toe=0, toe2=0, **kw):
    return pose(hip, torso, foot=(*near, 9), foot2=(*far, -9), toe=toe, toe2=toe2, head=(90 - torso) * 0.6,
                **arms, **kw)


def step_up(arms, props, yaw):
    return motion(
        climb((0, 86.8), 90, (0, 4), (0, 4), arms[0], hold=300, move=450),
        climb((0, 85), 86, (13, 34), (0, 4), arms[1], toe=-8, move=450),
        climb((9, 82), 73, (29, 22), (0, 4), arms[2], hold=150, move=550),
        climb((21, 97), 77, (29, 22), (8, 16), arms[3], toe2=-48, move=550),
        climb((29, 104.8), 90, (29, 22), (29, 22), arms[4], hold=450, move=800),
        props=props, yaw=yaw,
    )


RAIL = dict(hand=(51, 115, 7), hand2=angles(264, 278, 6), elbow=-1, flare=10)
MOTIONS["step.supported_up"] = step_up([RAIL] * 5, [("bench", 18, 48, 0, 18), ("pole", 54)], 32)


def swing(near, far):
    return dict(hand=angles(near - 8, near + 8, 6), hand2=angles(far - 8, far + 8, 6), elbow=-1)


MOTIONS["step.up"] = step_up([swing(270, 270), swing(252, 292), swing(248, 300), swing(262, 284), swing(270, 270)],
                             [("bench", 18, 64, 0, 18)], 30)


# Step-down: the near leg stays on the edge and bends; the far heel reaches down in front.
def down(hip, torso, free, toe2, arms, **kw):
    return pose(hip, torso, foot=(24, 22, 9), foot2=(*free, -9), toe=0, toe2=toe2, head=(90 - torso) * 0.6,
                knee_flare=10, **arms, **kw)


HOLD = dict(hand=(53, 123, 7), hand2=angles(264, 278, 6), elbow=-1, flare=10)
add("step.supported_down",
    down((24, 104.8), 90, (42, 24), 0, HOLD, hold=350, move=1600),
    down((19, 95), 83, (45, 16), 16, HOLD, move=1500),
    down((11, 83), 75, (44, 6.5), 28, HOLD, hold=250, move=1200),
    props=[("bench", -18, 35, 0, 18), ("pole", 56)], yaw=30)

REACH = dict(hand=angles(352, 2), elbow=-1)
add("step.down",
    down((24, 104.8), 90, (42, 24), 0, REACH, hold=350, move=1600),
    down((18, 94), 80, (45, 16), 16, REACH, move=1500),
    down((8, 82), 68, (44, 6.5), 28, REACH, hold=250, move=1200),
    props=[("bench", -18, 35, 0, 18)], yaw=38)


# Facing us, stepping up sideways with the near foot.
def side_up(hip, near, far, lean=0, toe2=None, **kw):
    x, y = hip
    return pose((x, y, -lean * 0.4), 90, (x + 13, y + 7, 0), (*near, 0), hand2=(x - 13, y + 7, 0), foot2=(*far, 0),
                tilt=lean, nod=-lean * 0.6, elbow=1, elbow2=-1, flare=-10, knee=1, knee2=-1, toe2=toe2,
                splay=14, knee_flare=55, **kw)


add("step.lateral_up",
    side_up((-4, 86.8), (4, 4), (-12, 4), hold=300, move=450),
    side_up((-6, 85), (17, 33), (-12, 4), lean=4, move=450),
    side_up((5, 80), (31, 22), (-12, 4), lean=16, hold=150, move=600),
    side_up((21, 97), (31, 22), (3, 18), lean=12, toe2=262, move=550),
    side_up((24, 104.8), (31, 22), (17, 22), hold=450, move=800),
    props=[("bench", 10, 60, 0, 18)], view="front", yaw=26)


# The far foot stays at the edge of the step; the near heel goes down beside it. Hips level.
def side_down(hip, near, lean, **kw):
    x, y = hip
    return pose((x, y, -lean * 0.45), 90, (x + 14, y + 6, 0), near, hand2=(x - 14, y + 6, 0), foot2=(3, 22, 0),
                tilt=lean, nod=-lean * 0.6, elbow=1, elbow2=-1, knee=1, knee2=-1, splay=14,
                knee_flare=10, knee_flare2=72, **kw)


add("step.lateral_down",
    side_down((8, 104.8), (22, 23, 3), 0, hold=350, move=1600),
    side_down((11, 95), (28, 15, 5), 10, move=1500),
    side_down((12, 84), (29, 6.5, 8), 22, hold=250, move=1200),
    props=[("bench", -46, 13, 0, 18)], view="front", yaw=30)


# --------------------------------------------------------------------------------------------- inner thigh
# Lying with the knees bent, seen from the feet end: the knees press in on a cushion.
def squeeze(out, **kw):
    return pose((0, 10), 180, (6, 3, 25), (38, 4, 11), hand2=(6, 3, -25), foot2=(38, 4, -11), toe=0, toe2=0,
                splay=0, knee_flare=out, elbow=1, **kw)


# The cushion is a flat pad between the knees, built from short thick lines side by side.
CUSHION = [("band", x / 2, 35, x / 2, 49) for x in range(40, 65, 3)]
add("inner_thigh.squeeze",
    squeeze(2, hold=500, move=900),
    squeeze(-3, hold=2600, move=900),
    props=CUSHION, yaw=60)


# Lying on the near side, facing us: the straight bottom leg lifts; the top foot stands in front.
def side_lying(ankle, toe, **kw):
    return pose((0, 17), 171, (-103, 4, 2), ankle, hand2=(-31, 4, 23), foot2=(33, 5, 27), twist=-90, hip_twist=-90,
                elbow=1, flare=90, elbow2=1, flare2=40, knee=1, knee_flare=0, knee2=1, knee_flare2=55, toe=toe,
                toe2=10, splay=0, head=11, **kw)


add("inner_thigh.side_lift",
    side_lying((82, 7, 0), 0, hold=300, move=900),
    side_lying((80, 27, 0), 6, hold=700, move=1300),
    yaw=20)


# Side plank on the forearm with the top knee on a bench. The elbow stays at ELBOW.
ELBOW, KNEE = (-52.0, 4.0), (42.0, 43.0)


def plank_at(hip_y):
    """Hip x and torso angle that keep the elbow on the floor and the knee on the bench."""
    x, t = 0.0, 172.0

    def err(x, t):
        r = math.radians(t)
        front = (math.sin(r), -math.cos(r))
        neck = (x + 50 * math.cos(r), hip_y + 50 * math.sin(r))
        shoulder = (neck[0] - 15.5 * front[0], neck[1] - 15.5 * front[1])
        socket = (x + 8 * front[0], hip_y + 8 * front[1])
        return math.dist(shoulder, ELBOW) - 28, math.dist(socket, KNEE) - 41.6

    for _ in range(60):
        e, a, b = err(x, t), err(x + 0.01, t), err(x, t + 0.01)
        j = [[(a[0] - e[0]) / 0.01, (b[0] - e[0]) / 0.01], [(a[1] - e[1]) / 0.01, (b[1] - e[1]) / 0.01]]
        det = j[0][0] * j[1][1] - j[0][1] * j[1][0]
        x -= max(-3, min(3, (e[0] * j[1][1] - j[0][1] * e[1]) / det))
        t -= max(-3, min(3, (j[0][0] * e[1] - e[0] * j[1][0]) / det))
    return x, t


def copenhagen(hip_y, bottom, toe, **kw):
    x, torso = plank_at(hip_y)
    top = math.degrees(math.atan2(KNEE[1] - (hip_y + 8), KNEE[0] - x))
    return pose((x, hip_y), torso, (ELBOW[0], 2, 27), bottom, hand2=(x + 7, hip_y + 12, 4),
                foot2=angles(top, 0), twist=-90, hip_twist=-90, elbow=1, flare=-90, elbow2=-1, flare2=10, knee=1,
                knee_flare=20, toe=toe, toe2=350, splay=0, head=4, **kw)


BENCH = [("bench", 34, 92, 29, 37), ("bench", 37, 43, 0, 29), ("bench", 83, 89, 0, 29)]
add("inner_thigh.assisted",
    copenhagen(25, (52, 5, 24), 0, hold=350, move=1500),
    copenhagen(40, (52, 5, 24), 0, hold=2600, move=1500),
    props=BENCH, yaw=20)
add("inner_thigh.short",
    copenhagen(23, (50, 6, 6), 340, hold=300, move=1500),
    copenhagen(40.5, (60, 17, 0), 340, hold=2600, move=1500),
    props=BENCH, yaw=20)
add("inner_thigh.short_raise",
    copenhagen(40.5, (60, 17, 0), 340, hold=400, move=2000),
    copenhagen(20, (48, 6, 4), 340, hold=300, move=2000),
    props=BENCH, yaw=28)


# --------------------------------------------------------------------------------------------- lower leg
# Hands on a wall, knees softly bent all the way.
def bent(ankle, hip, toe, **kw):
    return pose(hip, 82, (42, 116, 14), ankle, hand2=(42, 116, -14), toe=toe, elbow=-1, flare=25, splay=4,
                head=4, **kw)


add("lower_leg.bent_knee",
    bent(FLAT_HEEL, (-9, 79), 0, hold=300, move=900),
    bent(HIGH_HEEL, (-2.4, 90.2), -60, hold=600, move=1400),
    props=[("wall", 44)], yaw=-26)


def tip(ankle, hip_y, toe, **kw):
    return pose((ankle[0], hip_y), 90, (43, 128, 14), ankle, hand2=angles(268, 276, 7), toe=toe, elbow=-1, flare=35,
                splay=4, **kw)


add("lower_leg.tiptoe_hold",
    tip(FLAT_HEEL, 86.8, 0, hold=300, move=1000),
    tip(HIGH_HEEL, 98, -60, hold=2600, move=300),
    tip((4.5, 14.8), 97.6, -59, hold=900, move=1200),
    props=[("wall", 45)], yaw=-38)


# Up on both, lift the far foot, lower slowly on the near one, put the far foot back.
def two_one(ankle, hip_y, toe, far, toe2, **kw):
    return pose((ankle[0], hip_y), 90, (41, 122, 12), (*ankle, 6), hand2=(41, 122, -12), foot2=far, toe=toe,
                toe2=toe2, elbow=-1, splay=4, **kw)


add("lower_leg.two_up_one_down",
    two_one(FLAT_HEEL, 86.8, 0, (-2, 4, -6), 0, hold=300, move=800),
    two_one(HIGH_HEEL, 98, -60, (4.6, 15.2, -6), -60, hold=250, move=450),
    two_one(HIGH_HEEL, 98, -60, (-20, 30, -8), -100, hold=350, move=3200),
    two_one(FLAT_HEEL, 86.8, 0, (-24, 24, -8), -100, hold=250, move=500),
    props=[("wall", 44)], yaw=-32, loop="round")


def chair(ankle, toe, **kw):
    return pose((-2, 62), 90, angles(268, 274, 9), (*ankle, 10), foot2=(*ankle, -10), toe=toe, toe2=toe, elbow=-1, splay=6, **kw)


add("lower_leg.wall_sit_raise",
    chair((31, 4), 0, hold=300, move=900),
    chair((37.6, 15.2), -60, hold=600, move=1300),
    props=[("wall", -13)], yaw=44)


def one_bent(ankle, hip, toe, **kw):
    return pose(hip, 81, (42, 114, 14), (*ankle, 5), hand2=(42, 114, -14), foot2=angles(285, 190), toe=toe, elbow=-1,
                flare=25, splay=4, head=4, **kw)


add("lower_leg.single_bent_knee",
    one_bent(FLAT_HEEL, (-11, 77), 0, hold=300, move=900),
    one_bent(HIGH_HEEL, (-4.4, 88.2), -60, hold=600, move=1600),
    props=[("wall", 44)], yaw=-40)


# --------------------------------------------------------------------------------------------- bench squat
SEAT = ("bench", -62, -22, 0, 43)


def bench_path(near, fars, toes, arms, yaw=30, props=()):
    """Stand, hips back, sit tall, lean in, lift off. fars and toes: the far leg in each of the five."""
    spots = [  # hip, torso, head, hold, move
        ((0, 86), 90, 0, 350, 800),       # standing
        ((-18, 67), 62, 16, 0, 800),      # hips back and down
        ((-29, 52), 80, 6, 450, 450),     # sitting
        ((-29, 52), 56, 20, 0, 400),      # lean forward
        ((-19, 61), 55, 20, 0, 800),      # seat leaves the bench
    ]
    out = [pose(hip, torso, foot=near, foot2=fars[i], toe=0, toe2=toes[i], head=head, hold=hold, move=move,
                knee_flare=14, **arms[i]) for i, (hip, torso, head, hold, move) in enumerate(spots)]
    return motion(*out, props=[SEAT, *props], loop="round", yaw=yaw)


def reach_arms(*at):
    return [dict(hand=angles(a, a + 6, 2), elbow=-1) for a in at]


FORWARD = (272, 352, 345, 355, 355)
MOTIONS["bench_squat.sit_stand"] = bench_path((5, 4, 10), [(5, 4, -10)] * 5, [0] * 5, reach_arms(*FORWARD))
MOTIONS["bench_squat.staggered"] = bench_path((-1, 4, 10), [(21, 4, -10)] * 5, [0] * 5, reach_arms(*FORWARD), yaw=38)
MOTIONS["bench_squat.kickstand"] = bench_path((8, 4, 7), [(-2, 12, -16)] * 5, [-55] * 5, reach_arms(*FORWARD), yaw=46)

GRIP = dict(hand=(31, 96, 9), hand2=(31, 96, -1), elbow=-1, flare=12)
MOTIONS["bench_squat.supported"] = bench_path(
    (5, 4, 6), [angles(296, 290, 3), angles(332, 328, 8), angles(342, 336, 9), angles(345, 340, 9), angles(340, 334, 9)],
    [0, 30, 45, 50, 50], [GRIP] * 5, yaw=34, props=[("pole", 35)])
MOTIONS["bench_squat.full"] = bench_path(
    (5, 4, 6), [angles(298, 294, 3), angles(348, 348, 9), angles(2, 2, 9), angles(2, 2, 9), angles(2, 2, 9)],
    [15, 70, 80, 80, 80], reach_arms(300, 355, 350, 358, 358), yaw=34)


# --------------------------------------------------------------------------------------------- balance
# Feet in one line, the front heel against the back toes.
def tandem(x, torso, near, **kw):
    return pose((x, 85.5), torso, angles(266, 278, 9), near, foot2=(-9, 4, 0), toe=0, toe2=0, elbow=-1, splay=0, **kw)


add("balance.tandem_stance",
    tandem(-7, 90, (-6, 4, 14), hold=300, move=500),
    tandem(-4, 89, (2, 15, 7), move=500),
    tandem(-1, 90, (8, 4, 0), hold=2600, move=900),
    tandem(-0.3, 89.2, (8, 4, 0), hold=200, move=900),
    props=[("wall", 44)], yaw=36)


def one_leg(y, torso, free, arms, toe=None, stand=4, **kw):
    return pose((0, y), torso, foot=free, foot2=(0, stand, -5), toe=toe, toe2=0, splay=6, **arms, **kw)


TOUCH = dict(hand=(45, 118, 14), hand2=angles(264, 278, 9), elbow=-1, flare=20)
add("balance.wall_stance",
    one_leg(86, 90, (0, 4, 8), TOUCH, toe=0, hold=300, move=900),
    one_leg(85.5, 90, angles(266, 208), TOUCH, hold=2600, move=900),
    one_leg(85.5, 89.3, angles(266, 209), TOUCH, hold=200, move=900),
    props=[("wall", 47)], yaw=36)


def free_arms(near, far, out):
    return dict(hand=angles(near - 6, near + 6, out), hand2=angles(far - 6, far + 6, out), elbow=-1)


add("balance.single_stance",
    one_leg(86, 90, (0, 4, 8), free_arms(270, 270, 9), toe=0, hold=300, move=900),
    one_leg(85.5, 90, angles(318, 260), free_arms(275, 272, 20), hold=2600, move=1100),
    one_leg(85.5, 88.8, angles(319, 262), free_arms(280, 267, 24), hold=200, move=1100),
    props=[("wall", 58)], yaw=40)

add("balance.soft_surface",
    one_leg(92, 90, (0, 10, 8), free_arms(270, 270, 12), toe=0, stand=10, hold=300, move=900),
    one_leg(90.5, 91, angles(284, 236), free_arms(292, 254, 42), stand=10, hold=900, move=800),
    one_leg(90.5, 87.5, angles(281, 232), free_arms(268, 276, 50), stand=10, hold=900, move=800),
    one_leg(90.5, 89.5, angles(283, 235), free_arms(284, 262, 45), stand=10, hold=700, move=800),
    props=[("bench", -15, 22, 0, 6), ("wall", 58)], yaw=44)


# Standing on the far leg, the near toe taps in front, to the side and behind.
def clock(x, torso, foot, **kw):
    return pose((x, 82), torso, foot=foot, foot2=(0, 4, -5), toe=-55, toe2=0, splay=6, **on_hips(x, 82), **kw)


HOME = (2, 14, 9)
add("balance.clock_reach",
    clock(0, 90, HOME, hold=200, move=700),
    clock(-1, 93, (42, 11.5, 9), hold=300, move=700),
    clock(0, 90, HOME, move=700),
    clock(0, 90, (2, 11.5, 48), hold=300, move=700),
    clock(0, 90, HOME, move=700),
    clock(1, 82, (-44, 11.5, 9), hold=300, move=700),
    loop="round", props=[("wall", 58)], yaw=28)


def turn(look, **kw):
    return pose((0, 86), 90, (14, 93, 0), (13, 26, -8), hand2=(-14, 93, 0), foot2=(-4, 4, 0), look=look, elbow=1,
                elbow2=-1, knee=1, knee_flare=55, knee2=-1, toe=-65, splay=12, **kw)


add("balance.head_turn",
    turn(0, hold=500, move=1100),
    turn(68, hold=600, move=1100),
    turn(0, hold=200, move=1100),
    turn(-68, hold=600, move=1100),
    loop="round", view="front", props=[("wall", 52)], yaw=9)
