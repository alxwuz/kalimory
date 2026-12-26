package io.github.gonbei774.calisthenicsmemory.data.motion

import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import kotlin.math.abs
import kotlin.math.hypot

/** Every step of the catalogue has an animation, and the figure stays in one piece all the way through it. */
class ExerciseMotionTest {
    private val motions = ExerciseMotions.parse(File("src/main/res/raw/exercise_motions.json").let { if (it.exists()) it else File("app/${it.path}") }.readText())
    private fun gap(a: Point, b: Point) = hypot(a.x - b.x, a.y - b.y)
    private fun moments(m: ExerciseMotion) = if (m.duration <= 0) listOf(m.still) else List(60) { m.at(m.duration * it / 60) }

    @Test fun `every step has its own animation and no other exists`() {
        assertEquals(Catalogue.chains.flatMap { it.steps }.map { it.id }.toSet(), motions.keys)
        val same = motions.entries.groupBy { (_, m) -> Triple(m.facing, m.poses, m.props) }.values.filter { it.size > 1 }.map { group -> group.map { it.key } }
        assertTrue("These look exactly alike: $same", same.isEmpty())
    }

    @Test fun `limbs never stretch, and keep their length in every key pose`() = motions.forEach { (id, m) ->
        fun bones(j: Joints) = j.arms.flatMap { listOf(28f to gap(it.shoulder, it.elbow), 27f to gap(it.elbow, it.hand)) } +
            j.legs.flatMap { listOf(42f to gap(it.hip, it.knee), 41f to gap(it.knee, it.ankle)) }
        // A bend between 0 and 1 turns a limb toward us, which shortens it on purpose.
        m.poses.filter { p -> (p.elbows + p.knees).all { abs(it) == 1f } }.forEach { p -> bones(m.solve(p)).forEach { (length, drawn) -> assertEquals(id, length, drawn, 0.1f) } }
        moments(m).forEach { j -> bones(j).forEach { (length, drawn) -> assertTrue("$id: $drawn of $length", drawn < length + 0.1f) } }
    }

    @Test fun `nothing jumps or sinks into the floor`() = motions.forEach { (id, m) ->
        if (m.duration > 0) {
            val frames = List((m.duration / 16).toInt()) { m.at(it * 16L) }
            frames.zipWithNext { a, b -> assertTrue("$id: the hip jumps", gap(a.hip, b.hip) < 12f); assertTrue("$id: the head jumps", gap(a.head, b.head) < 16f) }
        }
        if (m.floor) moments(m).forEach { j ->
            val low = (j.arms.flatMap { listOf(it.elbow, it.hand) } + j.legs.flatMap { listOf(it.knee, it.ankle) } + j.hip).minOf { it.y }
            assertTrue("$id: ${abs(low)} under the floor", low > -9f)
        }
    }

    @Test fun `a repetition lasts a believable time`() = motions.forEach { (id, m) ->
        assertTrue("$id: ${m.duration} ms", m.duration == 0L || m.duration in 400..14_000)
    }
}
