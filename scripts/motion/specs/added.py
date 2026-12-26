"""The 24 steps added to the catalogue (out/new_steps.md)."""
from rig import angles, motion, pose
from specs.push import above

BAR = ("bar", 0, 200)


def hanging_front(y, hands=24, **kw):
    """Facing us under a wide bar, neck at height y, legs straight down."""
    hip = y - 50
    return pose((0, hip), 90, (hands, 200), (7, hip - 82.9), hand2=(-hands, 200), foot2=(-7, hip - 82.9),
                elbow=-1, elbow2=1, knee=1, knee2=-1, toe=-70, toe2=250, **kw)


def iron(neck, hand, y_feet=None, **kw):
    """Facing us between the rings: neck height and the right hand; the left mirrors it."""
    hip = neck - 50
    foot = hip - 82.9 if y_feet is None else y_feet
    return pose((0, hip), 90, hand, (4, foot), hand2=(-hand[0], hand[1]), foot2=(-4, foot),
                elbow=-1, elbow2=1, knee=1, knee2=-1, toe=-75, toe2=255, **kw)


# Straight arms all the way: support, two stops on the arc, cross.
SUPPORT, OPEN_30, OPEN_60, CROSS = (150, (18, 95)), (145, (42, 97)), (126, (62.4, 97.7)), (100, (70, 100))


MOTIONS = {
    # Facing us: one hand on the bar, the other low on a towel hung beside it.
    "pull.assisted_one_arm": motion(
        pose((-6, 95), 90, (12, 200), (1, 12), hand2=(-38, 140), foot2=(-13, 12), elbow=-1, elbow2=1,
             knee=1, knee2=-1, toe=-70, toe2=250, hold=300, move=1100),
        pose((-12, 138), 90, (14, 200), (-5, 55), hand2=(-38, 140), foot2=(-19, 55), elbow=-1, elbow2=1,
             knee=1, knee2=-1, toe=-70, toe2=250, hold=300, move=1100),
        props=[("bar_wide", -50, 34, 200), ("band", -38, 200, -38, 132)], view="front", floor=False,
    ),

    # Face down under the bar: in from an inverted tuck, then one leg long and one knee in.
    "back_lever.one_leg": motion(
        pose((-13, 190), 300, (0, 200), angles(250, 110), elbow=-1, toe=None, hold=200, move=700),
        pose((-22.7, 174), 330, (0, 200), angles(215, 145), foot2=angles(278, 145), elbow=-1, toe=None,
             hold=0, move=700),
        pose((-22, 152.7), 0, (0, 200), angles(180, 180), foot2=angles(305, 180), elbow=-1, toe=180, toe2=200,
             hold=2600, move=1400),
        props=[BAR], floor=False,
    ),

    # Hands stay on the single bar; chest comes down to it with the legs a little forward.
    "muscle_up.straight_bar_dip": motion(
        pose((-10, 117), 75, (0, 110), angles(283, 281), elbow=-1, toe=-70, hold=300, move=1000),
        pose((-23, 89), 56, (0, 110), angles(303, 298), elbow=-1, toe=-55, hold=200, move=800),
        props=[("bar", 0, 110)], floor=False,
    ),

    # Still hang, pull to the low chest, turn over, press. Legs stay quiet.
    "muscle_up.strict": motion(
        pose((0, 95), 90, (0, 200), angles(270, 270), elbow=-1, toe=-70, hold=600, move=1000),
        pose((-8, 170), 102, (0, 200), angles(278, 272), elbow=-1, toe=-70, hold=100, move=800),
        pose((-23, 179), 56, (0, 200), angles(292, 288), elbow=-1, toe=-60, hold=150, move=1100),
        pose((-10, 207), 75, (0, 200), angles(281, 279), elbow=-1, toe=-70, hold=500, move=1100),
        props=[BAR], floor=False,
    ),

    # A full pull-up, dead hang to chin over the bar; knees bent and ankles back, as with a weight
    # hanging from the belt.
    "pull.weighted": motion(
        pose((0, 91), 90, (0, 196), angles(277, 215), elbow=-1, toe=230, hold=350, move=1100),
        pose((-4.8, 138.5), 96, (0, 196), angles(277, 215), elbow=-1, toe=230, hold=400, move=1100),
        props=[("weight",), ("bar", 0, 198)], floor=False,
    ),

    "dip.weighted": motion(
        pose((-6, 116), 80, (0, 110), angles(278, 212), elbow=-1, toe=230, hold=350, move=1100),
        pose((-1, 87), 65, (0, 110), angles(283, 212), elbow=-1, toe=230, hold=250, move=900),
        props=[("weight",), ("parallel", 0, 108)], floor=False,
    ),

    # Facing us: the free leg (far, grey) passes behind the standing leg and reaches out past it.
    "squat.dragon": motion(
        pose((2, 85), 90, angles(325, 15), (6, 4), hand2=angles(215, 165), foot2=(13, 17), elbow=1, elbow2=-1,
             knee=1, knee2=-1, toe=-20, toe2=-60, hold=300, move=1000),
        pose((-4, 62), 86, angles(335, 25), (6, 4), hand2=angles(205, 155), foot2=(34, 15), elbow=1, elbow2=-1,
             knee=1, knee2=-1, toe=-20, toe2=-30, hold=0, move=1000),
        pose((-9, 36), 80, angles(345, 35), (6, 4), hand2=angles(195, 145), foot2=(63, 12), elbow=1, elbow2=-1,
             knee=1, knee2=-1, toe=-20, toe2=10, hold=300, move=1000),
        view="front",
    ),

    # Handstand, down into a level bent-arm planche, and back up.
    "vpush.ninety": motion(
        pose((0, 107), 270, (0, 2), angles(90, 90), elbow=-1, toe=90, hold=500, move=1200),
        pose((-22, 82), 314, (0, 2), angles(137, 137), elbow=-1, toe=137, hold=0, move=1000),
        pose((-33, 37), 0, (0, 2), angles(180, 180), elbow=-1, toe=180, hold=400, move=1200),
    ),

    # Bar behind the back: from a low hang, curl up to a support with the bar behind the hips.
    "back_lever.hefesto": motion(
        pose((27, 110), 80, (0, 200), angles(283, 276), elbow=-1, toe=-40, hold=300, move=1200),
        pose((20, 152), 87, (0, 200), angles(281, 276), elbow=-1, toe=-50, hold=100, move=1200),
        pose((9, 204), 92, (0, 200), angles(279, 276), elbow=-1, toe=-60, hold=500, move=1600),
        props=[BAR], floor=False,
    ),

    # From a V-sit the hips travel forward past the hands and the legs come back over the face.
    "l_sit.manna": motion(
        pose((8, 8), 104, (-8, 2), angles(52, 52), elbow=-1, toe=52, head=-10, hold=300, move=1600),
        pose((30, 28), 150, (-8, 2), angles(112, 112), elbow=-1, toe=112, head=-20, hold=0, move=1400),
        pose((50, 74), 201, (-8, 2), angles(170, 170), elbow=-1, toe=170, head=-35, hold=2600, move=1600),
    ),

    # Seen from above on a mat: hands stay wide, the chest slides low from one hand straight to the other.
    "push.typewriter": motion(
        above(-8.5, hold=250, move=1400),
        above(8.5, hold=250, move=1400),
        view="front", floor=False, props=[("bench", -108, 82, -68, 68)],
    ),

    # Facing us so the clap shows: pull high, let go, clap above the bar, catch with soft elbows.
    "explosive.clap_pull": motion(
        hanging_front(145.7, hold=250, move=450),
        hanging_front(193, hold=0, move=160),
        pose((0, 140), 90, (2, 229), (7, 58), hand2=(-2, 229), foot2=(-7, 58), elbow=-1, elbow2=1,
             knee=1, knee2=-1, toe=-70, toe2=250, hold=80, move=180),
        hanging_front(180, hold=100, move=800),
        props=[("bar_wide", -42, 42, 200)], view="front", loop="round", floor=False,
    ),

    # Down from the handstand until the forearms lie on the floor, heels on the wall.
    "vpush.tiger_bend": motion(
        pose((4, 107), 266, (0, 2), (24, 188), elbow=-1, toe=80, hold=400, move=1600),
        pose((-24, 80), 266, (0, 2), (24, 147), elbow=-1, toe=60, head=40, hold=300, move=1100),
        props=[("wall", 30)],
    ),

    # Tucked, straight arms: hang, halfway, back level.
    "lever_pull.tuck_raise": motion(
        pose((0, 95), 90, (0, 200), angles(285, 255), elbow=-1, toe=-70, hold=350, move=350),
        pose((11, 99), 112, (0, 200), angles(250, 285), elbow=-1, toe=-55, hold=0, move=350),
        pose((21, 112), 135, (0, 200), angles(215, 320), elbow=-1, toe=-40, hold=0, move=700),
        pose((22, 153), 180, (0, 200), angles(140, 345), elbow=-1, toe=-10, hold=350, move=900),
        props=[BAR], floor=False,
    ),

    # Level tuck the whole way; the hips come up to the bar.
    "lever_pull.tuck_pull": motion(
        pose((22, 153), 180, (0, 200), angles(130, 345), elbow=-1, toe=-10, hold=350, move=900),
        pose((19, 188), 180, (0, 200), angles(130, 345), elbow=-1, toe=-10, hold=300, move=1100),
        props=[BAR], floor=False,
    ),

    # The same raise as the tuck one with a straight body.
    "lever_pull.raise": motion(
        pose((0, 95), 90, (0, 200), angles(270, 270), elbow=-1, toe=-70, hold=350, move=400),
        pose((11, 99), 112, (0, 200), angles(292, 292), elbow=-1, toe=-55, hold=0, move=400),
        pose((16, 113), 135, (0, 200), angles(315, 315), elbow=-1, toe=-35, hold=0, move=800),
        pose((14, 158), 180, (0, 200), angles(0, 0), elbow=-1, toe=0, hold=400, move=1200),
        props=[BAR], floor=False,
    ),

    "lever_pull.full_pull": motion(
        pose((14, 158), 180, (0, 200), angles(0, 0), elbow=-1, toe=0, hold=400, move=900),
        pose((20, 188), 180, (0, 200), angles(0, 0), elbow=-1, toe=0, hold=300, move=1100),
        props=[BAR], floor=False,
    ),

    # Planche push-ups: hands planted, shoulders ahead of them, feet never touch.
    # Tuck: rounded back, knees tight to the chest.
    "planche_push.tuck": motion(
        pose((-30, 55), 359, (0, 2), angles(336, 198), elbow=-1, toe=200, curve=9, hold=300, move=900),
        pose((-20, 37), 353, (0, 2), angles(350, 185), elbow=-1, toe=185, curve=9, head=14, hold=200, move=900),
    ),

    # Advanced tuck: flat back, thighs straight down.
    "planche_push.adv_tuck": motion(
        pose((-31, 56), 358, (0, 2), angles(270, 180), elbow=-1, toe=180, hold=300, move=900),
        pose((-19, 43), 351, (0, 2), angles(303, 180), elbow=-1, toe=180, hold=200, move=900),
    ),

    # Straddle: straight legs, split so both show.
    "planche_push.straddle": motion(
        pose((-30, 56), 358, (0, 2), angles(191, 191), foot2=angles(169, 169), elbow=-1, toe=191, toe2=169,
             hold=300, move=1000),
        pose((-20, 29), 357, (0, 2), angles(187, 187), foot2=angles(167, 167), elbow=-1, toe=187, toe2=167,
             hold=200, move=1000),
    ),

    # Band looped from each ring under the feet; the cross is held, breathing.
    "iron_cross.band": motion(
        iron(101, (70, 100), y_feet=-32, hold=200, move=1400),
        iron(100.5, (70, 100), y_feet=-32, hold=2600, move=1400),
        props=[("band", -70, 100, 0, -36), ("band", 70, 100, 0, -36), ("rings", 0, 215)],
        view="front", floor=False,
    ),

    # Slowly out to the cross over three stops, then quickly back.
    "iron_cross.negative": motion(
        iron(*SUPPORT, hold=500, move=1000),
        iron(*OPEN_30, hold=0, move=1000),
        iron(*OPEN_60, hold=0, move=1000),
        iron(*CROSS, hold=300, move=300),
        iron(*OPEN_60, hold=0, move=300),
        iron(*OPEN_30, hold=0, move=300),
        props=[("rings", 0, 215)], view="front", loop="round", floor=False,
    ),

    "iron_cross.full": motion(
        iron(*SUPPORT, hold=200, move=700),
        iron(*OPEN_30, hold=0, move=700),
        iron(*OPEN_60, hold=0, move=700),
        iron(*CROSS, hold=2600, move=700),
        props=[("rings", 0, 215)], view="front", floor=False,
    ),

    # Side view on low rings: from a ring planche, lean far forward until the body is nearly at ring height.
    "iron_cross.maltese": motion(
        pose((-20, 60), 0, (0, 14), angles(180, 180), elbow=-1, toe=180, hold=200, move=1400),
        pose((-0.5, 39), 0, (0, 14), angles(180, 180), elbow=-1, toe=180, hold=2600, move=1400),
        props=[("rings", 0, 150)],
    ),
}
