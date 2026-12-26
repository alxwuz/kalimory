package io.github.gonbei774.calisthenicsmemory.ui.components.motion

import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.icon
import io.github.gonbei774.calisthenicsmemory.ui.screens.catalogue.glyph
import io.github.gonbei774.calisthenicsmemory.ui.icons.AppIcons
import io.github.gonbei774.calisthenicsmemory.ui.design.component.PatternGlyph
import io.github.gonbei774.calisthenicsmemory.ui.design.component.KalPatternGlyph
import io.github.gonbei774.calisthenicsmemory.data.review.WeeklyReview
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Catalogue
import io.github.gonbei774.calisthenicsmemory.data.Exercise
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.Alignment
import androidx.compose.foundation.layout.size
import androidx.compose.animation.core.withInfiniteAnimationFrameMillis
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.clearAndSetSemantics
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueStep
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Muscle
import io.github.gonbei774.calisthenicsmemory.data.motion.ExerciseMotion
import io.github.gonbei774.calisthenicsmemory.data.motion.ExerciseMotions
import io.github.gonbei774.calisthenicsmemory.data.motion.Joints
import io.github.gonbei774.calisthenicsmemory.data.motion.Point
import io.github.gonbei774.calisthenicsmemory.data.motion.PropKind
import io.github.gonbei774.calisthenicsmemory.ui.design.color.LocalKalColors
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing
import io.github.gonbei774.calisthenicsmemory.ui.theme.TrainingColors
import io.github.gonbei774.calisthenicsmemory.ui.theme.motionEnabled
import kotlin.math.max
import kotlin.math.min

/** The parts of the figure a muscle colours. */
private enum class Part { TORSO, NECK, UPPER_ARM, FOREARM, THIGH, SHIN }

private val Muscle.part: Part
    get() = when (this) {
        Muscle.CHEST, Muscle.LATS, Muscle.MIDDLE_BACK, Muscle.LOWER_BACK, Muscle.ABDOMINALS, Muscle.TRAPS -> Part.TORSO
        Muscle.NECK -> Part.NECK
        Muscle.SHOULDERS, Muscle.BICEPS, Muscle.TRICEPS -> Part.UPPER_ARM
        Muscle.FOREARMS -> Part.FOREARM
        Muscle.QUADRICEPS, Muscle.HAMSTRINGS, Muscle.GLUTES, Muscle.ADDUCTORS, Muscle.ABDUCTORS -> Part.THIGH
        Muscle.CALVES -> Part.SHIN
    }

private class FigureColors(val near: Color, val far: Color, val working: Color, val farWorking: Color, val gear: Color, val soft: Color, val floor: Color)

@Composable
private fun figureColors(): FigureColors {
    val scheme = MaterialTheme.colorScheme
    // Two greys of its own: in high contrast the text colours are too alike, and too close to the muscle colour.
    val ground = scheme.surfaceContainerHigh
    return FigureColors(
        near = lerp(scheme.onSurface, ground, 0.15f), far = lerp(scheme.onSurface, ground, 0.45f), working = TrainingColors.muscle(3), farWorking = TrainingColors.muscle(2),
        gear = LocalKalColors.current.border, soft = scheme.primary, floor = scheme.outline,
    )
}

/**
 * How a step is done, as a moving figure: the parts doing the work are in the muscle map's colour. With
 * animations off it holds the working position. Decorative: the steps are always written out beside it.
 */
@Composable
fun ExerciseAnimation(step: CatalogueStep, modifier: Modifier = Modifier, ratio: Float = 1.6f) {
    val context = LocalContext.current
    val motion = remember(step.id) { ExerciseMotions.of(context, step.id) } ?: return
    val playing = motionEnabled() && motion.duration > 0
    var time by remember(step.id) { mutableLongStateOf(0L) }
    if (playing) {
        LaunchedEffect(step.id) {
            val start = withInfiniteAnimationFrameMillis { it }
            while (true) withInfiniteAnimationFrameMillis { time = it - start }
        }
    }
    val colors = figureColors()
    val parts = remember(step.id) { step.primaryMuscles.map { it.part }.toSet() }
    Box(
        modifier.fillMaxWidth().aspectRatio(ratio).clip(MaterialTheme.shapes.large)
            .background(MaterialTheme.colorScheme.surfaceContainerHigh).padding(Spacing.m).clearAndSetSemantics {},
    ) {
        // Reading the time only while drawing keeps the rest of the screen from recomposing every frame.
        Canvas(Modifier.fillMaxSize()) { figure(motion, if (playing) motion.at(time) else motion.still, colors, parts) }
    }
}

/** The step's working position, small enough for a list or a tree. */
@Composable
fun ExerciseThumbnail(step: CatalogueStep, modifier: Modifier = Modifier, tint: Color = MaterialTheme.colorScheme.onSurface) {
    val context = LocalContext.current
    val motion = remember(step.id) { ExerciseMotions.of(context, step.id) } ?: return
    val colors = figureColors()
    val plain = remember(tint, colors.gear) { FigureColors(tint, tint, tint, tint, colors.gear, colors.gear, colors.gear) }
    // Straps and walls run on past the picture, so it ends at its own edge.
    Canvas(modifier.clipToBounds().clearAndSetSemantics {}) { figure(motion, motion.still, plain, emptySet(), still = true) }
}

/** The step's working position on a quiet tile, so a list can be scanned by shape. */
@Composable
fun StepPicture(step: CatalogueStep, modifier: Modifier = Modifier, size: Dp = 48.dp) {
    Box(modifier.size(size).clip(MaterialTheme.shapes.medium).background(MaterialTheme.colorScheme.secondaryContainer).padding(Spacing.xs)) {
        ExerciseThumbnail(step, Modifier.fillMaxSize(), MaterialTheme.colorScheme.onSecondaryContainer)
    }
}

/** An exercise in a list: its step's picture, or for one of the person's own the shape of its movement. */
@Composable
fun ExercisePicture(exercise: Exercise, modifier: Modifier = Modifier, size: Dp = 48.dp) {
    val step = exercise.catalogId?.let { Catalogue.step(it) }
    if (step != null) {
        StepPicture(step, modifier, size)
    } else {
        val family = WeeklyReview.familyOf(exercise)
        Box(modifier.size(size), contentAlignment = Alignment.Center) {
            KalPatternGlyph(family?.glyph() ?: PatternGlyph.Own, family?.icon() ?: AppIcons.Exercise, size = size * 0.85f)
        }
    }
}

private fun DrawScope.figure(motion: ExerciseMotion, joints: Joints, colors: FigureColors, working: Set<Part>, still: Boolean = false) {
    val (left, bottom, right, top) = if (still) motion.stillBounds() else motion.bounds
    val scale = min(min(size.width / (right - left), size.height / (top - bottom)), size.height / (if (still) SMALLEST_STILL else SMALLEST_VIEW))
    val middle = (left + right) / 2
    // Small limbs are drawn a little heavier, so they still read as a figure.
    val weight = if (still) 1.25f else 1f
    // Standing on the lower edge when there is a floor, else in the middle.
    val base = if (motion.floor && !still) size.height else size.height / 2 + (top - bottom) * scale / 2
    fun at(p: Point) = Offset(size.width / 2 + (p.x - middle) * scale, base - (p.y - bottom) * scale)
    fun line(color: Color, width: Float, vararg points: Point) {
        val path = Path().apply {
            points.forEachIndexed { i, p -> at(p).let { if (i == 0) moveTo(it.x, it.y) else lineTo(it.x, it.y) } }
        }
        drawPath(path, color, style = Stroke(max(width * weight * scale, 1f), cap = StrokeCap.Round, join = StrokeJoin.Round))
    }

    gear(motion, joints, colors, scale, ::at)
    fun limb(i: Int, color: Color, hot: Color) {
        fun of(part: Part) = if (part in working) hot else color
        val leg = joints.legs[i]
        val arm = joints.arms[i]
        line(of(Part.SHIN), 6f, leg.ankle, leg.toe)
        line(of(Part.SHIN), 9f, leg.knee, leg.ankle)
        line(of(Part.THIGH), 12.5f, leg.hip, leg.knee)
        line(of(Part.FOREARM), 7f, arm.elbow, arm.hand)
        line(of(Part.UPPER_ARM), 9f, arm.shoulder, arm.elbow)
    }
    if (!motion.facing) limb(1, colors.far, colors.farWorking)
    val body = if (Part.TORSO in working) colors.working else colors.near
    line(if (Part.NECK in working) colors.working else colors.near, 7f, joints.neck, joints.head)
    val spine = Path().apply {
        val hip = at(joints.hip)
        val neck = at(joints.neck)
        val bend = at(Point((joints.hip.x + joints.neck.x) / 2 + 2 * joints.bow.x, (joints.hip.y + joints.neck.y) / 2 + 2 * joints.bow.y))
        moveTo(hip.x, hip.y)
        quadraticTo(bend.x, bend.y, neck.x, neck.y)
    }
    drawPath(spine, body, style = Stroke((if (motion.facing) 22f else 17f) * weight * scale, cap = StrokeCap.Round))
    if (motion.facing) {
        line(body, 11f, joints.arms[0].shoulder, joints.arms[1].shoulder)
        // Facing us neither side is behind the other.
        limb(1, colors.near, colors.working)
    }
    drawCircle(colors.near, ExerciseMotion.HEAD * scale, at(joints.head))
    limb(0, colors.near, colors.working)
}

private fun DrawScope.gear(motion: ExerciseMotion, joints: Joints, colors: FigureColors, scale: Float, at: (Point) -> Offset) {
    val thick = max(3f * scale, 1f)
    fun line(a: Offset, b: Offset, color: Color = colors.gear, width: Float = thick) = drawLine(color, a, b, width, StrokeCap.Round)
    fun pad(p: Point) = line(at(Point(p.x - 9, p.y - 5)), at(Point(p.x + 9, p.y - 5)), colors.soft, 4f * scale)
    if (motion.floor) at(Point(0f, -4f)).let { line(Offset(0f, it.y), Offset(size.width, it.y), colors.floor, max(2f * scale, 1f)) }
    val hands = joints.arms.map { it.hand }
    val ankles = joints.legs.map { it.ankle }
    motion.props.forEach { (kind, v) ->
        when (kind) {
            PropKind.BAR -> drawCircle(colors.gear, 4f * scale, at(Point(v[0], v[1])))
            PropKind.BAR_WIDE -> line(at(Point(v[0], v[2])), at(Point(v[1], v[2])))
            PropKind.PARALLEL -> line(at(Point(v[0] - 45, v[1])), at(Point(v[0] + 45, v[1])))
            PropKind.BENCH -> {
                val corner = at(Point(v[0], v[3]))
                val end = at(Point(v[1], v[2]))
                drawRoundRect(
                    colors.gear, corner, Size(end.x - corner.x, end.y - corner.y),
                    androidx.compose.ui.geometry.CornerRadius(4f * scale), style = Stroke(thick),
                )
            }
            PropKind.WALL, PropKind.POLE -> at(Point(v[0], 0f)).x.let { line(Offset(it, 0f), Offset(it, if (motion.floor) at(Point(0f, -4f)).y else size.height)) }
            PropKind.RINGS -> hands.forEach { hand ->
                val top = Point(if (motion.facing) hand.x else v[0], v[1])
                line(at(top), at(hand), width = max(1.5f * scale, 1f))
                drawCircle(colors.gear, 6f * scale, at(hand), style = Stroke(2f * scale))
            }
            PropKind.BAND -> line(at(Point(v[0], v[1])), at(Point(v[2], v[3])), colors.soft)
            PropKind.BAND_HAND -> line(at(Point(v[0], v[1])), at(hands[0]), colors.soft)
            PropKind.BAND_HANDS -> line(at(hands[0]), at(hands[1]), colors.soft)
            PropKind.BAND_FOOT -> line(at(Point(v[0], v[1])), at(ankles[0]), colors.soft)
            PropKind.BAND_FEET -> line(at(ankles[0]), at(ankles[1]), colors.soft)
            PropKind.SLIDER_HANDS -> hands.forEach(::pad)
            PropKind.SLIDER_FEET -> ankles.forEach(::pad)
            PropKind.WEIGHT -> {
                line(at(joints.hip), at(Point(joints.hip.x, joints.hip.y - 32)), width = max(1.5f * scale, 1f))
                drawCircle(colors.gear, 11f * scale, at(Point(joints.hip.x, joints.hip.y - 41)))
            }
        }
    }
}

/** A lying figure is not blown up past the size a standing one would have in a view this many units tall. */
private const val SMALLEST_VIEW = 110f
private const val SMALLEST_STILL = 60f
