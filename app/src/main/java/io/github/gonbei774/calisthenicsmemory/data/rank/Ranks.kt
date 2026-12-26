package io.github.gonbei774.calisthenicsmemory.data.rank

import io.github.gonbei774.calisthenicsmemory.data.review.MovementFamily

/** Ranks, lowest first; [from] is the score, out of 100, where each begins. */
enum class Rank(val from: Int) {
    UNRANKED(0), F(1), E(12), D(25), C(40), B(55), A(70), S(88);

    val next: Rank? get() = entries.getOrNull(ordinal + 1)

    companion object {
        fun of(score: Int): Rank = entries.last { score >= it.from }
    }
}

/** A family's rank, or the overall one. */
data class RankScore(val score: Int) {
    val rank: Rank get() = Rank.of(score)
}

data class RankCard(val overall: RankScore, val families: Map<MovementFamily, RankScore>)

/**
 * Ranks show skill, not hours. A family's score is the difficulty of the hardest step mastered in each of
 * its three best chains, against the three hardest it has: one party trick is not enough, but nobody has
 * to train every chain either. The overall rank is the average of the four, so a skipped leg day shows.
 * A standard once met stays met, so easier training never costs a rank; only deleting the workouts or the exercise does.
 */
object Ranks {
    private const val BEST_CHAINS = 3

    /** Backbends, listed with the hinges but trained for flexibility: they say little about how strong someone's legs are. */
    private val unranked = setOf("bridge")

    /** Conditioning, mobility and balance have a tree but no rank: they support skills, they are not a contest. */
    val families = listOf(MovementFamily.PUSH, MovementFamily.PULL, MovementFamily.LEGS, MovementFamily.CORE)

    fun card(progress: Map<String, SkillProgress>): RankCard {
        val scores = families.associateWith { RankScore(score(it, progress)) }
        // Rounded up, so the very first step mastered already gives a rank.
        val overall = (scores.values.sumOf { it.score } + families.size - 1) / families.size
        return RankCard(RankScore(overall), scores)
    }

    private fun score(family: MovementFamily, progress: Map<String, SkillProgress>): Int {
        val chains = SkillTrees.chains(family).filter { it.id !in unranked }
        fun best(difficulties: List<Int>) = difficulties.sortedDescending().take(BEST_CHAINS).sum()
        val most = best(chains.map { chain -> chain.steps.maxOf { it.difficulty } })
        val mine = best(chains.map { chain -> chain.steps.filter { progress[it.id]?.masteredOn != null }.maxOfOrNull { it.difficulty } ?: 0 })
        return if (most == 0) 0 else mine * 100 / most
    }
}
