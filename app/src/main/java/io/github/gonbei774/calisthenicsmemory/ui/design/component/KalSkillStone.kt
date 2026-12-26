package io.github.gonbei774.calisthenicsmemory.ui.design.component

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.dp
import io.github.gonbei774.calisthenicsmemory.ui.design.color.LocalKalColors
import io.github.gonbei774.calisthenicsmemory.ui.icons.AppIcons

/** How a step of the skill tree is drawn. */
enum class SkillMark { Mastered, Passed, InProgress, Ready, Ahead }

val KalSkillStoneSize = 76.dp

/**
 * One step of the skill tree: its [picture], ringed by how far along it is, with a small mark that says the
 * same in a sign: a check when it is behind you (on the medal colour when its own standard was met), the
 * [percent] while you work on it, else its [difficulty]. A step ahead is drawn in full: nothing is locked.
 * It says nothing to TalkBack; the caller describes the step.
 */
@Composable
fun KalSkillStone(mark: SkillMark, percent: Int, difficulty: Int, picture: @Composable (Modifier, Color) -> Unit) {
    val colors = LocalKalColors.current
    val scheme = MaterialTheme.colorScheme
    val fill = when (mark) {
        SkillMark.Mastered -> colors.medalContainer
        SkillMark.Ready -> scheme.primaryContainer
        SkillMark.InProgress, SkillMark.Passed, SkillMark.Ahead -> scheme.surfaceContainerLow
    }
    val content = when (mark) {
        SkillMark.Mastered -> colors.onMedalContainer
        SkillMark.Ready -> scheme.onPrimaryContainer
        SkillMark.InProgress -> scheme.onSurface
        SkillMark.Passed, SkillMark.Ahead -> scheme.onSurfaceVariant
    }
    val ring = when (mark) {
        SkillMark.Mastered -> colors.medal
        SkillMark.Ready -> scheme.primary
        else -> colors.border
    }
    Box(Modifier.size(KalSkillStoneSize), contentAlignment = Alignment.Center) {
        Box(Modifier.fillMaxSize().background(fill, CircleShape))
        picture(Modifier.size(56.dp), content)
        Canvas(Modifier.fillMaxSize()) {
            if (mark == SkillMark.InProgress) {
                val wide = 4.dp.toPx()
                val box = Size(size.width - wide, size.height - wide)
                val at = Offset(wide / 2, wide / 2)
                drawArc(colors.workTrack, 0f, 360f, false, at, box, style = Stroke(wide))
                drawArc(colors.workNumeral, -90f, 360f * percent / 100, false, at, box, style = Stroke(wide, cap = StrokeCap.Round))
            } else {
                val line = (if (mark == SkillMark.Mastered || mark == SkillMark.Ready) 2.5.dp else 1.dp).toPx()
                drawCircle(ring, (size.minDimension - line) / 2, style = Stroke(line))
            }
        }
        // The stone keeps its size at large text, so its mark does too: the name below it is what grows.
        val fixed = with(LocalDensity.current) { 12.dp.toSp() }
        Box(
            Modifier.align(Alignment.BottomEnd).defaultMinSize(24.dp, 24.dp)
                .background(if (mark == SkillMark.Mastered) colors.medal else scheme.surfaceContainerHighest, CircleShape).padding(horizontal = 5.dp),
            contentAlignment = Alignment.Center,
        ) {
            when (mark) {
                SkillMark.Mastered, SkillMark.Passed ->
                    Icon(AppIcons.Check, contentDescription = null, tint = if (mark == SkillMark.Mastered) scheme.surface else scheme.onSurface, modifier = Modifier.size(16.dp))
                SkillMark.InProgress -> Text("$percent%", style = MaterialTheme.typography.labelMedium.copy(fontSize = fixed), color = scheme.onSurface)
                SkillMark.Ready, SkillMark.Ahead -> Text("$difficulty", style = MaterialTheme.typography.labelMedium.copy(fontSize = fixed), color = scheme.onSurface)
            }
        }
    }
}
