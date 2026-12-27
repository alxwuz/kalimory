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
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.clearAndSetSemantics
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueStep
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Muscle
import io.github.gonbei774.calisthenicsmemory.data.motion.ExerciseMotions
import io.github.gonbei774.calisthenicsmemory.ui.theme.Spacing
import io.github.gonbei774.calisthenicsmemory.ui.theme.figureColors
import io.github.gonbei774.calisthenicsmemory.ui.theme.motionEnabled

/** How hard each muscle of the step works: fully, or helping. */
private fun CatalogueStep.effort(): Map<Muscle, Float> = secondaryMuscles.associateWith { .5f } + primaryMuscles.associateWith { 1f }

/**
 * How a step is done, as a moving figure: the parts doing the work are red. With
 * animations off it holds the working position. Decorative: the steps are always written out beside it.
 */
@Composable
fun ExerciseAnimation(step: CatalogueStep, modifier: Modifier = Modifier, ratio: Float = 1.6f) {
    val context = LocalContext.current
    val motion = remember(step.id) { ExerciseMotions.of(context, step.id) } ?: return
    val playing = motionEnabled() && motion.duration > 0
    var time by remember(step.id) { mutableLongStateOf(0L) }
    // Scrolled out of sight it rests, and carries on from there.
    var seen by remember { mutableStateOf(true) }
    if (playing && seen) {
        LaunchedEffect(step.id) {
            val start = withInfiniteAnimationFrameMillis { it } - time
            // Sixty pictures a second is smooth; a faster screen would only cost battery.
            var last = 0L
            while (true) withInfiniteAnimationFrameMillis { now ->
                if (now - last >= FRAME_MILLIS) {
                    last = now
                    time = motion.settled(now - start)
                }
            }
        }
    }
    val colors = figureColors()
    val effort = remember(step.id) { step.effort() }
    Box(
        modifier.fillMaxWidth().aspectRatio(ratio).onGloballyPositioned { seen = !it.boundsInWindow().isEmpty }.clip(MaterialTheme.shapes.large)
            .background(colors.ground).clearAndSetSemantics {},
    ) {
        // Reading the time only while drawing keeps the rest of the screen from recomposing every frame.
        Canvas(Modifier.fillMaxSize()) { drawFigure(motion, if (playing) motion.at(time) else motion.still, effort, colors, still = false, along = if (playing) motion.along(time) else 0f) }
    }
}

/** The step's working position, small enough for a list or a tree. */
@Composable
fun ExerciseThumbnail(step: CatalogueStep, modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val motion = remember(step.id) { ExerciseMotions.of(context, step.id) } ?: return
    val colors = figureColors()
    val effort = remember(step.id) { step.effort() }
    // Straps and walls run on past the picture, so it ends at its own edge.
    Canvas(modifier.clipToBounds().clearAndSetSemantics {}) { drawFigure(motion, motion.still, effort, colors, still = true) }
}

/** The step's working position on a quiet tile, so a list can be scanned by shape. */
@Composable
fun StepPicture(step: CatalogueStep, modifier: Modifier = Modifier, size: Dp = 48.dp) {
    Box(modifier.size(size).clip(MaterialTheme.shapes.medium).background(figureColors().ground).padding(Spacing.xs)) {
        ExerciseThumbnail(step, Modifier.fillMaxSize())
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

private const val FRAME_MILLIS = 15L
