"""What each step is, how to do it and what goes wrong: the mobility group."""

FORM = {
    "flex_lower.deep_squat": dict(
        desc="Sitting at the bottom of a squat with flat heels, to open your ankles, knees and hips.",
        steps=[
            "Stand with your feet a little wider than your hips and your toes turned slightly out",
            "Bring your hands together in front of your chest and brace your stomach gently",
            "Sit your hips back and down as low as you can with your whole foot on the floor",
            "Rest your elbows inside your knees and ease them out so they point the same way as your toes",
            "Lift your chest and breathe slowly for the whole hold",
            "Press through your whole foot to stand up, holding something sturdy if you need to",
        ],
        avoid=["Letting your heels lift off the floor", "Letting your knees cave in", "Rounding your back and letting your chest drop"]),
    "flex_lower.couch": dict(
        desc="A deep stretch for the front of the thigh and hip, kneeling with your back shin up a wall.",
        steps=[
            "Put a cushion by the wall and kneel on it with one knee, your shin up the wall and toes pointing up",
            "Step your other foot forward, flat on the floor, with the knee over the ankle",
            "Rest your hands on your front thigh and squeeze the buttock of the back leg to tuck your hips under",
            "Raise your chest slowly until you feel a firm stretch down the front of the back thigh",
            "Hold while breathing slowly, then lean forward to come out and swap sides",
        ],
        avoid=["Arching your lower back to get upright", "Pushing on through knee pain instead of moving away from the wall",
               "Letting your front knee fall inwards"]),
    "flex_lower.pike_fold": dict(
        desc="A forward fold from standing that stretches the backs of your legs and lets your back relax.",
        steps=[
            "Stand tall with your feet about hip-width apart and your knees straight but soft",
            "Tip forward from your hips, pushing them back a little, with your back long",
            "Let your hands come down towards the floor, or rest them on your shins",
            "Relax your neck so your head hangs heavy",
            "Breathe slowly and sink a little further each time you breathe out",
            "Bend your knees a little and come up slowly so you do not get dizzy",
        ],
        avoid=["Rounding your back to reach the floor", "Locking your knees hard back", "Tugging yourself lower with quick little bobs"]),
    "flex_lower.compression": dict(
        desc="Lifting straight legs while seated, to build the strength at the front of your hips and stomach for an L-sit.",
        steps=[
            "Sit with your legs straight and together and your knees facing up",
            "Put your hands flat on the floor just outside your knees, arms straight",
            "Lean your chest forward over your legs and tighten your thighs",
            "Lift your heels just off the floor and hold for a moment as you breathe out",
            "Lower your heels slowly, moving your hands back towards your hips if you cannot lift yet",
        ],
        avoid=["Leaning back to swing your legs up", "Bending your knees", "Holding your breath"]),
    "flex_lower.pancake": dict(
        desc="A wide-legged forward fold for the inner thighs and hamstrings (the backs of your thighs).",
        steps=[
            "Sit with your legs straight and wide, knees and toes pointing up",
            "Sit tall, on a folded towel if your lower back rounds, and put your hands on the floor in front",
            "Tip your hips forward and walk your hands away, leading with your chest",
            "Stop at a firm, comfortable stretch, with your chest nearer the floor over time",
            "Breathe slowly through the hold, then walk your hands back to sit up",
        ],
        avoid=["Rounding your back to get your head down", "Letting your knees roll forward", "Rocking quickly to get lower"]),
    "flex_lower.front_split": dict(
        desc="One leg slides forward and one back, stretching the back of the front thigh and the front of the back hip.",
        steps=[
            "Warm up, then kneel on one knee with the other foot forward and your hands on your front thigh",
            "Put your hands on the floor or blocks beside your front leg and slide the front heel forward",
            "Slide your back knee away with the top of the foot down, keeping both hips facing forward",
            "Lower only to a firm stretch, with your front toes up and your arms taking some of your weight",
            "Breathe slowly, then push through your hands to come out and swap legs",
        ],
        avoid=["Letting your hips turn out to the side", "Dropping or bouncing to get lower",
               "Carrying on through a sharp pain or a pinch in the hip"]),
    "flex_lower.middle_split": dict(
        desc="Both legs slide out to the sides, to stretch the inner thighs towards a full split.",
        steps=[
            "Warm up, then stand with your feet wide and put your hands on the floor in front of you",
            "Slide your feet out a little at a time, keeping your legs straight",
            "Point your knees and toes up or forward, not down towards the floor",
            "Lower your hips only to a firm stretch and let your arms take some of your weight",
            "Breathe slowly, then push through your hands and walk your feet in to come out",
        ],
        avoid=["Letting your knees and feet roll inwards", "Dropping or bouncing to get lower", "Pushing on through hip or knee pain"]),
    "flex_upper.wrist_rocks": dict(
        desc="Gentle rocking on your hands to get your wrists and forearms ready to hold your weight.",
        steps=[
            "Kneel on hands and knees with your hands under your shoulders and elbows straight",
            "Spread your fingers and press your whole hand flat",
            "Rock your shoulders slowly forward past your hands until you feel a mild stretch",
            "Rock back towards your heels, breathing steadily, and count forward and back as one rep",
            "Turn your fingers out or towards your knees for extra sets, with less weight on them",
        ],
        avoid=["Lifting the base of your fingers off the floor", "Rocking fast or going into pain", "Bending your elbows"]),
    "flex_upper.dislocate": dict(
        desc="A slow pass of a band or towel from front to back with straight arms, to free up your shoulders.",
        steps=[
            "Stand tall and hold the band or towel in front of your hips with a very wide grip",
            "Tighten your stomach a little to keep your ribs down",
            "Raise your straight arms up and over your head, both hands moving together",
            "Carry on down behind you only as far as is comfortable, then come back the same way",
            "Breathe steadily and widen your grip if your elbows bend or your shoulders pinch",
        ],
        avoid=["Gripping so narrow that your elbows bend", "Arching your lower back as the band goes over",
               "Swinging past a painful spot, or doing this with a shoulder that has dislocated before"]),
    "flex_upper.wall_slide": dict(
        desc="Sliding your arms up a wall, to practise reaching overhead with your back and shoulders in a good place.",
        steps=[
            "Stand with your head and back against a wall, feet a little forward and knees soft",
            "Put the backs of your arms and hands on the wall, elbows bent and at shoulder height",
            "Tighten your stomach so your lower back stays close to the wall",
            "Slide your arms up slowly as you breathe out, only as far as they stay on the wall",
            "Slide back down to the start as you breathe in",
        ],
        avoid=["Letting your lower back arch away from the wall", "Shrugging your shoulders up to your ears",
               "Letting your elbows or hands leave the wall"]),
    "flex_upper.puppy": dict(
        desc="A kneeling stretch with hips high and chest low, for your lats (side back muscles), shoulders and chest.",
        steps=[
            "Start on hands and knees, with padding under your knees if you like",
            "Walk your hands forward while your hips stay above your knees",
            "Keep your arms straight and let your chest and forehead sink towards the floor",
            "Let your chest drop a little more each time you breathe out",
            "Hold, then walk your hands back to come up",
        ],
        avoid=["Letting your hips drift back to your heels", "Pressing your chest down into shoulder pain", "Scrunching your neck to look forward"]),
    "mobility_prep_upper.arm_circles": dict(
        desc="Circles with straight arms that warm your shoulders before harder work.",
        steps=[
            "Stand tall with your feet about hip-width apart",
            "Lift your straight arms out to the sides at shoulder height",
            "Draw small slow circles with your hands, breathing normally",
            "Make the circles bigger bit by bit, as far as is comfortable",
            "Change direction halfway, counting each full circle as one rep",
        ],
        avoid=["Shrugging your shoulders up", "Flinging your arms round fast", "Arching your lower back"]),
    "mobility_prep_upper.open_book": dict(
        desc="Lying on your side and opening your top arm, to help your upper back turn and your chest open.",
        steps=[
            "Lie on your side, head on a cushion, hips and knees bent to right angles",
            "Reach both arms straight out in front with your palms together",
            "Keep your knees together and lift your top arm up and over, turning your chest to the ceiling",
            "Follow your top hand with your eyes and breathe out as you open",
            "Stop where your knees want to lift, then return slowly to count one rep and finish on each side",
        ],
        avoid=["Letting your top knee lift or your hips roll back", "Pulling the arm down while your chest stays still", "Rushing the return"]),
    "mobility_prep_upper.cat_cow": dict(
        desc="Slowly rounding and dipping your back on all fours, to loosen your whole spine.",
        steps=[
            "Kneel with your hands under your shoulders and your knees under your hips",
            "Keep your arms straight and start with a flat back",
            "Breathe out as you round your back up, tucking your tail under and letting your head drop",
            "Breathe in as you let your belly sink, lifting your chest and tail and looking forward",
            "Move slowly between the two, counting one round and one dip as one rep",
        ],
        avoid=["Bending your elbows", "Throwing your head far back", "Rocking your hips forward and back"]),
    "mobility_prep_upper.scapular_pushup": dict(
        desc="A push-up with straight arms where only your shoulder blades move, to wake up the muscles that hold them.",
        steps=[
            "Get into a high plank with your hands under your shoulders, or put your knees down to make it easier",
            "Tighten your stomach and buttocks so your body is one straight line",
            "Keep your elbows straight and let your chest sink as your shoulder blades slide together",
            "Push the floor away so your shoulder blades spread and your upper back rounds a little",
            "Breathe in as you sink and out as you push, moving slowly",
        ],
        avoid=["Bending your elbows", "Letting your hips sag or move up and down", "Dropping your head"]),
    "mobility_prep_lower.ankle_rocks": dict(
        desc="Gliding your knee over your toes with the heel down, to help your ankle bend further for squats.",
        steps=[
            "Kneel on one knee, padded if you like, with the other foot flat in front",
            "Rest your hands on your hips and stay tall",
            "Glide your front knee slowly forward over your second toe",
            "Stop just before your heel lifts, then ease back",
            "Count forward and back as one rep and do all reps on each side",
        ],
        avoid=["Letting your heel come off the floor", "Letting your knee fall inwards", "Bending at the waist instead of moving the knee"]),
    "mobility_prep_lower.hip_circles": dict(
        desc="Slow circles with a raised knee, to move your hip through its range while you balance.",
        steps=[
            "Stand tall on one leg with your hands on your hips, holding a wall or chair if you need to",
            "Lift your other knee in front of you, as high as is comfortable",
            "Take the knee slowly out to the side, down and back round to the front",
            "Keep your chest and hips facing forward and breathe normally",
            "Count each circle as one rep, then go the other way and swap legs",
        ],
        avoid=["Leaning and twisting your body to make the circle bigger", "Swinging the leg fast", "Locking the standing knee"]),
    "mobility_prep_lower.leg_swings": dict(
        desc="Controlled forward and back swings that warm up your hips and hamstrings (back of the thigh).",
        steps=[
            "Stand side-on to a wall with one hand on it and your weight on the leg nearest the wall",
            "Stand tall and tighten your stomach",
            "Swing your outer leg forward and back from the hip, starting small",
            "Let the swings grow only as far as your back and hips can stay still",
            "Count forward and back as one rep, then turn round for the other leg",
        ],
        avoid=["Arching your back as the leg goes behind you", "Kicking hard or jerking the leg", "Twisting your hips to get higher"]),
    "mobility_prep_lower.lunge_rotation": dict(
        desc="A long lunge with a reach to the ceiling, opening your hips and upper back together.",
        steps=[
            "Start in a high plank and step one foot forward, just outside your hand on the same side",
            "Stretch your back leg long behind you, or rest that knee down to make it easier",
            "Press your far hand into the floor and turn your chest towards your front leg",
            "Reach your near arm up to the ceiling, following your hand with your eyes as you breathe in",
            "Lower the hand as you breathe out to count one rep, then do all reps on each side",
        ],
        avoid=["Letting your front knee fall inwards", "Turning from your hips instead of your upper back", "Letting your back hip sag to the floor"]),
    "stretch_upper.cross_body": dict(
        desc="Drawing a straight arm across your chest to stretch the back of the shoulder.",
        steps=[
            "Stand or sit tall with your shoulders relaxed",
            "Bring one straight arm across your chest at about shoulder height",
            "Hook your other forearm over it just above the elbow",
            "Draw the arm gently towards you until you feel a stretch behind the shoulder",
            "Hold while breathing slowly, then release and swap arms",
        ],
        avoid=["Pulling on the elbow joint", "Letting the shoulder creep up to your ear", "Twisting your body with the arm"]),
    "stretch_upper.doorway_chest": dict(
        desc="Leaning gently through a doorway with your forearm on the frame, to stretch the chest and front shoulder.",
        steps=[
            "Stand in a doorway and rest one forearm upright on the frame",
            "Set your elbow bent to a right angle at about shoulder height",
            "Step forward with the leg on that side",
            "Turn your chest gently away from the arm until you feel a mild stretch",
            "Keep your ribs down and breathe slowly, then step back and swap sides",
        ],
        avoid=["Setting your elbow far above your shoulder", "Arching your back to lean further", "Pushing into pain at the front of the shoulder"]),
    "stretch_upper.wrist_palm_up": dict(
        desc="Easing your fingers back with your palm up, to stretch the inside of your forearm.",
        steps=[
            "Hold one arm out in front at about shoulder height, palm up, with the elbow soft",
            "Let the wrist bend so your fingers point to the floor",
            "Take the fingers with your other hand",
            "Draw them gently towards you until you feel a mild stretch along the inside of the forearm",
            "Hold while breathing slowly, then let go and swap arms",
        ],
        avoid=["Yanking on the fingers", "Locking the elbow hard", "Letting your shoulder shrug up"]),
    "stretch_upper.wrist_palm_down": dict(
        desc="Curling your hand down and in with your palm down, to stretch the back of your forearm.",
        steps=[
            "Hold one arm out in front at about shoulder height, palm down, with the elbow soft",
            "Bend the wrist so your fingers point to the floor",
            "Lay your other hand over the back of that hand",
            "Draw it gently towards you until you feel a mild stretch along the top of the forearm",
            "Hold while breathing slowly, then let go and swap arms",
        ],
        avoid=["Pressing hard on the fingertips only", "Locking the elbow hard", "Carrying on through pain at the wrist or elbow"]),
    "stretch_upper.upper_back": dict(
        desc="Reaching your clasped hands away while seated, to stretch between your shoulder blades.",
        steps=[
            "Sit tall, cross-legged or on a chair",
            "Clasp your hands in front of you at about shoulder height",
            "Push your hands forward and let your shoulder blades slide apart",
            "Round your upper back and let your chin drop a little",
            "Breathe into your upper back, then sit tall again slowly",
        ],
        avoid=["Slumping from your lower back", "Lifting your shoulders towards your ears", "Dropping your head heavily"]),
    "stretch_upper.side_reach": dict(
        desc="A seated reach up and over, to stretch along the side of your body and your lats (side back muscles).",
        steps=[
            "Sit tall, cross-legged or on a chair, with your weight even on both buttocks",
            "Rest one hand on the floor or seat beside you",
            "Reach your other arm up and over your head",
            "Lean straight to the side, chest facing forward, until you feel a stretch down your side",
            "Breathe slowly into that side, then come up and swap",
        ],
        avoid=["Lifting a buttock off the floor or seat", "Tipping your chest forward or down", "Collapsing onto your support arm"]),
    "stretch_upper.lying_twist": dict(
        desc="Lying on your back and letting your knees rest to one side, for a gentle twist of the lower back.",
        steps=[
            "Lie on your back with your knees bent, feet on the floor and arms out to the sides",
            "Keep your knees together and let them lower slowly to one side",
            "Keep both shoulders on the floor and turn your head the other way if your neck likes it",
            "Rest your knees on a cushion if they do not reach, and breathe slowly",
            "Tighten your stomach to bring your knees back, then do the other side",
        ],
        avoid=["Forcing your knees to the floor", "Letting the opposite shoulder lift", "Dropping your knees fast"]),
    "upper_back_rotation.chair_rotation": dict(
        desc="Turning your upper body while you sit, a gentle way to get your upper back rotating.",
        steps=[
            "Sit on a chair with your feet flat and knees pointing forward",
            "Cross your arms on your chest, hands on opposite shoulders, and sit tall",
            "Turn your chest slowly to one side, letting your head go with it, as you breathe out",
            "Come back to the middle as you breathe in",
            "Turn to the other side, counting each side as one rep",
        ],
        avoid=["Turning only your head or arms", "Letting your knees swing round", "Slumping as you turn"]),
    "upper_back_rotation.arm_circle": dict(
        desc="Lying on your side and sweeping one arm in a big circle, turning your upper back further than an open book.",
        steps=[
            "Lie on your side with hips and knees bent, head on a cushion and both arms straight in front",
            "Sweep your top hand along the floor up past your head",
            "Carry it round behind you, letting your chest turn towards the ceiling",
            "Bring it down past your hip and back to the start, following your hand with your eyes",
            "Count each circle as one rep, breathing slowly, then do the other side",
        ],
        avoid=["Letting your knees lift off the floor", "Forcing your hand to the floor when your shoulder pinches", "Circling fast"]),
    "upper_back_rotation.elbow_rotation": dict(
        desc="On all fours, turning your elbow down and then up, to make your upper back rotate under your own control.",
        steps=[
            "Kneel with hands under shoulders and knees under hips",
            "Rest one hand lightly behind your head",
            "Turn that elbow down towards your other wrist as you breathe out",
            "Turn it up towards the ceiling as you breathe in, following it with your eyes",
            "Count down and up as one rep and do all reps on each side",
        ],
        avoid=["Shifting your hips to one side", "Pulling on your head", "Moving only your arm while your chest stays still"]),
    "wrist_prep.circles": dict(
        desc="Slow circles with your hands to warm your wrists before you lean on them.",
        steps=[
            "Sit or stand tall with your elbows bent by your sides and hands in front",
            "Draw a slow circle with both hands, moving at the wrists",
            "Keep your forearms as still as you can",
            "Make each circle only as big as feels comfortable and breathe normally",
            "Change direction halfway, counting each full circle as one rep",
        ],
        avoid=["Swinging your whole arm instead of the hand", "Spinning your hands fast", "Forcing through a painful part of the circle"]),
    "wrist_prep.hand_openers": dict(
        desc="Making a soft fist and then spreading your fingers, to get blood into your hands and forearms.",
        steps=[
            "Sit or stand tall with your hands in front of you, elbows bent",
            "Close both hands into soft fists",
            "Open your hands and reach your fingers long",
            "Spread your fingers and thumbs wide for a moment",
            "Count one close and open as one rep, breathing normally",
        ],
        avoid=["Clenching as hard as you can", "Hunching your shoulders", "Rushing so the fingers never fully open"]),
    "wrist_prep.forearm_turns": dict(
        desc="Turning your palms up and down with elbows tucked in, to loosen your forearms.",
        steps=[
            "Bend your elbows to a right angle and tuck them against your sides",
            "Point your forearms forward with your shoulders relaxed",
            "Turn both palms up to the ceiling slowly",
            "Turn both palms down to the floor, only as far as is comfortable",
            "Count palms up and back down as one rep",
        ],
        avoid=["Letting your elbows leave your sides", "Moving from your shoulders", "Flicking your hands over"]),
    "wrist_prep.side_tilts": dict(
        desc="Tilting your flat hands from side to side, a direction your wrists seldom practise.",
        steps=[
            "Hold your hands in front of you, palms down and flat, elbows bent",
            "Keep your forearms still",
            "Tilt both hands slowly towards your thumbs",
            "Tilt them back through the middle towards your little fingers",
            "Count one tilt each way as one rep, breathing normally",
        ],
        avoid=["Turning your palms as you tilt", "Moving your elbows instead of your wrists", "Pushing past a comfortable range"]),
    "wrist_prep.palms_together": dict(
        desc="Lowering your pressed palms, a simple stretch for the inside of both forearms.",
        steps=[
            "Press your palms together in front of your chest, just below your chin, fingers up",
            "Let your elbows point out to the sides",
            "Lower your hands slowly towards your waist, palms still together",
            "Stop at a mild to medium stretch under your forearms",
            "Hold while breathing slowly, then relax your hands",
        ],
        avoid=["Letting the heels of your hands come apart", "Shrugging your shoulders", "Pushing lower when your wrists hurt"]),
    "wrist_prep.floor_press": dict(
        desc="Pressing your fingers into the floor with light weight, to strengthen them for floor work.",
        steps=[
            "Kneel on hands and knees, then move your hips back towards your heels so your hands feel light",
            "Spread your fingers wide with your palms on the floor",
            "Lean in a little and press the base of each finger and the fingertips down",
            "Hold for a second, then ease back and relax your fingers",
            "Count each press as one rep, breathing normally, and stop if it hurts",
        ],
        avoid=["Putting all your weight on your hands at once", "Letting your fingers slide together", "Holding your breath"]),
    "wrist_prep.finger_lifts": dict(
        desc="Lifting your fingers while your palms stay down, to work the muscles on the back of your forearm.",
        steps=[
            "Kneel on hands and knees with your hips moved back towards your heels",
            "Place your hands flat with your fingers spread",
            "Lift all your fingers off the floor while the heels of your hands stay down",
            "Hold for a moment, then lower them slowly",
            "Count each lift as one rep, breathing normally, and stop if it hurts",
        ],
        avoid=["Lifting the heels of your hands too", "Leaning your weight far forward", "Letting the fingers drop"]),
    "neck_prep.chin_tuck": dict(
        desc="Sliding your head straight back, to practise holding it over your shoulders.",
        steps=[
            "Sit or stand tall with your shoulders relaxed and eyes looking straight ahead",
            "Slide your chin straight back into a gentle double chin, keeping your eyes level",
            "Hold for a second or two while you breathe",
            "Let your head glide forward to where it started, counting one rep",
            "Stop if you feel dizzy, tingling, numbness or sharp pain",
        ],
        avoid=["Nodding your chin down instead of moving back", "Pushing back hard", "Leaning your whole body back"]),
    "neck_prep.side_tilt": dict(
        desc="Gently taking your ear towards each shoulder, to loosen the sides of your neck.",
        steps=[
            "Sit tall with your shoulders relaxed and eyes forward",
            "Tilt one ear slowly towards its shoulder, only to a mild stretch",
            "Come back through the middle and tilt to the other side",
            "Breathe slowly and count one tilt to each side as one rep",
            "Stop if you feel dizzy, tingling, numbness or sharp pain",
        ],
        avoid=["Lifting your shoulder to meet your ear", "Turning your face as you tilt", "Pulling your head with your hand"]),
    "neck_prep.turn": dict(
        desc="Looking over each shoulder slowly, to keep your neck turning freely.",
        steps=[
            "Sit tall with your shoulders facing forward and your chin level",
            "Turn your head slowly to look over one shoulder, only as far as is comfortable",
            "Come back through the middle and turn to the other side",
            "Breathe normally and count one turn to each side as one rep",
            "Stop if you feel dizzy, tingling, numbness or sharp pain",
        ],
        avoid=["Turning your shoulders with your head", "Tipping your chin up or down", "Whipping your head round"]),
    "neck_prep.look_up_down": dict(
        desc="A slow nod down and a gentle look up, to move your neck forwards and back.",
        steps=[
            "Sit tall with your jaw and shoulders relaxed",
            "Lower your chin slowly towards your chest as you breathe out",
            "Lift your head back through the middle as you breathe in",
            "Look up a little way towards the ceiling, then return, counting down and up as one rep",
            "Stop if you feel dizzy, tingling, numbness or sharp pain",
        ],
        avoid=["Dropping your head right back", "Slumping your upper back to reach further", "Moving fast"]),
}

SOURCES = {
    "flex_lower": [
        ("Hinge Health: Deep squats", "https://www.hingehealth.com/gb/en/resources/articles/benefits-of-deep-squat/"),
        ("Healthline: Couch stretch", "https://www.healthline.com/health/couch-stretch"),
        ("Hinge Health: Standing forward bend", "https://www.hingehealth.com/gb/en/resources/articles/standing-forward-bend/"),
        ("GymnasticBodies: Seated pike lift", "https://www.gymnasticbodies.com/exercises/seated-pike-lift/"),
        ("GymnasticBodies: Pancake", "https://gymnasticbodies.com/exercises/pancake-2"),
        ("Healthline: How to do the splits", "https://www.healthline.com/health/how-to-do-the-splits"),
        ("GymnasticsHQ: How to do a split", "https://gymnasticshq.com/how-to-do-a-split/"),
    ],
    "flex_upper": [
        ("RehabHero: Wrist flexor rock back", "https://www.rehabhero.ca/exercise/wrist-flexor-rock-back"),
        ("FitCraft: Shoulder dislocates", "https://getfitcraft.com/exercises/shoulder-dislocates"),
        ("Hinge Health: Wall angels", "https://hingehealth.com/resources/articles/how-to-do-wall-angels"),
        ("HealthLink BC: Extended puppy pose", "https://www.healthlinkbc.ca/healthwise/yoga-extended-puppy-pose"),
    ],
    "mobility_prep_upper": [
        ("Healthline: Arm circles", "https://www.healthline.com/healthy/arm-circle-guide"),
        ("Physitrack: Thoracic rotation in side lying", "https://au.physitrack.com/home-exercise-video/thoracic-rotation-in-side-lying"),
        ("Cambridge University Hospitals NHS: Thoracic spine exercises", "https://www.cuh.nhs.uk/patient-information/thoracic-spine-exercises/"),
        ("Redefining Strength: Scapular push-ups", "https://redefiningstrength.com/scapular-push-ups/"),
    ],
    "mobility_prep_lower": [
        ("University of Sussex: Kneeling ankle", "https://www.sussex.ac.uk/sport/documents/kneeling-ankle.pdf"),
        ("Cadence: Standing exercises for the hip", "https://www.cadence.care/learning/5-standing-exercises-to-relieve-hip-pain"),
        ("University of Sussex: Forward leg swings", "https://www.sussex.ac.uk/sport/documents/forward-leg-swings.pdf"),
        ("Peloton: World's greatest stretch", "https://www.onepeloton.com/en-GB/blog/worlds-greatest-stretch"),
    ],
    "stretch_upper": [
        ("AAOS: Rotator cuff and shoulder conditioning", "https://www.orthoinfo.org/recovery/rotator-cuff-and-shoulder-conditioning-program"),
        ("South Tees NHS: Doorway stretch", "https://www.southtees.nhs.uk/resources/anterior-shoulder-stretch/"),
        ("AAOS: Exercise program for epicondylitis (copy at Stony Brook)", "https://www.stonybrookmedicine.edu/sites/default/files/elbow.pdf"),
        ("ColumbiaDoctors: Lower neck and upper back stretch", "https://www.columbiadoctors.org/health-library/multimedia/lower-neck-upper-back-stretch/"),
        ("UMass Memorial Health: Side bend stretch", "https://www.ummhealth.org/health-library/back-exercises-side-bend-stretch"),
        ("Cambridge University Hospitals NHS: Back mobility", "https://www.cuh.nhs.uk/patient-information/back-mobility-exercises/"),
    ],
    "upper_back_rotation": [
        ("Cambridge University Hospitals NHS: Thoracic spine exercises", "https://www.cuh.nhs.uk/patient-information/thoracic-spine-exercises/"),
        ("Northwestern Health Sciences University: Thoracic rotation", "https://www.nwhealth.edu/wp-content/uploads/2019/04/NWHSU-rehab-thoracic-rotation-mobility.pdf"),
        ("Physitrack: All fours rotation, hand behind head", "https://us.physitrack.com/home-exercise-video/thoracic-rotation-on-all-fours-with-lower-back-locked---hand-behind-head"),
        ("ACE: Thoracic mobility exercises", "https://www.acefitness.org/education-and-resources/professional/expert-articles/7960/thoracic-mobility-exercises-to-address-shoulder-pain"),
    ],
    "wrist_prep": [
        ("Cambridge University Hospitals NHS: Active wrist exercises", "https://cuh.nhs.uk/patient-information/hand-therapy-active-wrist-exercises"),
        ("Guy's and St Thomas' NHS: Wrist movement exercises", "https://guysandstthomas.nhs.uk/health-information/wrist-movement-exercises-after-injury-or-surgery"),
        ("HealthLink BC: Stretching exercises for the wrists", "https://www.healthlinkbc.ca/healthwise/stretching-exercises-wrists"),
    ],
    "neck_prep": [
        ("Cambridge University Hospitals NHS: Neck exercises", "https://www.cuh.nhs.uk/patient-information/neck-exercises-and-advice/"),
        ("Berkshire Healthcare NHS: Neck pain", "https://www.berkshirehealthcare.nhs.uk/media/lobiivr4/bh1165o-neck-pain-v1-feb-2026.pdf"),
    ],
}
