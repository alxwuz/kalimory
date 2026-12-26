package io.github.gonbei774.calisthenicsmemory.data.rank

import io.github.gonbei774.calisthenicsmemory.data.Exercise
import io.github.gonbei774.calisthenicsmemory.data.IntervalRecord
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueStep
import io.github.gonbei774.calisthenicsmemory.data.review.MovementFamily
import io.github.gonbei774.calisthenicsmemory.data.v2.DeletedExercise
import io.github.gonbei774.calisthenicsmemory.data.v2.ExerciseKind
import io.github.gonbei774.calisthenicsmemory.data.v2.HistorySet
import io.github.gonbei774.calisthenicsmemory.data.v2.HistorySource
import io.github.gonbei774.calisthenicsmemory.data.v2.IntervalHistoryItem
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** XP, levels, ranks and the skill tree, from the library and the history alone. */
class RankTest {
    private val steps = Catalogue.chains.flatMap { it.steps }
    private fun step(id: String) = Catalogue.step(id)!!
    private fun exercise(step: CatalogueStep, targetSets: Int? = null, targetValue: Int? = null) = Exercise(
        id = steps.indexOf(step) + 1L, name = step.id, type = if (step.kind == ExerciseKind.ISOMETRIC) "Isometric" else "Dynamic",
        targetSets = targetSets, targetValue = targetValue, catalogId = step.id,
    )

    private fun sets(step: CatalogueStep, count: Int, value: Int, date: String = "2026-09-01", warmUp: Boolean = false, assistance: Int? = null, session: Long? = null) = List(count) {
        HistorySet(HistorySource.V2, null, emptyList(), steps.indexOf(step) + 1L, date, "08:00", it + 1, value, null, "", null, null, assistance, workoutSessionId = session, warmUp = warmUp)
    }

    private fun met(step: CatalogueStep, date: String = "2026-09-01", session: Long? = null) = sets(step, step.moveOn.sets, step.moveOn.value, date, session = session)
    private fun full(step: CatalogueStep) = Experience.fullSetXp(step.difficulty)
    private fun oneSet(step: CatalogueStep, value: Int) = Experience.setXp(exercise(step), sets(step, 1, value).single())
    private fun standing(steps: List<CatalogueStep>, history: List<HistorySet>) = Standing.of(steps.map { exercise(it) }, history, emptyList())
    private fun masteredAll(steps: List<CatalogueStep>) = standing(steps, steps.flatMap { met(it) })

    @Test fun `nothing trained is level 1 without a rank`() {
        val new = standing(emptyList(), emptyList())
        assertEquals(0, new.xp)
        assertEquals(LevelProgress(1, 0, 100), new.level)
        assertEquals(Rank.UNRANKED, new.ranks.overall.rank)
    }

    @Test fun `levels ask for 50 XP more each time`() {
        assertEquals(LevelProgress(1, 99, 100), Experience.level(99))
        assertEquals(LevelProgress(2, 0, 150), Experience.level(100))
        assertEquals(LevelProgress(3, 0, 200), Experience.level(250))
    }

    @Test fun `a harder step earns more, a short set its share`() {
        val easy = step("push.wall")
        val hard = step("push.one_arm")
        assertTrue(oneSet(hard, hard.working.value) > oneSet(easy, easy.working.value))
        assertEquals(full(easy), oneSet(easy, easy.working.value * 5))
        assertEquals(full(easy) / 2, oneSet(easy, easy.working.value / 2))
        assertEquals(0, oneSet(easy, 0))
        assertEquals(1, oneSet(easy, 1))
    }

    @Test fun `help and the stronger side earn no extra`() {
        val pull = step("pull.full")
        assertEquals(full(pull) / 2, Experience.setXp(exercise(pull), sets(pull, 1, pull.working.value, assistance = 10_000).single()))
        val uneven = sets(pull, 1, pull.working.value).single().copy(valueLeft = 0)
        assertEquals(0, Experience.setXp(exercise(pull), uneven))
    }

    @Test fun `deleting an exercise never earns XP`() {
        val wall = step("push.wall")
        val history = sets(wall, 5, wall.working.value)
        val deleted = history.map { it.copy(exerciseId = -5) }
        assertTrue(Standing.of(emptyList(), deleted, emptyList()).xp in 1..standing(listOf(wall), history).xp)
    }

    @Test fun `adding a deleted step again brings its rank and XP back`() {
        listOf("push.wall", "core.plank").map(::step).forEach { step ->
            val deleted = met(step).map { it.copy(exerciseId = DeletedExercise.idOf(step.id, step.kind)) }
            assertEquals(Rank.UNRANKED, Standing.of(emptyList(), deleted, emptyList()).ranks.overall.rank)
            assertEquals(standing(listOf(step), met(step)), standing(listOf(step), deleted))
        }
    }

    @Test fun `intervals earn XP up to a daily cap`() {
        fun run(date: String, rounds: Int) = IntervalHistoryItem(
            IntervalRecord(programName = "Tabata", date = date, time = "08:00", workSeconds = 20, restSeconds = 10, rounds = rounds, roundRestSeconds = 0,
                completedRounds = rounds, completedExercisesInLastRound = 2, exercisesJson = """["A","B"]"""),
        )
        assertEquals(8 * 5, Standing.of(emptyList(), emptyList(), listOf(run("2026-09-01", 4))).xp)
        val capped = Experience.INTERVALS_PER_DAY * 5
        assertEquals(2 * capped, Standing.of(emptyList(), emptyList(), listOf(run("2026-09-01", 30), run("2026-09-01", 30), run("2026-09-02", 30))).xp)
    }

    @Test fun `the first step mastered already gives an overall rank`() {
        assertEquals(Rank.F, masteredAll(listOf(step("push.wall"))).ranks.overall.rank)
    }

    @Test fun `warm-ups earn nothing and a day's sets are capped`() {
        val push = step("push.full")
        assertEquals(0, standing(listOf(push), sets(push, 3, push.working.value, warmUp = true)).xp)
        val capped = standing(listOf(push), sets(push, 30, push.working.value)).xp
        assertEquals(Experience.SETS_PER_DAY * full(push), capped)
    }

    @Test fun `mastery pays once`() {
        val push = step("push.full")
        val once = standing(listOf(push), met(push))
        val twice = standing(listOf(push), met(push) + met(push, "2026-09-03"))
        assertEquals(push.moveOn.sets * full(push) + Experience.masteryXp(push), once.xp)
        assertEquals(once.xp + push.moveOn.sets * full(push), twice.xp)
    }

    @Test fun `mastery takes the catalogue's standard, unassisted, whatever target the user set`() {
        val pull = step("pull.full")
        val lowered = Standing.of(listOf(exercise(pull, 1, 1)), sets(pull, 1, 1), emptyList())
        assertTrue(lowered.mastered.isEmpty())
        val banded = standing(listOf(pull), sets(pull, pull.moveOn.sets, pull.moveOn.value, assistance = 10_000))
        assertTrue(banded.mastered.isEmpty())
        assertEquals(setOf(pull.id), standing(listOf(pull), met(pull)).mastered)
    }

    @Test fun `ranks run from the first step to every skill`() {
        assertEquals(Rank.F, Rank.of(1))
        assertEquals(Rank.S, Rank.of(100))
        val all = masteredAll(steps.filter { Catalogue.chain(it.chainId)!!.progression })
        Ranks.families.forEach { assertEquals(it.name, 100, all.ranks.families.getValue(it).score) }
        assertNull(all.ranks.overall.rank.next)
    }

    @Test fun `one great skill is not a high rank`() {
        val planche = masteredAll(listOf(Catalogue.chain("planche")!!.steps.last())).ranks
        assertTrue(planche.families.getValue(MovementFamily.PUSH).rank < Rank.C)
        assertTrue(planche.overall.rank <= Rank.F)
    }

    @Test fun `a rank stays after easier training`() {
        val push = step("push.full")
        val before = standing(listOf(push), met(push)).ranks
        assertEquals(before, standing(listOf(push), met(push) + sets(push, 1, 1, "2026-10-01")).ranks)
    }

    @Test fun `every line in every tree runs downward and every node has its own place`() {
        MovementFamily.entries.forEach { family ->
            val tree = SkillTrees.tree(family, emptyMap())
            val byId = tree.nodes.associateBy { it.step.id }
            tree.edges.forEach { assertTrue("$family: $it", byId.getValue(it.to).row > byId.getValue(it.from).row) }
            assertEquals(tree.nodes.size, tree.nodes.map { it.row to it.column }.toSet().size)
            assertEquals(SkillTrees.chains(family).toSet(), tree.chains.toSet())
        }
    }

    @Test fun `states follow the history`() {
        val push = Catalogue.chain("push")!!.steps
        val done = step("push.full")
        val next = push[push.indexOf(done) + 1]
        val history = met(done) + sets(next, 1, next.moveOn.value)
        val skills = SkillTrees.progress(listOf(exercise(done), exercise(next)), history)
        val states = SkillTrees.tree(MovementFamily.PUSH, skills).nodes.associate { it.step.id to it.state }
        assertEquals(SkillState.PASSED, states["push.wall"])
        assertEquals(SkillState.MASTERED, states[done.id])
        assertEquals(SkillState.IN_PROGRESS, states[next.id])
        assertEquals(SkillState.AHEAD, states[push.last().id])
        assertEquals(100 / next.moveOn.sets, skills.getValue(next.id).percent)
    }

    @Test fun `a step waits for what it builds on, in any family`() {
        val muscleUp = Catalogue.chain("muscle_up")!!.steps.first { it.prerequisites.isNotEmpty() }
        fun state(vararg done: CatalogueStep) = SkillTrees.tree(MovementFamily.PULL, masteredAll(done.toList()).skills).nodes.first { it.step == muscleUp }.state
        assertEquals(SkillState.AHEAD, state())
        val chain = Catalogue.chain("muscle_up")!!.steps
        val needed = muscleUp.prerequisites.map(::step) + listOfNotNull(chain.getOrNull(chain.indexOf(muscleUp) - 1))
        assertEquals(SkillState.READY, state(*needed.toTypedArray()))
    }

    @Test fun `gains are what this workout added`() {
        val push = step("push.full")
        val history = sets(push, 3, 5, "2026-08-30", session = 1) + met(push, session = 2)
        val gains = Gains.of(2, listOf(exercise(push)), history, emptyList())
        assertEquals(listOf(push), gains.mastered)
        assertEquals(push.moveOn.sets * full(push) + Experience.masteryXp(push), gains.xp)
        assertTrue(gains.levelUp)
        val again = Gains.of(3, listOf(exercise(push)), history + met(push, "2026-09-05", session = 3), emptyList())
        assertTrue(again.mastered.isEmpty())
        assertFalse(again.rankUp)
        assertEquals(push.moveOn.sets * full(push), again.xp)
    }
}
