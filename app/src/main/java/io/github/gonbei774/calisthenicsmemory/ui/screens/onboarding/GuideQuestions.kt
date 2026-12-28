package io.github.gonbei774.calisthenicsmemory.ui.screens.onboarding

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.input.KeyboardType
import io.github.gonbei774.calisthenicsmemory.R
import io.github.gonbei774.calisthenicsmemory.data.ProgressionPreferences
import io.github.gonbei774.calisthenicsmemory.data.ResolvedStarter
import io.github.gonbei774.calisthenicsmemory.data.StarterProgram
import io.github.gonbei774.calisthenicsmemory.data.TrainingGoal
import io.github.gonbei774.calisthenicsmemory.data.TrainingNow
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Equipment
import io.github.gonbei774.calisthenicsmemory.ui.components.common.SectionHeading
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalChip
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalConnectedChoice
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalInfoRow
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalListGroup
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalRadioRow
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalTextField
import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.equipmentLabel
import io.github.gonbei774.calisthenicsmemory.ui.screens.starterFacts
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing
import io.github.gonbei774.calisthenicsmemory.util.kgStringToG
import kotlin.math.roundToInt

private const val GRAMS_PER_POUND = 453.59237
private val AGES = 5..110
private val WEIGHTS_G = 20_000..400_000

/** The age typed, or null when it is blank or cannot be one. */
internal fun ageOf(text: String): Int? = text.toIntOrNull()?.takeIf { it in AGES }

/** The weight typed, in grams, or null when it is blank or cannot be one. */
internal fun weightOf(text: String, pounds: Boolean): Int? =
    kgStringToG(text)?.let { if (pounds) (it / 1000.0 * GRAMS_PER_POUND).roundToInt() else it }?.takeIf { it in WEIGHTS_G }

@Composable
internal fun Question(text: String, content: @Composable () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(Spacing.s)) {
        Text(text, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurface)
        content()
    }
}

/** Age, weight and how much someone trains now. */
@Composable
internal fun AboutYouPage(
    age: String,
    onAge: (String) -> Unit,
    weight: String,
    onWeight: (String) -> Unit,
    pounds: Boolean,
    onPounds: (Boolean) -> Unit,
    now: TrainingNow?,
    onNow: (TrainingNow?) -> Unit,
) {
    Title(stringResource(R.string.guide_about_title))
    Body(stringResource(R.string.guide_about_body))
    val check = stringResource(R.string.guide_check_number)
    val ageWrong = age.isNotBlank() && ageOf(age) == null
    KalTextField(age, { text -> onAge(text.filter(Char::isDigit).take(3)) }, stringResource(R.string.guide_age), supporting = if (ageWrong) check else null, isError = ageWrong, keyboardType = KeyboardType.Number)
    Column(verticalArrangement = Arrangement.spacedBy(Spacing.s)) {
        val weightWrong = weight.isNotBlank() && weightOf(weight, pounds) == null
        KalTextField(
            weight, { onWeight(it.take(6)) }, stringResource(if (pounds) R.string.guide_weight_lb else R.string.guide_weight_kg),
            supporting = if (weightWrong) check else stringResource(R.string.guide_weight_note), isError = weightWrong, keyboardType = KeyboardType.Decimal,
        )
        KalConnectedChoice(listOf(false, true), pounds, { it?.let(onPounds) }, { stringResource(if (it) R.string.guide_unit_lb else R.string.unit_kg) })
    }
    Question(stringResource(R.string.guide_now)) {
        KalConnectedChoice(TrainingNow.entries, now, onNow, {
            stringResource(
                when (it) {
                    TrainingNow.RARELY -> R.string.guide_now_rarely
                    TrainingNow.SOMETIMES -> R.string.guide_now_sometimes
                    TrainingNow.OFTEN -> R.string.guide_now_often
                },
            )
        }, allowNone = true)
    }
}

internal val WORKOUT_MINUTES = listOf(10, 20, 30, 45)

/** What someone wants: a goal, days a week and minutes a workout. */
@Composable
internal fun TrainingPage(
    goal: TrainingGoal?,
    onGoal: (TrainingGoal?) -> Unit,
    days: Int?,
    onDays: (Int?) -> Unit,
    minutes: Int?,
    onMinutes: (Int?) -> Unit,
) {
    Title(stringResource(R.string.guide_training_title))
    Question(stringResource(R.string.guide_goal)) {
        KalConnectedChoice(TrainingGoal.entries, goal, onGoal, {
            stringResource(
                when (it) {
                    TrainingGoal.STRENGTH -> R.string.guide_goal_strength
                    TrainingGoal.SKILLS -> R.string.guide_goal_skills
                    TrainingGoal.FITNESS -> R.string.guide_goal_fitness
                    TrainingGoal.MOBILITY -> R.string.guide_goal_mobility
                },
            )
        }, allowNone = true)
    }
    Question(stringResource(R.string.guide_days)) {
        KalConnectedChoice(ProgressionPreferences.WEEKLY_GOAL_RANGE.toList(), days, onDays, { it.toString() }, description = { stringResource(R.string.weekly_goal_days, it) }, allowNone = true)
    }
    Question(stringResource(R.string.guide_minutes)) {
        KalConnectedChoice(WORKOUT_MINUTES, minutes, onMinutes, { stringResource(R.string.guide_minutes_value, it) }, allowNone = true)
    }
}

/** What someone owns: the same profile as What I own in the catalogue. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun EquipmentPage(owned: Set<Equipment>?, onOwned: (Set<Equipment>?) -> Unit) {
    Title(stringResource(R.string.guide_equipment_title))
    Body(stringResource(R.string.guide_equipment_body))
    FlowRow(horizontalArrangement = Arrangement.spacedBy(Spacing.s)) {
        KalChip(stringResource(R.string.catalogue_no_equipment), owned?.isEmpty() == true, { onOwned(if (owned?.isEmpty() == true) null else emptySet()) })
        Equipment.entries.forEach { item ->
            val has = owned?.contains(item) == true
            KalChip(equipmentLabel(item), has, { onOwned((if (has) owned.orEmpty() - item else owned.orEmpty() + item).ifEmpty { null }) })
        }
    }
}

/** The workouts that fit the answers, the best first, with what the chosen one holds. */
@Composable
internal fun SuggestionPage(suggested: List<Pair<StarterProgram, Int>>, chosen: StarterProgram?, days: List<ResolvedStarter>, onChoose: (StarterProgram?) -> Unit) {
    Title(stringResource(R.string.guide_plan_title))
    Body(stringResource(R.string.guide_plan_body))
    KalListGroup(suggested.size, Modifier.selectableGroup()) { index, shapes ->
        val (starter, minutes) = suggested[index]
        val on = starter == chosen
        KalRadioRow(
            stringResource(starter.name), shapes, on, { onChoose(if (on) null else starter) },
            supporting = stringResource(starter.forWhom) + "\n" + starterFacts(starter, minutes),
        )
    }
    days.forEach { day ->
        SectionHeading(if (days.size > 1) day.name else stringResource(R.string.guide_plan_exercises))
        val names = day.items.map { members -> members.joinToString(" + ") { it.second.name } }
        KalListGroup(names.size) { index, shapes -> KalInfoRow(names[index], shapes) }
    }
    Text(stringResource(R.string.guide_plan_health), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
}
