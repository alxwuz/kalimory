package io.github.gonbei774.calisthenicsmemory.ui.components.common

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.onRoot
import com.github.takahirom.roborazzi.captureRoboImage
import io.github.gonbei774.calisthenicsmemory.ui.screens.tapTargetProblems
import io.github.gonbei774.calisthenicsmemory.ui.screens.textFitProblems
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing
import io.github.gonbei774.calisthenicsmemory.util.SearchUtils
import io.github.gonbei774.calisthenicsmemory.viewmodel.TrainingViewModel
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.GraphicsMode
import androidx.compose.ui.test.hasScrollToNodeAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollToNode
import io.github.gonbei774.calisthenicsmemory.data.Exercise
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Equipment
import io.github.gonbei774.calisthenicsmemory.data.catalogue.isOffered
import io.github.gonbei774.calisthenicsmemory.ui.theme.CalisthenicsMemoryTheme
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/** Every picker shows the whole catalogue: the person's own exercises, and below them all the others. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w360dp-h740dp-xhdpi")
class CatalogueOffersTest {
    @get:Rule
    val compose = createComposeRule()

    private val total = Catalogue.steps.count { !it.retired }

    private fun offers(own: List<Exercise>): CatalogueOffers {
        lateinit var offers: CatalogueOffers
        compose.setContent { offers = rememberCatalogueOffers(own) }
        compose.waitForIdle()
        return offers
    }

    @Test fun `with none of their own, all are offered, each once`() {
        val all = offers(emptyList()).all
        assertEquals(total, all.size)
        assertEquals(total, all.map { it.id }.toSet().size)
        assertTrue(all.all { it.isOffered && it.catalogId != null })
    }

    @Test fun `what they have already is not offered again`() {
        val own = listOf(
            Exercise(id = 1, name = "My push-up", type = "Dynamic", catalogId = "push.full"),
            // Made by hand, under the name of a step.
            Exercise(id = 2, name = "Dragon Squat", type = "Dynamic"),
        )
        val all = offers(own).all.mapNotNull { it.catalogId }
        assertEquals(total - 2, all.size)
        assertTrue("push.full" !in all && "squat.dragon" !in all)
    }

    @Test fun `a deleted exercise on the screen behind is not offered`() {
        lateinit var offers: CatalogueOffers
        compose.setContent { offers = rememberCatalogueOffers(emptyList(), also = setOf("Dragon squat" to "Dynamic")) }
        compose.waitForIdle()
        assertEquals(total - 1, offers.all.size)
        assertTrue(offers.all.none { it.catalogId == "squat.dragon" })
    }

    @Test fun `the switch shows only what fits, and keeps what was ticked before`() {
        lateinit var offers: CatalogueOffers
        compose.setContent { offers = rememberCatalogueOffers(emptyList(), filter = OwnedFilter(true, emptySet(), {}, {})) }
        compose.waitForIdle()
        val shown = offers.groups.flatMap { it.exercises }
        assertEquals(Catalogue.steps.count { !it.retired && it.equipment.isEmpty() }, shown.size)
        assertTrue(offers.search("pull-up").none { it.catalogId == "pull.full" })
        assertEquals("a ticked one is still found", total, offers.all.size)
    }

    @Test fun `turning the switch on with no equipment chosen asks for it`() {
        var on: Boolean? = null
        compose.setContent {
            CalisthenicsMemoryTheme {
                ExercisePickList(
                    hierarchicalData = emptyList(), searchResults = emptyList(), searchQuery = "", onQueryChange = {}, collapsedGroups = emptySet(), onToggleGroup = {},
                    onPick = {}, listState = rememberLazyListState(), noGroupLabel = "", offers = rememberCatalogueOffers(emptyList(), filter = OwnedFilter(false, null, { on = it }, {})),
                )
            }
        }
        compose.onNodeWithText("Only what I own").performClick()
        assertEquals(true, on)
        compose.onNodeWithText("Bodyweight only").assertExists()
    }

    @Test fun `a chain opens to its exercises and a tap picks one`() {
        var picked: Exercise? = null
        compose.setContent {
            CalisthenicsMemoryTheme {
                ExercisePickList(
                    hierarchicalData = emptyList(), searchResults = emptyList(), searchQuery = "", onQueryChange = {}, collapsedGroups = emptySet(), onToggleGroup = {},
                    onPick = { picked = it }, listState = rememberLazyListState(), noGroupLabel = "", offers = rememberCatalogueOffers(emptyList()),
                )
            }
        }
        compose.onNodeWithText("Choosing one adds it to your exercises.").assertExists()
        compose.onNode(hasScrollToNodeAction()).performScrollToNode(hasText("Pull-up"))
        compose.onNodeWithText("Pull-up").performClick()
        compose.onNode(hasScrollToNodeAction()).performScrollToNode(hasText("Dead hang"))
        compose.onNodeWithText("Dead hang").performClick()
        assertEquals("pull.dead_hang", picked?.catalogId)
    }

    private val own = listOf("push.full" to "Push-up", "pull.dead_hang" to "Dead hang", "squat.full" to "Squat", "core.plank" to "Plank").mapIndexed { i, (step, name) ->
        Exercise(id = i + 1L, name = name, type = "Dynamic", group = Catalogue.chain(step.substringBefore('.'))!!.id.replaceFirstChar(Char::uppercase), catalogId = step, targetSets = 3, targetValue = 12, sortOrder = 3)
    }

    @Composable
    private fun Picker(query: String = "") = CalisthenicsMemoryTheme {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            ExercisePickList(
                hierarchicalData = own.groupBy { it.group }.map { (name, list) -> TrainingViewModel.GroupWithExercises(name, list) }, searchResults = SearchUtils.searchExercises(own, query),
                searchQuery = query, onQueryChange = {}, collapsedGroups = own.mapNotNull { it.group }.toSet() - "Push", onToggleGroup = {}, onPick = {}, listState = rememberLazyListState(),
                noGroupLabel = "", offers = rememberCatalogueOffers(own, filter = OwnedFilter(true, setOf(Equipment.PULL_UP_BAR, Equipment.WALL), {}, {})), modifier = Modifier.padding(Spacing.l),
            )
        }
    }

    @Test fun `own first, then the catalogue`() {
        compose.setContent { Picker() }
        compose.onRoot().captureRoboImage("src/test/screenshots/ExercisePickList_light.png")
    }

    @Test fun `a search over everything`() {
        compose.setContent { Picker("squat") }
        compose.onRoot().captureRoboImage("src/test/screenshots/ExercisePickListSearch_light.png")
    }

    @Test fun `everything fits at 200 percent text`() {
        RuntimeEnvironment.setFontScale(2f)
        try {
            compose.setContent { Picker() }
            compose.onNode(hasScrollToNodeAction()).performScrollToNode(hasText("Choosing one adds it to your exercises."))
            val problems = textFitProblems(compose) + tapTargetProblems(compose, compose.density)
            assertTrue(problems.joinToString("\n"), problems.isEmpty())
        } finally {
            RuntimeEnvironment.setFontScale(1f)
        }
    }
}
