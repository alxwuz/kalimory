package io.github.gonbei774.calisthenicsmemory.data.motion

import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlinx.serialization.json.Json
import java.io.File
import kotlin.math.abs

/** Every step of the catalogue has an animation, and the figure stays in one piece all the way through it. */
class ExerciseMotionTest {
    private val motions = ExerciseMotions.parse(File("src/main/res/raw/exercise_motions.json").let { if (it.exists()) it else File("app/${it.path}") }.readText())
    private fun gap(a: Vec, b: Vec) = (a - b).length
    private fun moments(m: ExerciseMotion) = if (m.duration <= 0) listOf(m.still) else List(60) { m.at(m.duration * it / 60) }

    @Test fun `every step has its own animation and no other exists`() {
        assertEquals(Catalogue.chains.flatMap { it.steps }.map { it.id }.toSet(), motions.keys)
        val same = motions.entries.groupBy { (_, m) -> Triple(m.facing, m.poses, m.props) }.values.filter { it.size > 1 }.map { group -> group.map { it.key } }
        assertTrue("These look exactly alike: $same", same.isEmpty())
    }

    /** The samples come from scripts/motion/rig.py, which the poses are checked with. */
    @Test fun `the app moves the figure exactly as the preview does`() {
        val samples = Json.decodeFromString<Map<String, List<List<Float>>>>(javaClass.getResource("/exercise_motion_samples.json")!!.readText())
        assertEquals(motions.keys, samples.keys)
        motions.forEach { (id, m) ->
            listOf(0.37, 0.71).zip(samples.getValue(id)).forEach { (part, wanted) ->
                val j = m.at((m.duration * part).toLong())
                val drawn = (listOf(j.hip, j.neck, j.head) + (j.arms + j.legs).flatMap { listOf(it.joint, it.end) } + j.toes).flatMap { listOf(it.x, it.y, it.z) }
                wanted.zip(drawn).forEachIndexed { i, (a, b) -> assertEquals("$id at $part, number $i", a, b, 0.4f) }
            }
        }
    }

    @Test fun `a hold is one moment, and nothing else changes`() = motions.forEach { (id, m) ->
        for (t in 0 until m.duration step 97) {
            val settled = m.settled(t)
            assertTrue("$id at $t: $settled", settled in 0..t)
            m.at(t).corners.zip(m.at(settled).corners) { a, b -> assertEquals("$id at $t", 0f, gap(a, b), 0.001f) }
        }
    }

    @Test fun `what crosses the floor does not slide on it`() {
        val crossing = motions.filterValues { it.travel != 0f }
        assertTrue("$crossing", crossing.keys.containsAll(listOf("lunge.walking", "crawl.forward", "crawl.leopard")))
        crossing.forEach { (id, m) ->
            var before: Joints? = null
            for (t in 0 until m.duration step 16) {
                val now = m.at(t)
                // On the ground, a hand goes back exactly as far as the camera goes on.
                before?.let { last ->
                    val on = m.along(t) - m.along(t - 16)
                    for (i in 0..1) if (now.arms[i].end.y < 2.1f && last.arms[i].end.y < 2.1f) assertEquals("$id at $t", last.arms[i].end.x - on, now.arms[i].end.x, 0.05f)
                }
                before = now
            }
            // The last moment runs into the first.
            assertTrue("$id: the loop jumps", m.at(m.duration - 1).corners.zip(m.at(0).corners) { a, b -> gap(a, b) }.max() < 1f)
        }
    }

    @Test fun `hands step up to a wall and never slide`() = listOf("handstand.wall_walk", "vpush.wall_hold", "vpush.wall_negative").forEach { id ->
        val m = motions.getValue(id)
        (0 until m.duration step 16).map(m::at).zipWithNext { last, now ->
            for (i in 0..1) if (now.arms[i].end.y < 2.5f && last.arms[i].end.y < 2.5f) assertEquals(id, last.arms[i].end.x, now.arms[i].end.x, 0.3f)
        }
    }

    @Test fun `limbs keep their length all the way through`() = motions.forEach { (id, m) ->
        moments(m).forEach { j ->
            val bones = j.arms.flatMap { listOf(28f to gap(it.root, it.joint), 27f to gap(it.joint, it.end)) } + j.legs.flatMap { listOf(42f to gap(it.root, it.joint), 41f to gap(it.joint, it.end)) }
            bones.forEach { (length, drawn) -> assertEquals(id, length, drawn, 0.1f) }
        }
    }

    @Test fun `nothing jumps or sinks into the floor`() = motions.forEach { (id, m) ->
        if (m.duration > 0) {
            val frames = List((m.duration / 16).toInt()) { m.at(it * 16L) }
            frames.zipWithNext { a, b -> assertTrue("$id: the hip jumps", gap(a.hip, b.hip) < 12f); assertTrue("$id: the head jumps", gap(a.head, b.head) < 16f) }
        }
        if (m.floor) moments(m).forEach { j ->
            val low = (j.arms.flatMap { listOf(it.joint, it.end) } + j.legs.flatMap { listOf(it.joint, it.end) } + j.hip).minOf { it.y }
            assertTrue("$id: ${abs(low)} under the floor", low > -9f)
        }
    }

    @Test fun `a repetition lasts a believable time`() = motions.forEach { (id, m) ->
        assertTrue("$id: ${m.duration} ms", m.duration == 0L || m.duration in 400..16_000)
    }
}
