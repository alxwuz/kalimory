"""Pushing chains: push, vpush, dip, handstand, planche, rings, triceps, one_arm_push, burpee."""
from rig import angles, motion, pose, polar

LEG = 83.0


def plank(th, hand, ankle=(0, 9), toe=-65, **kw):
    """Straight from head to heels on the toes, the body at th degrees; elbows point back."""
    kw.setdefault("elbow", -1)
    return pose(polar(ankle, th, LEG), th, hand, ankle, toe=toe, **kw)


def knees(th, hand, **kw):
    """Straight from head to knees, knees at (0, 7), shins lying back."""
    kw.setdefault("elbow", -1)
    return pose(polar((0, 7), th, 42), th, hand, angles(th + 180, 171), toe=195, **kw)


def on_back(neck_hip, torso):
    """The free arm folded with the hand resting on the lower back."""
    return angles(torso + 140, torso + 222)


def free_back(th, hand, ankle=(0, 9), far=None, **kw):
    """A plank on one hand, the other on the back, feet apart."""
    hip = polar(ankle, th, LEG)
    far = far or polar(hip, th + 176, LEG)
    return pose(hip, th, hand, ankle, hand2=on_back(hip, th), foot2=far, elbow=-1, elbow2=1,
                toe=-65, toe2=-70, **kw)


def legs(hip, angle, length=85.9):
    """An ankle for a straight leg pointing at angle (a touch far, so it stays straight between poses)."""
    return polar(hip, angle, length)


def inverted(hip, torso, hand, leg, far=None, **kw):
    """Upside down with straight legs pointing at `leg` (and `far` for the other one)."""
    far = leg if far is None else far
    kw.setdefault("elbow", -1)
    return pose(hip, torso, hand, legs(hip, leg), foot2=legs(hip, far), toe=leg, toe2=far, **kw)


# ---------------------------------------------------------------- push
def above(shift, hands=48, hand_x=36, **kw):
    """A push-up seen from above, head to the right: the body pivots about the feet by `shift` degrees, so
    the chest travels towards one hand (the near one at the bottom of the picture when negative)."""
    return pose(polar((-83, 0), shift, LEG), shift, (hand_x, -hands), angles(180 + shift, 180 + shift),
                hand2=(hand_x, hands), foot2=angles(180 + shift, 180 + shift), elbow=-1, elbow2=1, knee=1,
                knee2=-1, toe=180 + shift, toe2=180 + shift, **kw)


def wall_push(th, **kw):
    return plank(th, (95, 126), ankle=(0, 4), toe=0, **kw)


PUSH = {
    "push.wall": motion(
        wall_push(72.36, hold=300, move=1100),
        wall_push(58, hold=250, move=900),
        props=[("wall", 98)],
    ),
    "push.incline": motion(
        plank(41.37, (100, 42), hold=300, move=1000),
        plank(20.5, (100, 42), hold=250),
        props=[("bench", 95, 134, 0, 40)],
    ),
    "push.knee": motion(
        knees(32.8, (80, 2), hold=300, move=1000),
        knees(8, (80, 2), hold=250),
    ),
    "push.full": motion(
        plank(21.11, (125, 2), hold=300, move=1000),
        plank(4, (125, 2), hold=250),
    ),
    # Hands together under the breastbone: further back than in a push-up, elbows along the ribs.
    "push.diamond": motion(
        plank(20.0, (108, 2), hold=300, move=1100),
        plank(6, (108, 2), hold=350),
    ),
    "push.decline": motion(
        plank(3.4, (134, 2), ankle=(0, 49), toe=-42, hold=300, move=1100),
        plank(-11.5, (134, 2), ankle=(0, 49), toe=-42, head=8, hold=250),
        props=[("bench", -30, 14, 0, 40)],
    ),
    # Seen from above on a mat: up in the middle, then down to one side with the other arm long.
    "push.archer": motion(
        above(0, hold=300, move=1200),
        above(-8.5, hold=450, move=1200),
        above(0, hold=150, move=1200),
        above(8.5, hold=450, move=1200),
        view="front", loop="round", floor=False, props=[("bench", -108, 82, -68, 68)],
    ),
    # Shoulders travel well past the hands (rolling forward on the toes) before lowering.
    "push.pseudo_planche": motion(
        plank(19.86, (108, 2), hold=200, move=800),
        plank(17, (108, 2), ankle=(9.9, 10.3), toe=-105, curve=3, hold=400, move=1200),
        plank(4.5, (108, 2), ankle=(9.9, 10.3), toe=-105, hold=300),
    ),
    "push.one_arm": motion(
        free_back(21.1, (122, 2), hold=400, move=1500),
        free_back(6, (122, 2), hold=300, move=1000),
    ),
}


# ---------------------------------------------------------------- vertical push
def pike(leg, torso, hand, ankle=(0, 9), toe=-42, **kw):
    """Hips high: straight legs at `leg` degrees from the ankle, torso angle pointing down to the hands."""
    kw.setdefault("elbow", -1)
    kw.setdefault("head", 8)
    return pose(polar(ankle, leg, LEG), torso, hand, ankle, toe=toe, **kw)


def wall_stand(hand_x, hip, torso, ankle, toe=125, **kw):
    kw.setdefault("elbow", -1)
    kw.setdefault("head", 12)
    return pose(hip, torso, (hand_x, 2), ankle, toe=toe, **kw)


VPUSH = {
    "vpush.pike_hold": motion(
        pike(35, -4.05, (108, 2), ankle=(-30, 9), head=12, hold=200, move=1500),
        pike(62, -50, (108, 2), hold=2600),
    ),
    "vpush.bench_pike": motion(
        pike(74, -27, (118, 42), hold=300, move=1300),
        pike(57, -23, (118, 42), head=0, hold=300),
        props=[("bench", 114, 150, 0, 40)],
    ),
    "vpush.pike": motion(
        pike(74.92, -56.7, (80, 2), hold=300, move=1300),
        pose((58.6, 68.3), -50, (80, 2), (0, 9), elbow=-1, toe=-42, head=0, hold=300),
    ),
    # Feet up: hips stacked over the hands, then the head lands in front of them.
    "vpush.elevated_pike": motion(
        pose((61, 106.5), -82, (68, 2), (0, 49), elbow=-1, head=8, toe=-45, hold=300, move=1500),
        pose((76, 82), -80, (68, 2), (0, 49), elbow=-1, head=0, toe=-45, hold=300, move=1000),
        props=[("bench", -30, 13, 0, 40)],
    ),
    # Chest to the wall: from a lean with the feet part way up, walk in to the vertical line.
    "vpush.wall_hold": motion(
        wall_stand(78, (47.4, 95.3), -50, (-6, 158), toe=180, hold=300, move=2000),
        wall_stand(0, (0, 107), -90, (-6, 189.8), hold=2600, move=2000),
        props=[("wall", -18)],
    ),
    # Down slowly to the head, then walk out of it and go back up.
    "vpush.wall_negative": motion(
        wall_stand(0, (0, 107), -90, (-6, 189.8), hold=500, move=3800),
        wall_stand(0, (4, 81), -80, (-9, 162.8), head=0, hold=500, move=1100),
        wall_stand(78, (47.4, 95.3), -50, (-6, 158), toe=180, hold=300, move=1500),
        loop="round", props=[("wall", -19)],
    ),
    # Heels on the wall, head travelling towards it.
    "vpush.wall_hspu": motion(
        wall_stand(0, (0, 107), -90, (26, 186), toe=95, hold=400, move=1600),
        wall_stand(0, (8, 81), -80, (26, 162), toe=95, head=0, hold=300, move=1000),
        props=[("wall", 33)],
    ),
    "vpush.freestanding_hspu": motion(
        inverted((0, 107), -90, (0, 2), 90, head=12, hold=800, move=1600),
        inverted((0, 82), -79, (0, 2), 93, head=0, hold=300, move=1100),
        inverted((-3, 107), -87, (0, 2), 86, head=14, hold=300, move=600),
        loop="round",
    ),
}


# ---------------------------------------------------------------- dips
def dip_top(leg=274, **kw):
    hip = (-5.7, 117.8)
    return pose(hip, 80, (0, 112), legs(hip, leg, 83), elbow=-1, toe=leg + 45, **kw)


def dip_bottom(**kw):
    hip = (1.5, 89.5)
    return pose(hip, 65, (0, 112), legs(hip, 265, 83), elbow=-1, toe=310, head=8, **kw)


def support(hanging=False):
    """Straight arms, shoulders down; the legs hang, then come slightly in front."""
    return pose((0, 117), 90, (0, 112), (2, 34.1) if hanging else (12, 35), elbow=-1,
                toe=-40 if hanging else -20, hold=300 if hanging else 2600, move=900)


DIP = {
    "dip.bench": motion(
        pose((10, 47.3), 97, (2, 42), (62, 4), elbow=-1, toe=0, hold=300, move=1100),
        pose((17, 19), 90, (2, 42), (62, 4), elbow=-1, toe=0, hold=250),
        props=[("bench", -34, 6, 0, 40)],
    ),
    "dip.support": motion(
        support(hanging=True),
        support(),
        props=[("parallel", 0, 112)],
    ),
    "dip.negative": motion(
        dip_top(hold=500, move=3800),
        dip_bottom(hold=300, move=600),
        pose((-2, 82), 80, (0, 112), (2, 4), elbow=-1, toe=0, hold=300, move=900),
        loop="round", props=[("parallel", 0, 112)],
    ),
    "dip.full": motion(
        dip_top(hold=350, move=1100),
        dip_bottom(hold=250, move=850),
        props=[("parallel", 0, 112)],
    ),
}


# ---------------------------------------------------------------- handstands
def one_arm_stand(neck, torso, free, left, right, **kw):
    """Facing us, standing on the hand at the left of the picture."""
    hip = polar(neck, torso + 180, 50)
    return pose(hip, torso, (-12, 2), angles(left, left), hand2=angles(*free), foot2=angles(right, right),
                elbow=1, elbow2=1, knee=1, knee2=-1, toe=left, toe2=right, **kw)


def press(hip, torso, leg, far, **kw):
    return inverted(hip, torso, (0, 2), leg, far, **kw)


HANDSTAND = {
    # Feet still down with the knees on the arms, then lean until they float.
    "handstand.crow": motion(
        pose((-39, 40), 10, (0, 2), angles(0, 229), elbow=-1, toe=-60, head=20, hold=300, move=1500),
        pose((-31, 64), -20, (0, 2), angles(-33, 172), elbow=-1, toe=200, head=35, hold=2600, move=1200),
    ),
    "handstand.wall_walk": motion(
        plank(21.11, (119, 2), ankle=(-6, 9), toe=-100, hold=400, move=900),
        pose((69, 77.8), -25, (108, 2), (-6, 112), elbow=-1, toe=215, head=10, move=900),
        pose((47.4, 95.3), -50, (78, 2), (-6, 158), elbow=-1, toe=180, head=10, move=1100),
        pose((3, 106.9), -86, (7, 2), (-6, 188.6), elbow=-1, toe=125, head=12, hold=600, move=900),
        props=[("wall", -20)],
    ),
    "handstand.kick_up": motion(
        pose((-40, 71.9), -18, (0, 2), (-94, 9), foot2=(-44, 9), elbow=-1, toe=-60, head=20, hold=400, move=600),
        pose((-6, 106.8), -86, (0, 2), legs((-6, 106.8), 75, 83), foot2=angles(205, 222), elbow=-1, toe=75,
             toe2=222, head=20, move=500),
        inverted((0, 107), -90, (0, 2), 90, head=14, hold=800, move=900),
    ),
    "handstand.freestanding": motion(
        inverted((-3, 106.9), -87, (0, 2), 80, 125, head=16, hold=200, move=1300),
        inverted((0, 107), -90, (0, 2), 90, head=12, hold=2600, move=1300),
    ),
    # Fold, lean the shoulders forward, then the straddled legs float up (the far one drawn a little apart).
    "handstand.press": motion(
        pose((-27, 91), -44.5, (0, 2), (-35, 9), elbow=-1, toe=-35, head=18, hold=300, move=1100),
        press((-6, 102), -68, 235, 232, head=20, move=700),
        press((2, 105.5), -81, 205, 196, head=20, move=700),
        press((6, 106), -87, 172, 158, head=20, move=700),
        press((3, 107), -90, 132, 120, head=18, move=800),
        press((0, 107), -90, 90, 90, head=14, hold=600, move=1200),
    ),
    # Facing us: both hands first, then the weight shifts over one, legs wide and the other arm out.
    "handstand.one_arm": motion(
        one_arm_stand((3, 57), -90, (270, 270), 108, 72, hold=300, move=1600),
        one_arm_stand((2.1, 60.6), -76, (-12, -12), 138, 42, hold=2600, move=1600),
        view="front",
    ),
}


# ---------------------------------------------------------------- planche
def hold_on_hands(shoulder, torso, thigh, shin, toe, far=None, **kw):
    """Straight arms on hands at the origin with the legs by their two bones."""
    hip = polar(shoulder, torso + 180, 50)
    second = angles(*far) if far else None
    kw.setdefault("elbow", -1)
    kw.setdefault("head", 18)
    return pose(hip, torso, (0, 2), angles(thigh, shin), foot2=second, toe=toe,
                toe2=far[1] if far else None, **kw)


def tuck_in(**kw):
    """The way into a planche: hands down, feet still on the floor."""
    return hold_on_hands((4.06, 56.9), 29, -5, 213, -30, **kw)


PLANCHE = {
    "planche.lean": motion(
        plank(20.7, (112, 2), hold=300, move=1500),
        plank(18.13, (112, 2), ankle=(9.9, 10.3), toe=-105, curve=4, head=8, hold=2600, move=1500),
    ),
    "planche.tuck": motion(
        tuck_in(hold=300, move=1500),
        hold_on_hands((14.1, 55.35), -10, -40, 200, 200, curve=10, hold=2600, move=1200),
    ),
    "planche.adv_tuck": motion(
        hold_on_hands((13.2, 55.7), -8, -42, 200, 200, curve=10, hold=300, move=1500),
        hold_on_hands((17, 54.5), 0, -58, 165, 165, hold=2600, move=1200),
    ),
    "planche.straddle": motion(
        hold_on_hands((17, 54.5), 0, -58, 165, 165, far=(-58, 165), hold=300, move=1500),
        hold_on_hands((22.15, 52.35), -2, 189, 189, 189, far=(167, 167), hold=2600, move=1500),
    ),
    "planche.full": motion(
        hold_on_hands((20.1, 53.2), 0, -58, 165, 165, hold=300, move=1500),
        hold_on_hands((28, 49.5), -1, 179, 179, 179, hold=2600, move=1500),
    ),
}


# ---------------------------------------------------------------- rings
def ring_dip(hip, torso, thigh, shin, **kw):
    return pose(hip, torso, (0, 112), angles(thigh, shin), elbow=-1, toe=shin, **kw)


RINGS = {
    "rings.ring_push": motion(
        plank(30.69, (116, 22), hold=350, move=1100),
        plank(11.5, (119, 22), hold=300, move=900),
        props=[("rings", 117, 190)],
    ),
    "rings.support": motion(
        support(hanging=True),
        support(),
        props=[("rings", 0, 225)],
    ),
    "rings.false_grip": motion(
        pose((0, 87), 90, (3, 192), (0, 4), elbow=-1, toe=0, hold=300, move=1200),
        pose((2, 87), 93, (3, 192), angles(278, 232), elbow=-1, toe=232, hold=2600, move=1200),
        props=[("rings", 3, 250)],
    ),
    "rings.dip": motion(
        ring_dip((-4, 117.8), 83, 275, 235, hold=350, move=1200),
        ring_dip((2, 89.5), 65, 272, 205, head=8, hold=250, move=900),
        props=[("rings", 0, 225)],
    ),
    # Hang, pull the rings to the ribs, roll the chest over them, press out.
    "rings.muscle_up": motion(
        pose((0, 85), 90, (0, 190), angles(285, 245), elbow=-1, toe=245, hold=400, move=800),
        pose((5, 150), 104, (0, 190), angles(298, 262), elbow=-1, toe=262, move=450),
        pose((-19, 165), 46, (0, 190), angles(300, 262), elbow=-1, toe=262, head=10, hold=150, move=800),
        pose((-4, 195), 85, (0, 190), angles(277, 268), elbow=-1, toe=268, hold=600, move=1200),
        props=[("rings", 0, 262)], floor=False,
    ),
}


# ---------------------------------------------------------------- triceps
def wall_ext(th, **kw):
    return plank(th, (79, 154), ankle=(0, 4), toe=0, **kw)


TRICEPS = {
    "triceps.wall_extension": motion(
        wall_ext(68, hold=350, move=900),
        wall_ext(78, hold=350, move=1200),
        props=[("wall", 82)],
    ),
    "triceps.incline_extension": motion(
        plank(41.7, (130, 52), hold=350, move=1300),
        plank(24.5, (130, 52), head=-8, hold=300, move=900),
        props=[("bench", 124, 164, 0, 50)],
    ),
    "triceps.close_knee": motion(
        knees(32.2, (68, 2), hold=300, move=1100),
        knees(9, (68, 2), hold=300),
    ),
    "triceps.kneeling_sphinx": motion(
        knees(14.5, (102, 2), head=10, hold=350, move=1000),
        knees(29.5, (102, 2), hold=350, move=1300),
    ),
    "triceps.sphinx": motion(
        plank(9.2, (148, 2), head=8, hold=350, move=1000),
        plank(19, (148, 2), hold=350, move=1300),
    ),
}


# ---------------------------------------------------------------- towards one arm
def both_hands(th, **kw):
    hip = polar((0, 9), th, LEG)
    return pose(hip, th, (122, 2), (0, 9), hand2=(121, 2), foot2=polar(hip, th + 176, LEG),
                elbow=-1, toe=-65, toe2=-70, **kw)


ONE_ARM_PUSH = {
    # Near hand under the chest, far hand a forearm ahead.
    "one_arm_push.staggered_knee": motion(
        knees(30.7, (71, 2), hand2=(97, 2), hold=300, move=1100),
        knees(10, (71, 2), hand2=(97, 2), hold=300),
    ),
    "one_arm_push.staggered": motion(
        plank(20.4, (114, 2), hand2=(142, 2), hold=300, move=1100),
        plank(5.5, (114, 2), hand2=(142, 2), hold=300),
    ),
    # Seen from above, hands on the edge of the bench: the chest goes towards one hand, the other arm
    # stays nearly straight.
    "one_arm_push.incline_archer": motion(
        above(0, 46, 37, hold=300, move=1100),
        above(-8.5, 46, 37, hold=450, move=900),
        above(0, 46, 37, hold=150, move=1100),
        above(8.5, 46, 37, hold=450, move=900),
        view="front", loop="round", floor=False, props=[("bench", 27, 50, -66, 66)],
    ),
    # The floor hand is straight at the top; the hand on the step stays bent.
    "one_arm_push.uneven": motion(
        plank(20.5, (131, 12), hand2=(111, 2), hold=300, move=1200),
        plank(5.5, (131, 12), hand2=(111, 2), hold=300, move=900),
        props=[("bench", 123, 145, 0, 10)],
    ),
    "one_arm_push.incline_one_arm": motion(
        free_back(40.8, (100, 42), hold=350, move=1300),
        free_back(23, (100, 42), hold=300, move=1000),
        props=[("bench", 95, 134, 0, 40)],
    ),
    # Slow on one hand, up on two.
    "one_arm_push.negative": motion(
        free_back(21.1, (122, 2), hold=500, move=3800),
        free_back(5.5, (122, 2), hold=300, move=700),
        both_hands(5.5, hold=200, move=1000),
        both_hands(21.1, hold=200, move=700),
        loop="round",
    ),
}


# ---------------------------------------------------------------- burpees
HAND = (24, 2)
BACK = (-101, 9)


def stand(**kw):
    return pose((0, 87), 90, (2, 82), (0, 4), elbow=-1, toe=0, **kw)


def crouch(**kw):
    return pose((-15, 50), 8, HAND, (0, 4), elbow=-1, toe=0, head=15, **kw)


def down_plank(th=21.11, **kw):
    return plank(th, HAND, ankle=BACK, head=5, **kw)


def jump(**kw):
    return pose((0, 112), 91, (6, 217), (-3, 31), elbow=-1, toe=-70, **kw)


def tuck(**kw):
    return pose((-6, 116), 78, (34, 122), angles(28, 252), elbow=-1, toe=-25, **kw)


def hop(**kw):
    """Both feet in the air between the squat and the plank."""
    return pose((-25, 55), 3, HAND, (-55, 27), elbow=-1, toe=-60, head=12, **kw)


def pushup_burpee(top):
    return motion(
        crouch(hold=80, move=300),
        down_plank(hold=100, move=550),
        down_plank(4, hold=120, move=550),
        down_plank(hold=80, move=300),
        crouch(hold=50, move=350),
        top,
        loop="round",
    )


BURPEE = {
    "burpee.step_back": motion(
        stand(hold=350, move=800),
        crouch(hold=200, move=600),
        pose((-29, 50), 8, HAND, BACK, foot2=(0, 4), elbow=-1, toe=-65, toe2=0, head=10, hold=200, move=600),
        down_plank(hold=350, move=600),
    ),
    # Feet hop: a moment in the air between the squat and the plank.
    "burpee.squat_thrust": motion(
        crouch(hold=200, move=220),
        hop(move=220),
        down_plank(hold=250, move=300),
    ),
    "burpee.full": motion(
        crouch(hold=80, move=200),
        hop(move=200),
        down_plank(hold=200, move=350),
        crouch(hold=60, move=350),
        jump(hold=150, move=350),
        pose((-12, 72), 70, (44, 92), (0, 4), elbow=-1, toe=0, hold=150, move=350),
        loop="round",
    ),
    "burpee.push_up": pushup_burpee(jump(hold=180, move=450)),
    "burpee.tuck_jump": pushup_burpee(tuck(hold=220, move=450)),
}


MOTIONS = {**PUSH, **VPUSH, **DIP, **HANDSTAND, **PLANCHE, **RINGS, **TRICEPS, **ONE_ARM_PUSH, **BURPEE}
