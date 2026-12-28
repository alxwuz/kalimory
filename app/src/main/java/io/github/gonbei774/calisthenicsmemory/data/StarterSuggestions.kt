package io.github.gonbei774.calisthenicsmemory.data

import io.github.gonbei774.calisthenicsmemory.data.catalogue.Placement

/**
 * Which ready-made workouts to offer someone, from what they said about themselves. A workout harder than their
 * level is never offered, nor one that needs equipment they do not have; the rest are ranked by goal, level, days
 * and time. Nothing is hidden: every workout stays in the full list.
 */
object StarterSuggestions {
    private const val YOUNGEST_FOR_FULL_LEVEL = 16
    private const val OLDEST_FOR_FULL_LEVEL = 64
    /** The hardest workouts wait until someone says they can do this many push-ups in one set. */
    private const val PUSH_UPS_FOR_HARD = 15
    /** An estimate may run this much over the time someone has. */
    private const val MINUTES_OVER = 5

    fun level(answers: GuideAnswers, year: Int): StarterLevel {
        val push = answers.best["push"] ?: 0
        val said = when (answers.profile.now) {
            TrainingNow.OFTEN -> StarterLevel.HARD
            TrainingNow.SOMETIMES -> StarterLevel.MEDIUM
            TrainingNow.RARELY, null -> StarterLevel.EASY
        }
        val shown = when {
            push == Placement.NOT_YET -> StarterLevel.EASY
            said == StarterLevel.HARD && push < PUSH_UPS_FOR_HARD -> StarterLevel.MEDIUM
            else -> said
        }
        val age = answers.profile.birthYear?.let { year - it }
        // The young and the older start one level lower: easy to go up from, hard to undo an injury.
        val gentler = age != null && (age < YOUNGEST_FOR_FULL_LEVEL || age > OLDEST_FOR_FULL_LEVEL)
        return if (gentler) StarterLevel.entries[(shown.ordinal - 1).coerceAtLeast(0)] else shown
    }

    /** The best matches first, at most [count]. [minutesOf] is the longest day of a workout, as the app estimates it. */
    fun forPerson(answers: GuideAnswers, year: Int, count: Int = 3, minutesOf: (StarterProgram) -> Int): List<StarterProgram> {
        val level = level(answers, year)
        val goal = answers.profile.goal ?: TrainingGoal.STRENGTH
        val age = answers.profile.birthYear?.let { year - it }
        val older = age != null && age > OLDEST_FOR_FULL_LEVEL
        val gentle = older && level == StarterLevel.EASY
        val pullUps = answers.best["pull"] ?: 0
        return StarterPrograms.all
            .filter { it.level <= level && answers.owned.orEmpty().containsAll(it.needs) && pullUps in it.pullUps && !(older && it.inverted) }
            .sortedByDescending { starter ->
                var score = 0
                if (starter.goal == goal) score += 6
                // The basics serve every goal, so they come before a workout for another one.
                if (starter.goal == TrainingGoal.STRENGTH) score += 1
                score -= 2 * (level.ordinal - starter.level.ordinal)
                if (starter.extra) score -= 3
                answers.days?.let { if (it in starter.daysAWeek) score += 2 }
                answers.profile.minutes?.let { score += if (minutesOf(starter) <= it + MINUTES_OVER) 2 else -3 }
                if (gentle && starter.id == StarterPrograms.GENTLE) score += 5
                score
            }
            .take(count)
    }
}
