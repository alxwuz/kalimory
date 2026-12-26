package io.github.gonbei774.calisthenicsmemory.ui.components.motion

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.unit.dp
import com.github.takahirom.roborazzi.captureRoboImage
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import io.github.gonbei774.calisthenicsmemory.ui.theme.CalisthenicsMemoryTheme
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.ParameterizedRobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

/** Golden images of the exercise figure: at work, and small as it stands in lists. */
@RunWith(ParameterizedRobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w360dp-h900dp-xhdpi")
class ExerciseFigureTest(private val dark: Boolean) {
    @get:Rule
    val compose = createComposeRule()

    @Test fun figure() {
        compose.setContent {
            CalisthenicsMemoryTheme(darkTheme = dark) {
                Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
                    Column(Modifier.padding(Spacing.l), verticalArrangement = Arrangement.spacedBy(Spacing.m)) {
                        listOf("push.full", "pull.full", "squat.pistol").forEach { ExerciseAnimation(Catalogue.step(it)!!) }
                        listOf(listOf("front_lever.full", "handstand.freestanding", "bridge.full", "l_sit.full", "human_flag.full"), listOf("lunge.cossack", "dip.full", "rollout.dragon", "planche.full", "muscle_up.full")).forEach { row ->
                            Row(horizontalArrangement = Arrangement.spacedBy(Spacing.m)) { row.forEach { ExerciseThumbnail(Catalogue.step(it)!!, Modifier.size(48.dp)) } }
                        }
                    }
                }
            }
        }
        compose.waitForIdle()
        compose.onRoot().captureRoboImage("src/test/screenshots/ExerciseFigure_${if (dark) "dark" else "light"}.png")
    }

    companion object {
        @JvmStatic
        @ParameterizedRobolectricTestRunner.Parameters(name = "dark={0}")
        fun themes() = listOf(false, true).map { arrayOf<Any>(it) }
    }
}
