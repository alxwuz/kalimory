package io.github.gonbei774.calisthenicsmemory.data

import androidx.annotation.StringRes
import io.github.gonbei774.calisthenicsmemory.R
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueStep
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueStepText
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Equipment
import io.github.gonbei774.calisthenicsmemory.data.catalogue.EquipmentFit
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Placement
import io.github.gonbei774.calisthenicsmemory.data.progression.ChainProgress

/**
 * One place in a day: the catalogue steps that can fill it, the preferred one first. The last needs no
 * equipment, so every slot can always be filled (nothing is locked). Two slots make a superset.
 */
class StarterItem(val slots: List<List<String>>)

/** A program made from this day; [name] null means the day takes the starter's own name. */
class StarterDay(@StringRes val name: Int?, val items: List<StarterItem>)

/** How much a ready-made workout asks for. */
enum class StarterLevel { EASY, MEDIUM, HARD }

/** A ready-made set of programs built from the catalogue. Each day is added as an ordinary program. */
class StarterProgram(
    val id: String,
    @StringRes val name: Int,
    @StringRes val forWhom: Int,
    val level: StarterLevel,
    val goal: TrainingGoal,
    /** How many days a week it suits. */
    val daysAWeek: IntRange,
    val days: List<StarterDay>,
    /** Without these it still works, with other steps, but it is not suggested. */
    val needs: Set<Equipment> = emptySet(),
    /** Goes beside a main workout rather than being one. */
    val extra: Boolean = false,
    /** Suggested only to someone whose best set of pull-ups is in this range; not answered counts as 0. */
    val pullUps: IntRange = Int.MIN_VALUE..Int.MAX_VALUE,
    /** Has the head below the hips, so it is not suggested to older people. */
    val inverted: Boolean = false,
)

/** A day with its steps chosen for the equipment owned, ready to be saved as a program. */
class ResolvedStarter(val name: String, val items: List<List<Pair<CatalogueStep, CatalogueStepText>>>)

object StarterPrograms {
    /** The softest start, offered first to older beginners. */
    const val GENTLE = "gentle"

    /** The hardest step an easy workout moves up to: a full push-up or a split squat. */
    private const val HARDEST_EASY = 3

    private fun one(vararg steps: String) = StarterItem(listOf(steps.toList()))
    private fun day(vararg items: StarterItem, @StringRes name: Int? = null) = StarterDay(name, items.toList())
    private fun pair(first: List<String>, second: List<String>) = StarterItem(listOf(first, second))

    val all: List<StarterProgram> = listOf(
        StarterProgram(
            "full_body", R.string.starter_full_body_name, R.string.starter_full_body_for, StarterLevel.EASY, TrainingGoal.STRENGTH, 2..4,
            listOf(
                StarterDay(
                    null,
                    listOf(
                        one("squat.full"),
                        one("push.knee"),
                        one("row.incline", "band_pull.door_row", "floor_pull.w_pull"),
                        one("hinge.bridge"),
                        one("core.plank"),
                    ),
                ),
            ),
        ),
        StarterProgram(
            "ppl", R.string.starter_ppl_name, R.string.starter_ppl_for, StarterLevel.MEDIUM, TrainingGoal.STRENGTH, 3..6,
            listOf(
                StarterDay(
                    R.string.starter_day_push,
                    listOf(one("push.full"), one("vpush.pike"), one("dip.bench", "triceps.close_knee"), one("plank_ramp.shoulder_tap")),
                ),
                StarterDay(
                    R.string.starter_day_pull,
                    listOf(
                        one("pull.negative", "floor_pull.lat_pull"),
                        one("row.incline", "band_pull.door_row", "floor_pull.y_raise"),
                        one("back_ext.superman"),
                        one("leg_raise.lying_knee"),
                    ),
                ),
                StarterDay(
                    R.string.starter_day_legs,
                    listOf(one("squat.split"), one("lunge.reverse"), one("hinge.single_bridge"), one("calf.two_leg"), one("side.plank")),
                ),
            ),
        ),
        StarterProgram(
            "superset", R.string.starter_superset_name, R.string.starter_superset_for, StarterLevel.MEDIUM, TrainingGoal.STRENGTH, 2..3,
            listOf(
                StarterDay(
                    null,
                    listOf(
                        pair(listOf("push.full"), listOf("row.horizontal", "band_pull.door_row", "floor_pull.y_raise")),
                        one("squat.split"),
                        one("hinge.single_bridge"),
                        one("core.hollow_tuck"),
                    ),
                ),
            ),
        ),
        StarterProgram(
            "mobility", R.string.starter_mobility_name, R.string.starter_mobility_for, StarterLevel.EASY, TrainingGoal.MOBILITY, 1..7,
            listOf(
                StarterDay(
                    null,
                    listOf(
                        one("mobility_prep_upper.cat_cow"),
                        one("hip_mobility.supported_sit"),
                        one("ankle_mobility.squat_shift"),
                        one("flex_lower.deep_squat"),
                        one("stretch_lower.lying_hamstring"),
                        one("stretch_upper.cross_body"),
                    ),
                ),
            ),
        ),
        StarterProgram(
            GENTLE, R.string.starter_gentle_name, R.string.starter_gentle_for, StarterLevel.EASY, TrainingGoal.STRENGTH, 1..5,
            listOf(
                day(
                    one("squat.assisted"),
                    one("push.wall"),
                    one("row.incline", "band_pull.door_row", "floor_pull.w_pull"),
                    one("hinge.bridge"),
                    one("back_ext.bird_dog"),
                    one("calf.two_leg"),
                ),
            ),
        ),
        StarterProgram(
            "quick", R.string.starter_quick_name, R.string.starter_quick_for, StarterLevel.EASY, TrainingGoal.STRENGTH, 1..7,
            listOf(
                day(
                    pair(listOf("squat.full"), listOf("push.knee")),
                    pair(listOf("hinge.bridge"), listOf("core.dead_bug")),
                ),
            ),
        ),
        StarterProgram(
            "low_impact", R.string.starter_low_impact_name, R.string.starter_low_impact_for, StarterLevel.EASY, TrainingGoal.FITNESS, 2..6,
            listOf(
                day(
                    one("cardio_timed.march"),
                    one("cardio_timed.step_jack"),
                    one("squat.full"),
                    one("burpee.step_back"),
                    one("crawl.hands_knees"),
                ),
            ),
        ),
        StarterProgram(
            "sweat", R.string.starter_sweat_name, R.string.starter_sweat_for, StarterLevel.MEDIUM, TrainingGoal.FITNESS, 2..5,
            listOf(
                day(
                    one("cardio_timed.jumping_jacks"),
                    pair(listOf("squat.full"), listOf("push.full")),
                    one("burpee.squat_thrust"),
                    one("lunge.reverse"),
                    one("cardio_timed.mountain_climber"),
                ),
            ),
        ),
        StarterProgram(
            "hard_cardio", R.string.starter_hard_cardio_name, R.string.starter_hard_cardio_for, StarterLevel.HARD, TrainingGoal.FITNESS, 2..4,
            listOf(
                day(
                    one("cardio_timed.march"),
                    one("burpee.push_up"),
                    one("explosive.jump_squat"),
                    one("crawl.leopard"),
                    one("lunge.walking"),
                    one("cardio_timed.high_knees"),
                ),
            ),
        ),
        StarterProgram(
            "upper_lower", R.string.starter_upper_lower_name, R.string.starter_upper_lower_for, StarterLevel.MEDIUM, TrainingGoal.STRENGTH, 4..5,
            listOf(
                day(
                    one("push.full"),
                    one("pull.negative", "floor_pull.lat_pull"),
                    one("row.horizontal", "band_pull.door_row", "floor_pull.y_raise"),
                    one("vpush.pike"),
                    one("triceps.close_knee"),
                    name = R.string.starter_day_upper,
                ),
                day(
                    one("squat.split"),
                    one("standing_hinge.staggered"),
                    one("lunge.lateral"),
                    one("calf.two_leg"),
                    one("leg_raise.lying_leg"),
                    name = R.string.starter_day_lower,
                ),
            ),
        ),
        StarterProgram(
            "core", R.string.starter_core_name, R.string.starter_core_for, StarterLevel.EASY, TrainingGoal.STRENGTH, 1..4,
            listOf(
                day(
                    one("core.dead_bug"),
                    one("side.knee_plank"),
                    one("leg_raise.lying_knee"),
                    one("back_ext.superman"),
                    one("rotation.russian_twist"),
                ),
            ),
            extra = true,
        ),
        StarterProgram(
            "legs", R.string.starter_legs_name, R.string.starter_legs_for, StarterLevel.MEDIUM, TrainingGoal.STRENGTH, 1..3,
            listOf(
                day(
                    one("squat.split"),
                    one("hinge.single_bridge"),
                    one("lunge.walking"),
                    one("glute_kickback.kneeling"),
                    one("calf.elevated", "calf.two_leg"),
                ),
            ),
            extra = true,
        ),
        StarterProgram(
            "first_pull_up", R.string.starter_first_pull_up_name, R.string.starter_first_pull_up_for, StarterLevel.MEDIUM, TrainingGoal.SKILLS, 2..4,
            listOf(
                day(
                    one("pull.scapular", "floor_pull.y_raise"),
                    one("pull.negative", "floor_pull.lat_pull"),
                    one("row.incline", "band_pull.door_row", "floor_pull.w_pull"),
                    one("core.hollow_tuck"),
                ),
            ),
            needs = setOf(Equipment.PULL_UP_BAR),
            pullUps = Int.MIN_VALUE..0,
        ),
        StarterProgram(
            "handstand", R.string.starter_handstand_name, R.string.starter_handstand_for, StarterLevel.MEDIUM, TrainingGoal.SKILLS, 2..5,
            listOf(
                day(
                    one("wrist_prep.floor_press"),
                    one("vpush.wall_hold", "vpush.pike_hold"),
                    one("handstand.crow"),
                    one("vpush.pike"),
                    one("core.hollow_tuck"),
                ),
            ),
            inverted = true,
        ),
        StarterProgram(
            "strong", R.string.starter_strong_name, R.string.starter_strong_for, StarterLevel.HARD, TrainingGoal.STRENGTH, 2..4,
            listOf(
                day(
                    one("push.archer"),
                    one("pull.full", "row.feet_elevated", "floor_pull.lat_pull"),
                    one("squat.shrimp"),
                    one("vpush.elevated_pike", "vpush.pike"),
                    one("standing_hinge.single"),
                    one("core.hollow"),
                ),
            ),
        ),
        StarterProgram(
            "skills", R.string.starter_skills_name, R.string.starter_skills_for, StarterLevel.HARD, TrainingGoal.SKILLS, 2..4,
            listOf(
                day(
                    one("wrist_prep.circles"),
                    one("planche.lean"),
                    one("front_lever.tuck", "core.hollow"),
                    one("l_sit.tuck"),
                    one("handstand.kick_up"),
                ),
            ),
            needs = setOf(Equipment.PULL_UP_BAR),
            pullUps = 5..Int.MAX_VALUE,
            inverted = true,
        ),
        StarterProgram(
            "morning", R.string.starter_morning_name, R.string.starter_morning_for, StarterLevel.EASY, TrainingGoal.MOBILITY, 1..7,
            listOf(
                day(
                    one("mobility_prep_upper.cat_cow"),
                    one("mobility_prep_upper.arm_circles"),
                    one("mobility_prep_lower.hip_circles"),
                    one("mobility_prep_lower.lunge_rotation"),
                ),
            ),
        ),
        StarterProgram(
            "desk", R.string.starter_desk_name, R.string.starter_desk_for, StarterLevel.EASY, TrainingGoal.MOBILITY, 1..7,
            listOf(
                day(
                    one("neck_prep.turn"),
                    one("neck_prep.chin_tuck"),
                    one("mobility_prep_upper.scapular_pushup"),
                    one("stretch_upper.side_reach"),
                    one("wrist_prep.circles"),
                ),
            ),
            extra = true,
        ),
    )

    /**
     * The first step of [slot] that is offered and fits what is owned. An unset profile counts as owning
     * nothing, so a starter never asks a newcomer for a pull-up bar; the last step always fits.
     */
    fun resolve(slot: List<String>, owned: Set<Equipment>?): CatalogueStep {
        val have = owned ?: emptySet()
        val steps = slot.map { requireNotNull(Catalogue.step(it)) { "unknown catalogue step $it" } }
        return steps.firstOrNull { !it.retired && EquipmentFit.fits(it, have) } ?: steps.last()
    }

    /** The steps of [day] as the starter has them, for the equipment owned. */
    fun ownSteps(day: StarterDay, owned: Set<Equipment>?): List<List<CatalogueStep>> = day.items.map { item -> item.slots.map { resolve(it, owned) } }

    /**
     * The steps of [day], in its shape, moved to where the user stands in [progress]. A slot keeps the
     * starter's own step when none of its chains was trained, or when the day already holds the new step.
     */
    fun atYourStep(day: StarterDay, owned: Set<Equipment>?, progress: List<ChainProgress>): List<List<CatalogueStep>> {
        val trained = progress.filter { it.lastSession != null }.associateBy { it.chain.id }
        return moved(day, owned) { chainId, _ -> trained[chainId]?.let { yourStep(it, owned) } }
    }

    /**
     * A day of [starter] for someone who told the welcome guide their [best] sets and has trained nothing here yet.
     * An easy workout stays easy whatever they answered, and the gentle one never gets harder.
     */
    fun atPlacedStep(starter: StarterProgram, day: StarterDay, owned: Set<Equipment>?, best: Map<String, Int>): List<List<CatalogueStep>> {
        val placed = Placement.steps(best).associateBy { it.chainId }
        return moved(day, owned) { chainId, own ->
            val hardest = when {
                starter.id == GENTLE -> own.difficulty
                starter.level == StarterLevel.EASY -> HARDEST_EASY
                else -> Int.MAX_VALUE
            }
            placed[chainId]?.let { upTo(it, owned ?: emptySet(), hardest) }
        }
    }

    private fun moved(day: StarterDay, owned: Set<Equipment>?, stepIn: (chainId: String, own: CatalogueStep) -> CatalogueStep?): List<List<CatalogueStep>> {
        val taken = day.items.flatMap { it.slots }.map { resolve(it, owned) }.toMutableSet()
        return day.items.map { item ->
            item.slots.map { slot ->
                val own = resolve(slot, owned)
                // Only chains the starter prefers to its own choice, then that one: never a lesser alternative.
                slot.take(slot.indexOf(own.id) + 1)
                    .firstNotNullOfOrNull { id -> stepIn(Catalogue.step(id)!!.chainId, own) }
                    ?.takeIf { taken.add(it) } ?: own
            }
        }
    }

    /**
     * The step being worked, or the next one once its standard is met, as suggestions have it; an easier
     * one when that needs something not owned. With no profile, what the trained step needs is at hand.
     */
    private fun yourStep(progress: ChainProgress, owned: Set<Equipment>?): CatalogueStep? =
        upTo(progress.next?.takeIf { progress.mastered } ?: progress.step, owned ?: progress.step.equipment)

    /** [target], or the nearest easier step of its chain that can be done with [have] and is no harder than [hardest]. */
    private fun upTo(target: CatalogueStep, have: Set<Equipment>, hardest: Int = Int.MAX_VALUE): CatalogueStep? {
        val steps = Catalogue.chain(target.chainId)!!.steps
        return steps.take(steps.indexOf(target) + 1).lastOrNull { !it.retired && it.difficulty <= hardest && EquipmentFit.fits(it, have) }
    }
}
