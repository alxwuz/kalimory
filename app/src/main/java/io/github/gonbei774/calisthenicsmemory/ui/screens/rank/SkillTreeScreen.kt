package io.github.gonbei774.calisthenicsmemory.ui.screens.rank

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.role
import androidx.compose.ui.text.style.Hyphens
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import io.github.gonbei774.calisthenicsmemory.R
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import io.github.gonbei774.calisthenicsmemory.data.rank.Experience
import io.github.gonbei774.calisthenicsmemory.data.rank.SkillState
import io.github.gonbei774.calisthenicsmemory.data.rank.SkillTree
import io.github.gonbei774.calisthenicsmemory.data.rank.SkillTrees
import io.github.gonbei774.calisthenicsmemory.data.rank.Standing
import io.github.gonbei774.calisthenicsmemory.data.rank.TreeNode
import io.github.gonbei774.calisthenicsmemory.data.review.MovementFamily
import io.github.gonbei774.calisthenicsmemory.ui.components.common.fadingHorizontalScroll
import io.github.gonbei774.calisthenicsmemory.ui.design.color.LocalKalColors
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalChip
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalLargeTopBar
import io.github.gonbei774.calisthenicsmemory.ui.icons.AppIcons
import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.StepSheet
import io.github.gonbei774.calisthenicsmemory.ui.screens.review.label
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing
import io.github.gonbei774.calisthenicsmemory.viewmodel.TrainingViewModel

private val NodeSize = 56.dp
private val ColumnWidth = 120.dp
/** Room for a name of three lines under its node, and the line to the next. */
private val NameHeight = 56.dp
private val RowGap = 20.dp

/**
 * The catalogue as a tree for each kind of movement: a column per chain, easiest at the top, with dashed
 * lines where one chain grows out of another. It shows the way; every step opens and can be trained.
 */
@Composable
fun SkillTreeScreen(viewModel: TrainingViewModel, startFamily: MovementFamily, onNavigateBack: () -> Unit, onStartExercise: (Long) -> Unit) {
    var family by rememberSaveable { mutableStateOf(startFamily) }
    var openId by rememberSaveable { mutableStateOf<String?>(null) }
    val standing by viewModel.standing.collectAsState()
    val exercises by viewModel.exercises.collectAsState()
    SkillTreePage(standing, family, { family = it }, onNavigateBack) { openId = it }

    val step = openId?.let { Catalogue.step(it) }
    val chain = step?.let { Catalogue.chain(it.chainId) }
    if (step != null && chain != null) {
        val exercise = exercises.firstOrNull { it.catalogId == step.id }
        val mastered = standing?.skills?.get(step.id)?.masteredOn != null
        StepSheet(
            viewModel, step, chain.steps.indexOf(step) + 1, stringResource(chain.name), inLibrary = exercise != null,
            note = if (mastered) stringResource(R.string.skill_mastered) else stringResource(R.string.skill_first_time_xp, Experience.masteryXp(step)),
            onStart = exercise?.let { { openId = null; onStartExercise(it.id) } },
        ) { openId = null }
    }
}

/** The page itself, from what it shows; null while the history is still being read. */
@Composable
internal fun SkillTreePage(standing: Standing?, family: MovementFamily, onFamily: (MovementFamily) -> Unit, onNavigateBack: () -> Unit, onOpen: (String) -> Unit) {
    val tree = remember(family, standing) { standing?.let { SkillTrees.tree(family, it.skills) } }

    Column(Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background).navigationBarsPadding()) {
        KalLargeTopBar(
            title = stringResource(R.string.skill_tree),
            scrollBehavior = null,
            onBack = onNavigateBack,
            backDescription = stringResource(R.string.back),
        )
        Row(
            Modifier.fadingHorizontalScroll(rememberScrollState(), MaterialTheme.colorScheme.background).padding(horizontal = Spacing.l),
            horizontalArrangement = Arrangement.spacedBy(Spacing.s),
        ) {
            MovementFamily.entries.forEach { KalChip(stringResource(it.label()), it == family, { onFamily(it) }) }
        }
        if (standing == null || tree == null) return@Column
                val rank = standing.ranks.families[family]?.let { rankName(it.rank) }
        Text(
            listOfNotNull(rank, stringResource(R.string.skill_tree_count, tree.done, tree.nodes.size)).joinToString(" · "),
            style = MaterialTheme.typography.titleMedium,
            color = MaterialTheme.colorScheme.onSurface,
            modifier = Modifier.padding(horizontal = Spacing.l, vertical = Spacing.s),
        )
        Tree(tree, onOpen)
    }
}

/** The whole tree scrolls both ways as one page; it opens at the hardest step being worked on. */
@Composable
private fun Tree(tree: SkillTree, onOpen: (String) -> Unit) {
    val density = LocalDensity.current
    // Names grow with the text size, so their cells do too.
    val scale = density.fontScale.coerceAtLeast(1f)
    val columnWidth = ColumnWidth * scale
    val rowHeight = NodeSize + NameHeight * scale + RowGap
    val vertical = rememberScrollState()
    val horizontal = rememberScrollState()
    LaunchedEffect(tree.chains) {
        val here = tree.nodes.filter { it.state == SkillState.IN_PROGRESS || it.state == SkillState.MASTERED }.maxByOrNull { it.step.difficulty }
        with(density) {
            vertical.scrollTo(((here?.row ?: 0) - 1).coerceAtLeast(0) * rowHeight.roundToPx())
            horizontal.scrollTo(((here?.column ?: 0) - 1).coerceAtLeast(0) * columnWidth.roundToPx())
        }
    }
    Column(Modifier.fillMaxSize().verticalScroll(vertical)) {
        Text(
            stringResource(R.string.skill_tree_hint),
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(horizontal = Spacing.l),
        )
        Box(Modifier.horizontalScroll(horizontal).padding(horizontal = Spacing.s, vertical = Spacing.m)) {
            Box(Modifier.size(columnWidth * tree.chains.size, rowHeight * tree.rows)) {
                Lines(tree, columnWidth, rowHeight)
                tree.nodes.forEach { node ->
                    Node(node, Modifier.offset(columnWidth * node.column, rowHeight * node.row).width(columnWidth)) { onOpen(node.step.id) }
                }
            }
        }
    }
}

@Composable
private fun Lines(tree: SkillTree, columnWidth: Dp, rowHeight: Dp) {
    val ahead = MaterialTheme.colorScheme.outlineVariant
    // Quieter than the ladders they join; the step's own sheet names what it builds on in words.
    val across = LocalKalColors.current.border.copy(alpha = 0.6f)
    val done = LocalKalColors.current.medal
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val nodes = remember(tree) { tree.nodes.associateBy { it.step.id } }
    Canvas(Modifier.fillMaxSize()) {
        fun centre(node: TreeNode): Offset {
            val x = columnWidth.toPx() * (node.column + 0.5f)
            return Offset(if (rtl) size.width - x else x, rowHeight.toPx() * node.row + NodeSize.toPx() / 2)
        }
        tree.edges.sortedByDescending { it.across }.forEach { edge ->
            val from = nodes.getValue(edge.from)
            val to = nodes.getValue(edge.to)
            val a = centre(from)
            val b = centre(to)
            if (edge.across) {
                val bend = (b.y - a.y) / 2
                val path = Path().apply { moveTo(a.x, a.y); cubicTo(a.x, a.y + bend, b.x, b.y - bend, b.x, b.y) }
                drawPath(path, across, style = Stroke(1.5.dp.toPx(), cap = StrokeCap.Round, pathEffect = PathEffect.dashPathEffect(floatArrayOf(6.dp.toPx(), 6.dp.toPx()))))
            } else {
                drawLine(if (to.state.behind) done else ahead, a, b, 4.dp.toPx(), StrokeCap.Round)
            }
        }
    }
}

private val SkillState.behind: Boolean get() = this == SkillState.MASTERED || this == SkillState.PASSED

@Composable
private fun stateName(state: SkillState): String = stringResource(
    when (state) {
        SkillState.MASTERED -> R.string.skill_mastered
        SkillState.PASSED -> R.string.skill_passed
        SkillState.IN_PROGRESS -> R.string.skill_in_progress
        SkillState.READY -> R.string.skill_ready
        SkillState.AHEAD -> R.string.skill_ahead
    }
)

@Composable
private fun Node(node: TreeNode, modifier: Modifier, onOpen: () -> Unit) {
    val name = stringResource(node.step.name)
    val spoken = listOfNotNull(name, stateName(node.state), "${node.percent}%".takeIf { node.state == SkillState.IN_PROGRESS }).joinToString(", ")
    Column(
        modifier.padding(horizontal = Spacing.xs).clip(MaterialTheme.shapes.medium).clickable(onClick = onOpen)
            .clearAndSetSemantics { contentDescription = spoken; role = Role.Button; onClick { onOpen(); true } },
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Stone(node)
        // On the page's own colour, so the line to the next step does not run through the name.
        Text(
            name,
            style = MaterialTheme.typography.labelMedium.copy(hyphens = Hyphens.Auto),
            color = if (node.state == SkillState.AHEAD) MaterialTheme.colorScheme.onSurfaceVariant else MaterialTheme.colorScheme.onSurface,
            textAlign = TextAlign.Center,
            modifier = Modifier.padding(top = Spacing.xs).background(MaterialTheme.colorScheme.background),
        )
    }
}

/** The step's mark: a check when it is behind you, the percentage while you work on it, else how hard it is. */
@Composable
private fun Stone(node: TreeNode) {
    val colors = LocalKalColors.current
    val scheme = MaterialTheme.colorScheme
    val fill = when (node.state) {
        SkillState.MASTERED -> colors.medalContainer
        SkillState.PASSED -> scheme.surfaceContainerHigh
        SkillState.READY -> scheme.primaryContainer
        else -> scheme.surfaceContainerLow
    }
    val content = when (node.state) {
        SkillState.MASTERED -> colors.onMedalContainer
        SkillState.READY -> scheme.onPrimaryContainer
        SkillState.IN_PROGRESS -> scheme.onSurface
        else -> scheme.onSurfaceVariant
    }
    val ring = when (node.state) {
        SkillState.MASTERED -> colors.medal
        SkillState.READY -> scheme.primary
        else -> colors.border
    }
    val track = scheme.outlineVariant
    val progress = scheme.primary
    Box(Modifier.size(NodeSize).background(fill, CircleShape), contentAlignment = Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            val wide = 4.dp.toPx()
            if (node.state == SkillState.IN_PROGRESS) {
                val box = Size(size.width - wide, size.height - wide)
                val at = Offset(wide / 2, wide / 2)
                drawArc(track, 0f, 360f, false, at, box, style = Stroke(wide))
                drawArc(progress, -90f, 360f * node.percent / 100, false, at, box, style = Stroke(wide, cap = StrokeCap.Round))
            } else {
                val thin = if (node.state == SkillState.MASTERED || node.state == SkillState.READY) 2.dp.toPx() else 1.dp.toPx()
                drawCircle(ring, size.minDimension / 2 - thin / 2, style = Stroke(thin))
            }
        }
        // The circle keeps its size, so what is in it does too: the name below is what grows.
        val fixed = with(LocalDensity.current) { (if (node.state == SkillState.IN_PROGRESS) 14.dp else 18.dp).toSp() }
        when (node.state) {
            SkillState.MASTERED, SkillState.PASSED -> Icon(AppIcons.Check, contentDescription = null, tint = content)
            SkillState.IN_PROGRESS -> Text("${node.percent}%", style = MaterialTheme.typography.labelLarge.copy(fontSize = fixed), color = content)
            else -> Text("${node.step.difficulty}", style = MaterialTheme.typography.titleMedium.copy(fontSize = fixed), color = content)
        }
    }
}
