package io.github.gonbei774.calisthenicsmemory.data

import io.github.gonbei774.calisthenicsmemory.data.catalogue.Equipment
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Placement
import io.github.gonbei774.calisthenicsmemory.util.starterMinutes
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** Which ready-made workouts the welcome guide offers for its answers. */
class StarterSuggestionsTest {
    private val year = 2026
    private val bar = setOf(Equipment.PULL_UP_BAR)

    private fun answers(
        now: TrainingNow? = null, goal: TrainingGoal? = null, age: Int? = null, minutes: Int? = null, days: Int? = null, owned: Set<Equipment>? = null, push: Int? = null, pull: Int? = null,
    ) = GuideAnswers(TrainingProfile(age?.let { year - it }, now, goal, minutes, listOfNotNull(push?.let { "push" to it }, pull?.let { "pull" to it }).toMap()), days = days, owned = owned)

    private fun suggest(answers: GuideAnswers) =
        StarterSuggestions.forPerson(answers, year) { starter -> starter.days.maxOf { starterMinutes(StarterPrograms.ownSteps(it, answers.owned), 5) } }

    private fun first(answers: GuideAnswers) = suggest(answers).first().id

    @Test fun `with no answers it is the beginner full body`() = assertEquals("full_body", first(GuideAnswers()))

    @Test fun `the goal decides`() {
        assertEquals("low_impact", first(answers(TrainingNow.RARELY, TrainingGoal.FITNESS)))
        assertEquals("handstand", first(answers(TrainingNow.SOMETIMES, TrainingGoal.SKILLS)))
        assertEquals(TrainingGoal.MOBILITY, suggest(answers(goal = TrainingGoal.MOBILITY)).first().goal)
        assertEquals("strong", first(answers(TrainingNow.OFTEN, TrainingGoal.STRENGTH, push = 25)))
    }

    @Test fun `days a week choose between splits`() {
        assertEquals("superset", first(answers(TrainingNow.SOMETIMES, TrainingGoal.STRENGTH, days = 2)))
        assertTrue(first(answers(TrainingNow.SOMETIMES, TrainingGoal.STRENGTH, days = 4)) in setOf("ppl", "upper_lower"))
    }

    @Test fun `little time brings a short one`() = assertEquals("quick", first(answers(TrainingNow.RARELY, TrainingGoal.STRENGTH, minutes = 10)))

    @Test fun `a pull-up plan is offered only with a bar`() {
        val skills = answers(TrainingNow.SOMETIMES, TrainingGoal.SKILLS)
        assertTrue(suggest(skills).none { it.id == "first_pull_up" })
        assertTrue(suggest(skills.copy(owned = bar)).any { it.id == "first_pull_up" })
    }

    @Test fun `skills wait for the pull-ups and the age they need`() {
        val strong = answers(TrainingNow.OFTEN, TrainingGoal.SKILLS, push = 25, owned = bar)
        assertTrue(suggest(strong).none { it.id == "skills" })
        assertEquals("skills", first(answers(TrainingNow.OFTEN, TrainingGoal.SKILLS, push = 25, pull = 8, owned = bar)))
        assertTrue("already does pull-ups", suggest(answers(TrainingNow.SOMETIMES, TrainingGoal.SKILLS, pull = 3, owned = bar)).none { it.id == "first_pull_up" })
        assertTrue("no head-down work", suggest(answers(TrainingNow.OFTEN, TrainingGoal.SKILLS, push = 25, pull = 8, owned = bar, age = 70)).none { it.inverted })
    }

    @Test fun `the young, the older and those still far from it start lower`() {
        assertEquals(StarterLevel.HARD, StarterSuggestions.level(answers(TrainingNow.OFTEN, age = 30, push = 20), year))
        assertEquals(StarterLevel.MEDIUM, StarterSuggestions.level(answers(TrainingNow.OFTEN, age = 14, push = 20), year))
        assertEquals(StarterLevel.MEDIUM, StarterSuggestions.level(answers(TrainingNow.OFTEN, age = 70, push = 20), year))
        assertEquals(StarterLevel.MEDIUM, StarterSuggestions.level(answers(TrainingNow.OFTEN, push = 6), year))
        assertEquals("nothing said about push-ups", StarterLevel.MEDIUM, StarterSuggestions.level(answers(TrainingNow.OFTEN), year))
        assertEquals(StarterLevel.EASY, StarterSuggestions.level(answers(TrainingNow.OFTEN, push = Placement.NOT_YET), year))
        assertEquals("gentle", first(answers(TrainingNow.RARELY, TrainingGoal.FITNESS, age = 72)))
    }

    @Test fun `every set of answers gets three, none too hard or without its equipment`() {
        val starts = (TrainingNow.entries + null).flatMap { now -> (TrainingGoal.entries + null).map { now to it } }
        starts.forEach { (now, goal) ->
            for (age in listOf(null, 12, 30, 80)) for (minutes in listOf(null, 10, 45)) for (days in listOf(null, 1, 7)) for (owned in listOf(null, emptySet(), bar)) {
                val said = answers(now, goal, age, minutes, days, owned)
                val offered = suggest(said)
                assertEquals("$said", 3, offered.toSet().size)
                assertTrue("$said", offered.all { it.level <= StarterSuggestions.level(said, year) && owned.orEmpty().containsAll(it.needs) })
            }
        }
    }
}
