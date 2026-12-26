package io.github.gonbei774.calisthenicsmemory.data.rank

import io.github.gonbei774.calisthenicsmemory.data.Exercise
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueChain
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueStep
import io.github.gonbei774.calisthenicsmemory.data.progression.Progressions
import io.github.gonbei774.calisthenicsmemory.data.progression.StepSession
import io.github.gonbei774.calisthenicsmemory.data.review.MovementFamily
import io.github.gonbei774.calisthenicsmemory.data.review.family
import io.github.gonbei774.calisthenicsmemory.data.v2.HistorySet

/** How a step looks in the tree. It describes; it never locks: every step can be opened and trained. */
enum class SkillState {
    /** Its standard was met. */
    MASTERED,

    /** Not logged as met, but a harder step of the same chain was. */
    PASSED,

    /** Trained, standard not met yet. */
    IN_PROGRESS,

    /** Not trained yet, and everything it builds on is behind you. */
    READY,

    AHEAD,
}

/**
 * What the history says about one step. [percent] is the closest any session came to the standard.
 * The catalogue's own standard counts, not the exercise's editable target, so a rank means the same for everyone.
 */
data class SkillProgress(val step: CatalogueStep, val percent: Int, val masteredOn: String?)

/** A step's place in its family's tree: [column] is its chain, [row] how many steps come before it on the longest way there. */
data class TreeNode(val step: CatalogueStep, val column: Int, val row: Int, val state: SkillState, val percent: Int)

/** A line from a step to one it leads to; [across] when it joins two chains. */
data class TreeEdge(val from: String, val to: String, val across: Boolean)

data class SkillTree(val chains: List<CatalogueChain>, val nodes: List<TreeNode>, val edges: List<TreeEdge>) {
    val rows: Int get() = (nodes.maxOfOrNull { it.row } ?: -1) + 1
    val done: Int get() = nodes.count { it.state == SkillState.MASTERED || it.state == SkillState.PASSED }
}

/** The catalogue drawn as trees, one per movement family. Pure functions of the library and the history. */
object SkillTrees {
    /** Progress on every step trained, by step id. A step taken out of the library loses its link, and its progress with it. */
    fun progress(exercises: List<Exercise>, history: List<HistorySet>): Map<String, SkillProgress> {
        val byExercise = history.groupBy { it.exerciseId }
        return exercises.filter { it.catalogId != null }.groupBy { it.catalogId!! }.mapNotNull { (id, linked) ->
            val step = Catalogue.step(id) ?: return@mapNotNull null
            val sessions = linked
                .flatMap { Progressions.sessions(byExercise[it.id].orEmpty(), it.laterality == "Unilateral") }
                .sortedWith(compareBy({ it.date }, { it.time }))
            if (sessions.isEmpty()) null else id to of(step, sessions)
        }.toMap()
    }

    private fun of(step: CatalogueStep, sessions: List<StepSession>) = SkillProgress(
        step,
        percent = sessions.maxOf { Progressions.percentOf(it, step.moveOn) },
        masteredOn = sessions.firstOrNull { Progressions.meets(it, step.moveOn) }?.date,
    )

    /** The ladders of [family]; warm-ups and stretching groups have no order to climb, so they are not in a tree. */
    fun chains(family: MovementFamily): List<CatalogueChain> =
        Catalogue.chains.filter { it.progression && it.pattern.family() == family }

    fun tree(family: MovementFamily, progress: Map<String, SkillProgress>): SkillTree {
        val chains = ordered(chains(family))
        val rows = rows(chains)
        val behind = chains.flatMap { chain ->
            val top = chain.steps.indexOfLast { progress[it.id]?.masteredOn != null }
            chain.steps.take(top + 1).map { it.id }
        }.toSet()
        val nodes = chains.flatMapIndexed { column, chain ->
            chain.steps.mapIndexedNotNull { index, step ->
                if (step.retired) return@mapIndexedNotNull null
                val own = progress[step.id]
                val state = when {
                    own?.masteredOn != null -> SkillState.MASTERED
                    step.id in behind -> SkillState.PASSED
                    own != null -> SkillState.IN_PROGRESS
                    (index == 0 || chain.steps[index - 1].id in behind) && step.prerequisites.all { isBehind(it, progress) } -> SkillState.READY
                    else -> SkillState.AHEAD
                }
                TreeNode(step, column, rows.getValue(step.id), state, own?.percent ?: 0)
            }
        }
        val shown = nodes.map { it.step.id }.toSet()
        val edges = chains.flatMap { chain ->
            chain.steps.filter { it.id in shown }.zipWithNext { a, b -> TreeEdge(a.id, b.id, across = false) } +
                chain.steps.filter { it.id in shown }.flatMap { step ->
                    step.prerequisites.filter { it in shown && Catalogue.step(it)?.chainId != chain.id }.map { TreeEdge(it, step.id, across = true) }
                }
        }
        return SkillTree(chains, nodes, edges)
    }

    /** Met, or passed by a harder step of its chain, in whatever family it is. */
    private fun isBehind(id: String, progress: Map<String, SkillProgress>): Boolean {
        val chain = Catalogue.step(id)?.let { Catalogue.chain(it.chainId) } ?: return true
        val index = chain.steps.indexOfFirst { it.id == id }
        return chain.steps.drop(index).any { progress[it.id]?.masteredOn != null }
    }

    /** Each step sits one row below everything it follows, so every line runs downward. */
    private fun rows(chains: List<CatalogueChain>): Map<String, Int> {
        val before = chains.flatMap { chain ->
            chain.steps.mapIndexed { i, step -> step.id to (listOfNotNull(chain.steps.getOrNull(i - 1)?.id) + step.prerequisites) }
        }.toMap()
        val rows = mutableMapOf<String, Int>()
        fun row(id: String, path: Set<String>): Int = rows.getOrPut(id) {
            check(id !in path) { "The catalogue's steps build on each other in a circle at $id" }
            before.getValue(id).filter { it in before }.maxOfOrNull { row(it, path + id) + 1 } ?: 0
        }
        before.keys.forEach { row(it, emptySet()) }
        return rows
    }

    /** A chain that grows out of another stands beside it, which keeps the lines between them short. */
    private fun ordered(chains: List<CatalogueChain>): List<CatalogueChain> {
        val ids = chains.map { it.id }.toSet()
        val parent = chains.associate { chain ->
            // Where the chain begins says what it grows out of; a prerequisite further up is only a helping hand.
            chain.id to chain.steps.take(2).firstNotNullOfOrNull { step ->
                step.prerequisites.mapNotNull { Catalogue.step(it)?.chainId }.firstOrNull { it in ids && it != chain.id }
            }
        }
        val placed = linkedSetOf<CatalogueChain>()
        fun place(chain: CatalogueChain) {
            if (!placed.add(chain)) return
            chains.filter { parent[it.id] == chain.id }.forEach(::place)
        }
        chains.filter { parent[it.id] == null }.forEach(::place)
        // Chains that only lead to each other have no root of their own.
        chains.forEach(::place)
        return placed.toList()
    }
}
