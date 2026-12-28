package io.github.gonbei774.calisthenicsmemory.ui.screens.onboarding

import androidx.compose.ui.test.assertIsEnabled
import androidx.compose.ui.test.hasSetTextAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import com.github.takahirom.roborazzi.captureRoboImage
import io.github.gonbei774.calisthenicsmemory.data.GuideAnswers
import io.github.gonbei774.calisthenicsmemory.data.TrainingGoal
import io.github.gonbei774.calisthenicsmemory.data.TrainingNow
import io.github.gonbei774.calisthenicsmemory.data.TrainingProfile
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Equipment
import io.github.gonbei774.calisthenicsmemory.ui.screens.tapTargetProblems
import io.github.gonbei774.calisthenicsmemory.ui.screens.textFitProblems
import io.github.gonbei774.calisthenicsmemory.ui.theme.CalisthenicsMemoryTheme
import java.time.LocalDate
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

/** The questions of the welcome guide, what they become, and the workouts offered at the end. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w360dp-h740dp-xhdpi")
class WelcomeGuideQuestionsTest {
    @get:Rule
    val compose = createComposeRule()

    private var finished: GuideAnswers? = null
    private var added: Pair<GuideAnswers, GuidePlan>? = null

    private fun open(page: Int, initial: GuideAnswers = GuideAnswers(), preselect: Boolean = true) = compose.setContent {
        CalisthenicsMemoryTheme { WelcomeGuide(onFinish = { finished = it }, onAdd = { answers, plan -> added = answers to plan }, initial = initial, preselect = preselect, startPage = page) }
    }

    private fun tap(text: String) = compose.onNodeWithText(text).performScrollTo().performClick()
    private fun next() = compose.onNodeWithText("Next").performClick()

    @Test fun `the answers become a profile and a first workout`() {
        open(4)
        compose.onNode(hasSetTextAction() and hasText("Age")).performTextInput("30")
        compose.onNode(hasSetTextAction() and hasText("Weight in lb")).performTextInput("165")
        tap("1 or 2 days a week")
        next()
        tap("Learn skills")
        tap("3")
        tap("30\u00a0min")
        next()
        tap("Pull-up bar")
        tap("Wall")
        next()
        next()
        compose.onNodeWithText("Workouts for you").assertExists()
        compose.onNodeWithText("Add this workout").assertIsEnabled().performClick()
        val (answers, plan) = added!!
        assertEquals(TrainingProfile(LocalDate.now().year - 30, TrainingNow.SOMETIMES, TrainingGoal.SKILLS, 30), answers.profile)
        assertEquals(74_843, answers.weightG)
        assertEquals(3, answers.days)
        assertEquals(setOf(Equipment.PULL_UP_BAR, Equipment.WALL), answers.owned)
        assertTrue("${plan.name}", plan.name in setOf("Handstand practice", "First pull-up"))
        assertTrue(plan.days.single().items.isNotEmpty())
    }

    @Test fun `skipping keeps what was said and adds nothing`() {
        open(4)
        compose.onNode(hasSetTextAction() and hasText("Age")).performTextInput("999")
        compose.onNodeWithText("Check this number").assertExists()
        tap("Rarely")
        compose.onNodeWithText("Skip").performClick()
        assertEquals(TrainingProfile(now = TrainingNow.RARELY), finished!!.profile)
        assertNull(finished!!.weightG)
        assertNull(added)
    }

    @Test fun `opened again it starts from the last answers and chooses nothing`() {
        val before = GuideAnswers(TrainingProfile(1990, TrainingNow.OFTEN, TrainingGoal.FITNESS, 20), days = 4, owned = setOf(Equipment.RINGS))
        open(8, before, preselect = false)
        compose.onNodeWithText("What is in it").assertDoesNotExist()
        compose.onNodeWithText("Go to Today").performClick()
        assertEquals(before, finished)
    }

    private fun shot(page: Int, name: String) {
        open(page, GuideAnswers(TrainingProfile(1996, TrainingNow.SOMETIMES, TrainingGoal.STRENGTH, 30), days = 3, owned = setOf(Equipment.PULL_UP_BAR, Equipment.WALL)))
        compose.onRoot().captureRoboImage("src/test/screenshots/Guide${name}_light.png")
    }

    @Test fun `about you looks right`() = shot(4, "About")
    @Test fun `your training looks right`() = shot(5, "Training")
    @Test fun `equipment looks right`() = shot(6, "Equipment")
    @Test fun `the suggestions look right`() = shot(8, "Plan")

    private fun fits(page: Int) {
        RuntimeEnvironment.setFontScale(2f)
        try {
            open(page)
            compose.waitForIdle()
            val problems = textFitProblems(compose) + tapTargetProblems(compose, compose.density)
            assertTrue(problems.joinToString("\n"), problems.isEmpty())
        } finally {
            RuntimeEnvironment.setFontScale(1f)
        }
    }

    @Test fun `about you fits at 200 percent text`() = fits(4)
    @Test fun `your training fits at 200 percent text`() = fits(5)
    @Test fun `equipment fits at 200 percent text`() = fits(6)
    @Test fun `the suggestions fit at 200 percent text`() = fits(8)
}
