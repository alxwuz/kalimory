package io.github.gonbei774.calisthenicsmemory.ui.screens.rank

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onRoot
import com.github.takahirom.roborazzi.captureRoboImage
import io.github.gonbei774.calisthenicsmemory.data.Exercise
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import io.github.gonbei774.calisthenicsmemory.data.rank.Gains
import io.github.gonbei774.calisthenicsmemory.data.rank.Standing
import io.github.gonbei774.calisthenicsmemory.data.review.MovementFamily
import io.github.gonbei774.calisthenicsmemory.data.v2.HistorySet
import io.github.gonbei774.calisthenicsmemory.data.v2.HistorySource
import io.github.gonbei774.calisthenicsmemory.ui.theme.CalisthenicsMemoryTheme
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.ParameterizedRobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

/** Made-up training: the easier half of the push, pull, squat and core chains met, and one more step begun. */
internal object RankSamples {
    private val met = listOf("push.full", "push.diamond", "vpush.pike", "dip.full", "pull.full", "row.full", "squat.full", "hinge.bridge", "core.plank", "leg_raise.hanging_knee")
    private val begun = listOf("push.archer", "planche.lean", "pull.chin")
    private val steps = (met + begun).mapNotNull(Catalogue::step)
    val exercises = steps.mapIndexed { i, step -> Exercise(id = i + 1L, name = step.id, type = "Dynamic", catalogId = step.id) }

    val history = steps.flatMapIndexed { i, step ->
        val done = step.id in met
        List(if (done) step.moveOn.sets else 2) { set(i + 1L, step.moveOn.value, "2026-03-0${1 + i % 9}", it + 1, session = if (step.id == "push.diamond") 2 else 1) }
    }

    private fun set(exercise: Long, value: Int, date: String, number: Int, session: Long) =
        HistorySet(HistorySource.V2, null, emptyList(), exercise, date, "08:00", number, value, null, "", null, null, null, workoutSessionId = session)

    val standing = Standing.of(exercises, history, emptyList())
    val new = Standing.of(emptyList(), emptyList(), emptyList())
    val gains = Gains.of(2, exercises, history, emptyList())
}

/** Golden images of the rank card, a workout's gains and the skill tree. Update with `./gradlew recordRoborazziDebug`. */
@RunWith(ParameterizedRobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w360dp-h740dp-xhdpi")
class RankScreenshotTest(private val dark: Boolean) {
    @get:Rule
    val compose = createComposeRule()

    private fun snap(name: String, content: @Composable () -> Unit) {
        compose.setContent {
            CalisthenicsMemoryTheme(darkTheme = dark) { Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) { content() } }
        }
        compose.waitForIdle()
        compose.onRoot().captureRoboImage("src/test/screenshots/Rank${name}_${if (dark) "dark" else "light"}.png")
    }

    @Test fun cards() = snap("Cards") {
        Column(Modifier.padding(Spacing.l), verticalArrangement = Arrangement.spacedBy(Spacing.l)) {
            StandingCard(RankSamples.standing) {}
            GainsCard(RankSamples.gains)
        }
    }

    @Test fun newcomer() = snap("New") { Column(Modifier.padding(Spacing.l)) { StandingCard(RankSamples.new) {} } }

    @Test fun tree() = snap("Tree") { SkillTreePage(RankSamples.standing, MovementFamily.PUSH, {}, {}) {} }

    @Test fun treeFromTheStart() = snap("TreeNew") { SkillTreePage(RankSamples.new, MovementFamily.PULL, {}, {}) {} }

    @Test fun treeInArabicAtLargeText() {
        RuntimeEnvironment.setQualifiers("+ar")
        RuntimeEnvironment.setFontScale(1.5f)
        try {
            snap("TreeArabic") { SkillTreePage(RankSamples.standing, MovementFamily.PUSH, {}, {}) {} }
        } finally {
            RuntimeEnvironment.setFontScale(1f)
        }
    }

    companion object {
        @JvmStatic
        @ParameterizedRobolectricTestRunner.Parameters(name = "dark={0}")
        fun themes() = listOf(false, true).map { arrayOf<Any>(it) }
    }
}
