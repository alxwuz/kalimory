package io.github.gonbei774.calisthenicsmemory.ui.screens.rank

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.nestedscroll.nestedScroll
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.isTraversalGroup
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.traversalIndex
import androidx.compose.ui.text.style.Hyphens
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import kotlin.math.abs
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
import io.github.gonbei774.calisthenicsmemory.ui.components.motion.ExerciseThumbnail
import io.github.gonbei774.calisthenicsmemory.ui.design.color.LocalKalColors
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalChip
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalLargeTopBar
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalSkillStone
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalSkillStoneSize
import io.github.gonbei774.calisthenicsmemory.ui.design.component.SkillMark
import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.StepSheet
import io.github.gonbei774.calisthenicsmemory.ui.screens.review.label
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing
import io.github.gonbei774.calisthenicsmemory.viewmodel.TrainingViewModel

private val ColumnWidth = 124.dp
/** Room for a name of three lines under its node, four in Arabic at the largest text. */
private val NameHeight = 68.dp
private val RowGap = 12.dp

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
    val topBar = TopAppBarDefaults.exitUntilCollapsedScrollBehavior()
    val tree = remember(family, standing) { standing?.let { SkillTrees.tree(family, it.skills) } }

    Column(Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background).nestedScroll(topBar.nestedScrollConnection).navigationBarsPadding()) {
        KalLargeTopBar(
            title = stringResource(R.string.skill_tree),
            scrollBehavior = topBar,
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
        Tree(tree, family, onOpen)
    }
}

/** The tree scrolls both ways under the names of its ladders; it opens at the hardest step being worked on. */
@Composable
private fun Tree(tree: SkillTree, family: MovementFamily, onOpen: (String) -> Unit) {
    val density = LocalDensity.current
    // Names grow with the text size, so their cells do too.
    val scale = density.fontScale.coerceAtLeast(1f)
    val columnWidth = ColumnWidth * scale
    val rowHeight = KalSkillStoneSize + NameHeight * scale + RowGap
    val vertical = rememberScrollState()
    val horizontal = rememberScrollState()
    var hintHeight by remember { mutableIntStateOf(0) }
    // Once per family: turning the phone or coming back keeps the place the person scrolled to.
    var placed by rememberSaveable { mutableStateOf<MovementFamily?>(null) }
    LaunchedEffect(family) {
        if (placed == family) return@LaunchedEffect
        placed = family
        val here = tree.nodes.filter { it.state == SkillState.IN_PROGRESS || it.state == SkillState.MASTERED }.maxByOrNull { it.step.difficulty }
        with(density) {
            // One whole row above it stays in view; the first rows need no scrolling, so the hint stays too.
            val row = ((here?.row ?: 0) - 1).coerceAtLeast(0)
            vertical.scrollTo(if (row == 0) 0 else hintHeight + Spacing.m.roundToPx() + row * rowHeight.roundToPx())
            horizontal.scrollTo(((here?.column ?: 0) - 1).coerceAtLeast(0) * columnWidth.roundToPx())
        }
    }
    val background = MaterialTheme.colorScheme.background
    // Both rows share one scroll position, so each name stays over its ladder.
    Row(Modifier.fadingHorizontalScroll(horizontal, background).padding(horizontal = Spacing.s)) {
        tree.chains.forEach { chain ->
            Text(
                stringResource(chain.name),
                style = MaterialTheme.typography.titleSmall.copy(hyphens = Hyphens.Auto),
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                textAlign = TextAlign.Center,
                modifier = Modifier.width(columnWidth).padding(horizontal = Spacing.xs, vertical = Spacing.s).semantics { heading() },
            )
        }
    }
    Column(Modifier.fillMaxSize().verticalScroll(vertical)) {
        Text(
            stringResource(R.string.skill_tree_hint),
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(horizontal = Spacing.l).onSizeChanged { hintHeight = it.height },
        )
        Box(Modifier.fadingHorizontalScroll(horizontal, background).padding(horizontal = Spacing.s, vertical = Spacing.m)) {
            Box(Modifier.size(columnWidth * tree.chains.size, rowHeight * tree.rows).semantics { isTraversalGroup = true }) {
                Lines(tree, columnWidth, rowHeight)
                tree.nodes.forEach { node ->
                    Node(node, stringResource(tree.chains[node.column].name), Modifier.offset(columnWidth * node.column, rowHeight * node.row).width(columnWidth)) { onOpen(node.step.id) }
                }
            }
        }
    }
}

@Composable
private fun Lines(tree: SkillTree, columnWidth: Dp, rowHeight: Dp) {
    val ahead = LocalKalColors.current.border
    val done = LocalKalColors.current.medal
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val nodes = remember(tree) { tree.nodes.associateBy { it.step.id } }
    Canvas(Modifier.fillMaxSize()) {
        fun centre(node: TreeNode): Offset {
            val x = columnWidth.toPx() * (node.column + 0.5f)
            return Offset(if (rtl) size.width - x else x, rowHeight.toPx() * node.row + KalSkillStoneSize.toPx() / 2)
        }
        tree.edges.sortedByDescending { it.across }.forEach { edge ->
            val from = nodes.getValue(edge.from)
            val to = nodes.getValue(edge.to)
            // A line across several ladders only tangles; the step's own sheet names everything it builds on.
            if (edge.across && abs(from.column - to.column) > 1) return@forEach
            val a = centre(from)
            val b = centre(to)
            if (edge.across) {
                val bend = (b.y - a.y) / 2
                val path = Path().apply { moveTo(a.x, a.y); cubicTo(a.x, a.y + bend, b.x, b.y - bend, b.x, b.y) }
                drawPath(path, ahead, style = Stroke(1.5.dp.toPx(), cap = StrokeCap.Round, pathEffect = PathEffect.dashPathEffect(floatArrayOf(6.dp.toPx(), 6.dp.toPx()))))
            } else {
                val behind = to.state.behind
                drawLine(if (behind) done else ahead, a, b, (if (behind) 4.dp else 2.dp).toPx(), StrokeCap.Round)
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
private fun Node(node: TreeNode, chain: String, modifier: Modifier, onOpen: () -> Unit) {
    val name = stringResource(node.step.name)
    val spoken = listOfNotNull(
        name, chain, stateName(node.state), "${node.percent}%".takeIf { node.state == SkillState.IN_PROGRESS },
        stringResource(R.string.difficulty_label) + " " + node.step.difficulty,
    ).joinToString(", ")
    Column(
        modifier.padding(horizontal = Spacing.xs).clip(MaterialTheme.shapes.medium).clickable(onClick = onOpen)
            .clearAndSetSemantics {
                contentDescription = spoken
                role = Role.Button
                onClick { onOpen(); true }
                // Read one ladder at a time, easiest first, not across the rows.
                traversalIndex = node.column * 100f + node.row
            },
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        KalSkillStone(node.state.mark, node.percent, node.step.difficulty) { size, tint -> ExerciseThumbnail(node.step, size, tint) }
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

private val SkillState.mark: SkillMark
    get() = when (this) {
        SkillState.MASTERED -> SkillMark.Mastered
        SkillState.PASSED -> SkillMark.Passed
        SkillState.IN_PROGRESS -> SkillMark.InProgress
        SkillState.READY -> SkillMark.Ready
        SkillState.AHEAD -> SkillMark.Ahead
    }
