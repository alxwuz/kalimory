package io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue

import android.app.Application
import androidx.compose.runtime.Composable
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isRoot
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ApplicationProvider
import com.github.takahirom.roborazzi.captureRoboImage
import com.github.takahirom.roborazzi.captureScreenRoboImage
import io.github.gonbei774.calisthenicsmemory.data.AppTheme
import io.github.gonbei774.calisthenicsmemory.ui.screens.MainScreenFixture
import io.github.gonbei774.calisthenicsmemory.ui.theme.CalisthenicsMemoryTheme
import io.github.gonbei774.calisthenicsmemory.viewmodel.TrainingViewModel
import org.junit.Rule
import org.junit.Test
import org.junit.rules.RuleChain
import org.junit.rules.TestRule
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

/** Golden images of the catalogue, a ladder and a step's sheet, each with its exercise figures. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w360dp-h740dp-xhdpi")
class CatalogueScreenshotTest {
    private val compose = createComposeRule()

    @get:Rule
    val rules: TestRule = RuleChain.outerRule(MainScreenFixture.state(AppTheme.LIGHT)).around(compose)

    private fun show(content: @Composable (TrainingViewModel) -> Unit) {
        val vm = TrainingViewModel(ApplicationProvider.getApplicationContext<Application>())
        compose.setContent { CalisthenicsMemoryTheme { content(vm) } }
        repeat(3) { compose.waitForIdle(); Thread.sleep(200) }
    }

    @Test fun catalogue() {
        show { CatalogueScreen(it, {}, {}) }
        compose.onRoot().captureRoboImage("src/test/screenshots/Catalogue_light.png")
    }

    @Test fun ladder() {
        show { CatalogueChainScreen(it, "front_lever", {}) }
        compose.onRoot().captureRoboImage("src/test/screenshots/CatalogueLadder_light.png")
    }

    @Test fun step() {
        show { CatalogueChainScreen(it, "dip", {}) }
        compose.onNode(hasText("Dip negative") and hasClickAction()).performClick()
        compose.waitForIdle()
        compose.waitUntil(5_000) { compose.onAllNodes(isRoot()).fetchSemanticsNodes().size > 1 }
        captureScreenRoboImage("src/test/screenshots/CatalogueStep_light.png")
    }
}
