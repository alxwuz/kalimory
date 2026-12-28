package io.github.gonbei774.calisthenicsmemory.ui.components.common

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import io.github.gonbei774.calisthenicsmemory.R
import io.github.gonbei774.calisthenicsmemory.data.Exercise
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueSearch
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Equipment
import io.github.gonbei774.calisthenicsmemory.data.catalogue.EquipmentFit
import io.github.gonbei774.calisthenicsmemory.data.catalogue.isOffered
import io.github.gonbei774.calisthenicsmemory.data.catalogue.offered
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalSwitchRow
import io.github.gonbei774.calisthenicsmemory.ui.design.component.segmentShape
import io.github.gonbei774.calisthenicsmemory.ui.icons.AppIcons
import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.EquipmentProfileRow
import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.EquipmentSheet
import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.searchEntries
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing
import io.github.gonbei774.calisthenicsmemory.viewmodel.TrainingViewModel
import kotlinx.coroutines.launch

/** One chain of the catalogue with those of its steps the person does not have yet. */
internal class OfferGroup(val chainId: String, val name: String, val exercises: List<Exercise>)

/**
 * The catalogue as a picker shows it under the person's own exercises: every step they do not have, ready to be
 * chosen like any other. Choosing one adds it to their exercises (TrainingViewModel.owned). With [filter] on, only
 * what fits the equipment owned is shown; [all] keeps the rest, so an exercise ticked before stays chosen.
 */
internal class CatalogueOffers(entries: List<CatalogueSearch.Entry>, val filter: OwnedFilter? = null) {
    private val byStep = entries.associate { it.step.id to it.step.offered(it.name, it.chainName) }
    private val shown = if (filter?.on == true) entries.filter { EquipmentFit.fits(it.step, filter.owned) } else entries
    val all: Collection<Exercise> get() = byStep.values
    val groups = shown.groupBy { it.chain.id }.map { (id, steps) -> OfferGroup(id, steps.first().chainName, steps.map { byStep.getValue(it.step.id) }) }

    /** Best match first; muscles and equipment are searched too. */
    fun search(query: String): List<Exercise> = CatalogueSearch.search(shown, query).map { byStep.getValue(it.step.id) }
}

/** The "Only what I own" switch of the pickers: whether it is [on], the equipment [owned] (null until chosen) and how to change both. */
internal class OwnedFilter(val on: Boolean, val owned: Set<Equipment>?, val setOn: (Boolean) -> Unit, val setOwned: (Set<Equipment>?) -> Unit)

@Composable
internal fun rememberOwnedFilter(viewModel: TrainingViewModel): OwnedFilter {
    val only by viewModel.onlyOwned.collectAsState()
    val owned by viewModel.ownedEquipment.collectAsState()
    // With no equipment chosen there is nothing to go by, so the switch shows off.
    return remember(viewModel, only, owned) { OwnedFilter(only && owned != null, owned, viewModel::setOnlyOwned, viewModel::setOwnedEquipment) }
}

/** What [query] finds among the offers, worked out once per query; null when nothing is typed. */
@Composable
internal fun rememberFound(offers: CatalogueOffers?, query: String): List<Exercise>? =
    remember(offers, query) { if (query.isBlank()) null else offers?.search(query).orEmpty() }

/** [own] are the person's exercises. [also] are names and types to leave out besides, such as those of deleted exercises on the screen behind. */
@Composable
internal fun rememberCatalogueOffers(own: List<Exercise>, also: Set<Pair<String, String>> = emptySet(), filter: OwnedFilter? = null): CatalogueOffers {
    val entries = searchEntries()
    return remember(entries, own, also, filter) {
        val steps = own.mapNotNull { it.catalogId }.toSet()
        // One of their own by the same name is the same exercise: adding the step would only link it.
        val names = (own.map { it.name to it.type } + also).map { (name, type) -> name.lowercase() to type }.toSet()
        CatalogueOffers(entries.filter { it.step.id !in steps && it.step.offered(it.name, it.chainName).let { e -> e.name.lowercase() to e.type } !in names }, filter)
    }
}

/** For a list where a tap picks one: hands on the person's own exercise, added first when it came from the catalogue. */
@Composable
internal fun rememberOwnedPick(viewModel: TrainingViewModel, onPick: (Exercise) -> Unit): (Exercise) -> Unit {
    val scope = rememberCoroutineScope()
    // A second tap while the first is being added would pick twice.
    var adding by remember { mutableStateOf(false) }
    return { exercise ->
        if (!exercise.isOffered) {
            onPick(exercise)
        } else if (!adding) {
            adding = true
            scope.launch {
                viewModel.owned(listOf(exercise))?.let { onPick(it.single()) }
                adding = false
            }
        }
    }
}

/** The chains opened in a picker, by id; all are closed at first. */
@Composable
internal fun rememberOpenChains(): OpenChains {
    var open by rememberSaveable { mutableStateOf(emptyList<String>()) }
    return OpenChains(open) { id -> open = if (id in open) open - id else open + id }
}

internal class OpenChains(val ids: List<String>, val toggle: (String) -> Unit)

/** What the catalogue adds to a picker's list: its chains, or what a search [found] in it (null when nothing is typed). [row] draws one exercise. */
internal fun LazyListScope.catalogueOffers(offers: CatalogueOffers, found: List<Exercise>?, open: OpenChains, row: @Composable (exercise: Exercise, shape: Shape, showGroup: Boolean) -> Unit) {
    if (found != null) {
        // Kept over an empty result, so a search the switch emptied can be widened where it was made.
        if (found.isNotEmpty() || offers.filter?.on == true) item(key = "offers-heading") { OffersHeading(offers.filter) }
        itemsIndexed(found, key = { _, e -> e.id }) { i, exercise -> row(exercise, segmentShape(i, found.size), true) }
        return
    }
    if (offers.all.isNotEmpty()) item(key = "offers-heading") { OffersHeading(offers.filter) }
    offers.groups.forEachIndexed { index, group ->
        val opened = group.chainId in open.ids
        item(key = "offers-" + group.chainId) {
            val shape = if (opened) segmentShape(0, 1 + group.exercises.size) else segmentShape(index, offers.groups.size)
            PickerGroupHeader(group.name, group.exercises.size, opened, shape) { open.toggle(group.chainId) }
        }
        if (opened) itemsIndexed(group.exercises, key = { _, e -> e.id }) { i, exercise -> row(exercise, segmentShape(i + 1, 1 + group.exercises.size), false) }
    }
}

@Composable
private fun OffersHeading(filter: OwnedFilter?) {
    var choosing by rememberSaveable { mutableStateOf(false) }
    Column(Modifier.padding(horizontal = Spacing.s).padding(top = Spacing.l, bottom = Spacing.s)) {
        Text(stringResource(R.string.picker_catalogue), style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.semantics { heading() })
        Text(stringResource(R.string.picker_catalogue_note), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        if (filter != null) {
            KalSwitchRow(
                stringResource(R.string.picker_only_owned),
                if (filter.owned == null) stringResource(R.string.picker_only_owned_not_set) else null,
                filter.on,
                { on ->
                    filter.setOn(on)
                    if (on && filter.owned == null) choosing = true
                },
                horizontalPadding = 0.dp,
            )
            if (filter.on) EquipmentProfileRow(filter.owned) { choosing = true }
        }
    }
    if (choosing && filter != null) EquipmentSheet(filter.owned, filter.setOwned) {
        choosing = false
        // Closed with nothing chosen: the switch does not wait to turn itself on later.
        if (filter.owned == null) filter.setOn(false)
    }
}

/** The heading of a group in a picker; a tap opens or closes it. */
@Composable
internal fun PickerGroupHeader(name: String, count: Int, open: Boolean, shape: Shape, onToggle: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().clip(shape).background(MaterialTheme.colorScheme.surfaceContainerLow).clickable(onClick = onToggle).expandedState(open).padding(Spacing.m),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(Spacing.s),
    ) {
        Icon(if (open) AppIcons.ExpandMore else AppIcons.Forward, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
        Text(name, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurface, modifier = Modifier.weight(1f, fill = false))
        Text("($count)", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
