package io.github.gonbei774.calisthenicsmemory.ui.screens.rank

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import io.github.gonbei774.calisthenicsmemory.R
import io.github.gonbei774.calisthenicsmemory.data.rank.Gains
import io.github.gonbei774.calisthenicsmemory.data.rank.LevelProgress
import io.github.gonbei774.calisthenicsmemory.data.rank.Rank
import io.github.gonbei774.calisthenicsmemory.data.rank.RankScore
import io.github.gonbei774.calisthenicsmemory.data.rank.Ranks
import io.github.gonbei774.calisthenicsmemory.data.rank.Standing
import io.github.gonbei774.calisthenicsmemory.data.review.MovementFamily
import io.github.gonbei774.calisthenicsmemory.ui.components.common.isLargeFontScale
import io.github.gonbei774.calisthenicsmemory.ui.design.color.LocalKalColors
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalPatternGlyph
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalProgressBar
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalTonalButton
import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.glyph
import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.icon
import io.github.gonbei774.calisthenicsmemory.ui.screens.review.label
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing

/** The letter a rank is known by; none yet is a dash. */
internal val Rank.letter: String get() = if (this == Rank.UNRANKED) "–" else name

@Composable
internal fun rankName(rank: Rank): String =
    if (rank == Rank.UNRANKED) stringResource(R.string.rank_none) else stringResource(R.string.rank_name, rank.letter)

/** Where the next rank begins, as plain numbers. */
@Composable
internal fun rankNext(score: RankScore): String {
    val next = score.rank.next ?: return stringResource(R.string.rank_top)
    if (score.rank == Rank.UNRANKED) {
        val (push, pull, legs, core) = Ranks.families.map { stringResource(it.label()) }
        return stringResource(R.string.rank_first, push, pull, legs, core)
    }
    return stringResource(R.string.rank_score, score.score, next.letter, next.from)
}

/** The rank's letter on the medal colour; decorative, as [rankName] always stands beside it. */
@Composable
internal fun RankMedal(rank: Rank, modifier: Modifier = Modifier, large: Boolean = false) {
    val colors = LocalKalColors.current
    val earned = rank != Rank.UNRANKED
    val size = if (large) 72.dp else 40.dp
    Box(
        modifier
            .defaultMinSize(size, size)
            .clip(if (large) MaterialTheme.shapes.extraLarge else MaterialTheme.shapes.medium)
            .background(if (earned) colors.medalContainer else MaterialTheme.colorScheme.surfaceContainerHigh)
            .padding(horizontal = Spacing.s)
            .clearAndSetSemantics {},
        contentAlignment = Alignment.Center,
    ) {
        Text(
            rank.letter,
            style = if (large) MaterialTheme.typography.displaySmall else MaterialTheme.typography.titleLarge,
            color = if (earned) colors.onMedalContainer else MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

/** The top of Climb: the overall rank, the level under it, the four ranks it is made of, and the way into the tree. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun StandingCard(standing: Standing, onOpenTree: (MovementFamily) -> Unit) {
    val overall = standing.ranks.overall
    Surface(shape = MaterialTheme.shapes.large, color = MaterialTheme.colorScheme.surfaceContainerLow) {
        Column(Modifier.fillMaxWidth().padding(Spacing.l), verticalArrangement = Arrangement.spacedBy(Spacing.l)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Spacing.l)) {
                RankMedal(overall.rank, large = true)
                Column(Modifier.weight(1f)) {
                    Text(rankName(overall.rank), style = MaterialTheme.typography.headlineSmall, color = MaterialTheme.colorScheme.onSurface)
                    Text(rankNext(overall), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            LevelBar(standing.level)
            FlowRow(
                horizontalArrangement = Arrangement.spacedBy(Spacing.s),
                verticalArrangement = Arrangement.spacedBy(Spacing.s),
                // Large text needs the whole width for a name and its rank.
                maxItemsInEachRow = if (isLargeFontScale()) 1 else 2,
            ) {
                standing.ranks.families.forEach { (family, score) -> FamilyRank(family, score, Modifier.weight(1f)) { onOpenTree(family) } }
            }
            KalTonalButton(stringResource(R.string.skill_tree), { onOpenTree(MovementFamily.PUSH) }, Modifier.fillMaxWidth())
        }
    }
}

/** The rank and the level in one quiet line, for Today; it opens Climb. */
@Composable
internal fun LevelStrip(standing: Standing, onClick: () -> Unit) {
    val rank = standing.ranks.overall.rank
    val spoken = rankName(rank) + ", " + stringResource(R.string.level_reached, standing.level.level)
    Surface(
        onClick = onClick,
        shape = MaterialTheme.shapes.large,
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        modifier = Modifier.semantics { contentDescription = spoken },
    ) {
        Row(
            Modifier.fillMaxWidth().padding(Spacing.l).clearAndSetSemantics {},
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(Spacing.m),
        ) {
            RankMedal(rank)
            // The numbers stay on Climb: here the Start button floats over this corner.
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(Spacing.xs)) {
                Text(stringResource(R.string.level_reached, standing.level.level), style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurface)
                KalProgressBar({ standing.level.fraction })
            }
        }
    }
}

@Composable
internal fun LevelBar(level: LevelProgress, title: String = stringResource(R.string.level_reached, level.level)) {
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(Spacing.xs)) {
        FlowTexts(title, stringResource(R.string.level_xp, level.into, level.needed))
        KalProgressBar({ level.fraction })
    }
}

/** Two texts at the two edges, or one under the other when they do not fit. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun FlowTexts(start: String, end: String) {
    FlowRow(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        Text(start, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurface)
        Text(end, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun FamilyRank(family: MovementFamily, score: RankScore, modifier: Modifier, onClick: () -> Unit) {
    val label = stringResource(family.label())
    val spoken = label + ", " + rankName(score.rank)
    val open = stringResource(R.string.skill_tree)
    Surface(
        onClick = onClick,
        shape = MaterialTheme.shapes.medium,
        color = MaterialTheme.colorScheme.surfaceContainerHigh,
        modifier = modifier.semantics {
            contentDescription = spoken
            onClick(open) { onClick(); true }
        },
    ) {
        Row(
            Modifier.padding(Spacing.s).clearAndSetSemantics {},
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(Spacing.s),
        ) {
            KalPatternGlyph(family.glyph(), family.icon(), size = 32.dp)
            Text(label, style = MaterialTheme.typography.titleSmall, color = MaterialTheme.colorScheme.onSurface, modifier = Modifier.weight(1f))
            Text(score.rank.letter, style = MaterialTheme.typography.titleLarge, color = MaterialTheme.colorScheme.onSurface)
        }
    }
}

/** What a finished workout earned: its XP, and a line for each step mastered, level reached or rank gained. */
@Composable
fun GainsCard(gains: Gains) {
    Surface(shape = MaterialTheme.shapes.large, color = MaterialTheme.colorScheme.surfaceContainerLow) {
        Column(Modifier.fillMaxWidth().padding(Spacing.l), verticalArrangement = Arrangement.spacedBy(Spacing.m)) {
            Text(stringResource(R.string.summary_xp, gains.xp), style = MaterialTheme.typography.headlineSmall, color = MaterialTheme.colorScheme.onSurface)
            gains.mastered.forEach { step ->
                Text(
                    stringResource(R.string.summary_mastered, stringResource(step.name)),
                    style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurface,
                )
            }
            if (gains.rankUp) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Spacing.m)) {
                    val rank = gains.after.ranks.overall.rank
                    RankMedal(rank)
                    Text(
                        stringResource(R.string.summary_rank_up, rank.letter),
                        style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurface, modifier = Modifier.weight(1f),
                    )
                }
            }
            val level = gains.after.level
            LevelBar(level, stringResource(if (gains.levelUp) R.string.summary_level_up else R.string.level_reached, level.level))
        }
    }
}
