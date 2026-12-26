package io.github.gonbei774.calisthenicsmemory.data.rank

import io.github.gonbei774.calisthenicsmemory.data.Exercise
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueStep
import io.github.gonbei774.calisthenicsmemory.data.v2.HistorySet
import io.github.gonbei774.calisthenicsmemory.data.v2.IntervalHistoryItem
import io.github.gonbei774.calisthenicsmemory.data.v2.countsAsWork

/** A level and how far into it: [into] of [needed] XP. */
data class LevelProgress(val level: Int, val into: Int, val needed: Int) {
    val fraction: Float get() = into.toFloat() / needed
}

/**
 * XP, worked out from the saved workouts every time and stored nowhere: editing or deleting a workout
 * corrects it, restoring a backup brings it back, and training from before this existed counts in full.
 */
object Experience {
    /** Sets of one exercise that earn XP in a day; more is fine, but it is not a way to level up. */
    const val SETS_PER_DAY = 8
    /** Intervals that earn XP in a day. */
    const val INTERVALS_PER_DAY = 20
    private const val INTERVAL_XP = 5
    private const val SET_XP = 5
    private const val XP_PER_DIFFICULTY = 2
    /** What an exercise outside the catalogue counts as, since the app cannot tell how hard it is. */
    private const val OWN_EXERCISE_DIFFICULTY = 3
    private const val MASTERY_XP = 50
    private const val FIRST_LEVEL = 100
    private const val LEVEL_STEP = 50

    /** A set of the step at its starting standard; [setXp] scales it down for a shorter one. */
    fun fullSetXp(step: CatalogueStep?): Int = SET_XP + XP_PER_DIFFICULTY * (step?.difficulty ?: OWN_EXERCISE_DIFFICULTY)

    /** Once, for the first time a step's standard is met. */
    fun masteryXp(step: CatalogueStep): Int = MASTERY_XP * step.difficulty

    /** One working set. A set short of the step's starting standard earns its share, at least 1. */
    internal fun setXp(step: CatalogueStep?, value: Int): Int {
        if (value <= 0) return 0
        val full = fullSetXp(step)
        val expected = step?.working?.value ?: return full
        return (full * value / expected).coerceIn(1, full)
    }

    fun total(exercises: List<Exercise>, history: List<HistorySet>, intervals: List<IntervalHistoryItem>, progress: Map<String, SkillProgress>): Int {
        val steps = exercises.associate { it.id to it.catalogId?.let(Catalogue::step) }
        val sets = history.filter { it.countsAsWork }.groupBy { it.exerciseId to it.date }.values.sumOf { day ->
            // The best sets count, whatever order they were done in.
            day.map { set -> setXp(steps[set.exerciseId], maxOf(set.valueRight, set.valueLeft ?: 0)) }.sortedDescending().take(SETS_PER_DAY).sum()
        }
        val interval = intervals.groupBy { it.record.date }.values.sumOf { day ->
            day.sumOf { it.completedSets }.coerceIn(0, INTERVALS_PER_DAY) * INTERVAL_XP
        }
        return sets + interval + progress.values.filter { it.masteredOn != null }.sumOf { masteryXp(it.step) }
    }

    /** Each level asks for a little more than the one before: 100 XP, then 150, 200 and so on. */
    fun level(xp: Int): LevelProgress {
        var level = 1
        var left = xp.coerceAtLeast(0)
        var needed = FIRST_LEVEL
        while (left >= needed) {
            left -= needed
            level++
            needed += LEVEL_STEP
        }
        return LevelProgress(level, left, needed)
    }
}

/** Everything the rank screens show, from one reading of the history. */
data class Standing(val xp: Int, val level: LevelProgress, val ranks: RankCard, val skills: Map<String, SkillProgress>) {
    val mastered: Set<String> get() = skills.values.filter { it.masteredOn != null }.map { it.step.id }.toSet()

    companion object {
        fun of(exercises: List<Exercise>, history: List<HistorySet>, intervals: List<IntervalHistoryItem>): Standing {
            val skills = SkillTrees.progress(exercises, history)
            val xp = Experience.total(exercises, history, intervals, skills)
            return Standing(xp, Experience.level(xp), Ranks.card(skills), skills)
        }
    }
}

/** What one workout changed. */
data class Gains(val before: Standing, val after: Standing) {
    val xp: Int get() = (after.xp - before.xp).coerceAtLeast(0)
    val levelUp: Boolean get() = after.level.level > before.level.level
    val rankUp: Boolean get() = after.ranks.overall.rank > before.ranks.overall.rank
    val mastered: List<CatalogueStep> get() = (after.mastered - before.mastered).mapNotNull(Catalogue::step)

    companion object {
        /** The standing with and without the workout [sessionId]. */
        fun of(sessionId: Long, exercises: List<Exercise>, history: List<HistorySet>, intervals: List<IntervalHistoryItem>) = Gains(
            before = Standing.of(exercises, history.filter { it.workoutSessionId != sessionId }, intervals.filter { it.v2SessionId != sessionId }),
            after = Standing.of(exercises, history, intervals),
        )
    }
}
