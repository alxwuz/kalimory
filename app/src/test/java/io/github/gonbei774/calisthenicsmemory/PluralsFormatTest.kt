package io.github.gonbei774.calisthenicsmemory

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/** Every plural formats for numbers that reach each of its forms, so no form is missing or throws. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
class PluralsFormatTest {
    private val numbers = listOf(0, 1, 2, 3, 5, 11, 21, 100, 1_000_000)
    private val plurals = R.plurals::class.java.fields.map { it.name to it.getInt(null) }

    private val resources get() = ApplicationProvider.getApplicationContext<Context>().resources

    @Test fun `every plural formats for every number`() {
        val failures = plurals.flatMap { (name, id) ->
            numbers.mapNotNull { n ->
                // Up to four arguments; a form uses the ones it needs.
                runCatching { resources.getQuantityString(id, n, n, n, n, n) }
                    .fold({ if (it.isBlank()) "$name($n): blank" else null }, { "$name($n): $it" })
            }
        }
        assertTrue(failures.joinToString("\n"), failures.isEmpty())
    }

    @Test fun `counts take the form of their number`() {
        fun sets(n: Int) = resources.getQuantityString(R.plurals.set_count, n, n)
        assertEquals("1 set", sets(1))
        assertEquals("2 sets", sets(2))
        fun recorded(n: Int) = resources.getQuantityString(R.plurals.sets_recorded, n, n)
        assertEquals("1 set recorded", recorded(1))
        assertEquals("2 sets recorded", recorded(2))
    }

    @Test fun `a target reads with the right forms for its sets and repetitions`() {
        // As targetText builds it: the set count and the repetitions, each in its own plural.
        fun target(sets: Int, reps: Int) = resources.getString(
            R.string.target_format,
            resources.getQuantityString(R.plurals.set_count, sets, sets),
            resources.getQuantityString(R.plurals.target_reps, reps, reps),
        )
        assertEquals("3 sets\u00a0×\u00a01 rep", target(3, 1))
        assertEquals("1 set\u00a0×\u00a012 reps", target(1, 12))
    }

    @Test fun `the share preview keeps the space before the auto-included count`() {
        // Compiled resources lose their outer spaces, so the space has to come from the join.
        val preview = resources.getString(
            R.string.share_preview_total_with_auto,
            resources.getString(R.string.share_preview_total_exercises, 5),
            resources.getQuantityString(R.plurals.share_preview_auto_included, 2, 2),
        )
        assertEquals("Total exercises: 5 (2 auto-included)", preview)
    }
}
