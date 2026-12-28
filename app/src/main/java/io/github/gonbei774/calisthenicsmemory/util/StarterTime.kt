package io.github.gonbei774.calisthenicsmemory.util

import io.github.gonbei774.calisthenicsmemory.data.ProgramExercise
import io.github.gonbei774.calisthenicsmemory.data.ProgramLoop
import io.github.gonbei774.calisthenicsmemory.data.catalogue.CatalogueStep
import io.github.gonbei774.calisthenicsmemory.data.catalogue.offered
import io.github.gonbei774.calisthenicsmemory.data.catalogue.recommendedRestSeconds

/** The minutes a day of a ready-made workout takes, by the app's one estimate, before it is added as a program (ProgramActions.addStarter). */
fun starterMinutes(day: List<List<CatalogueStep>>, startCountdownSeconds: Int): Int {
    val steps = day.flatten().associate { it to it.offered("", "") }
    val loops = mutableListOf<ProgramLoop>()
    val exercises = day.flatMapIndexed { index, members ->
        val superset = members.size > 1
        val loopId = index + 1L
        if (superset) {
            loops += ProgramLoop(id = loopId, programId = 0, sortOrder = index, rounds = members.maxOf { it.working.sets }, restBetweenRounds = members.maxOf { it.recommendedRestSeconds() })
        }
        members.mapIndexed { position, step ->
            ProgramExercise(
                programId = 0, exerciseId = steps.getValue(step).id, sortOrder = if (superset) position else index,
                sets = if (superset) 1 else step.working.sets, targetValue = step.working.value,
                intervalSeconds = if (superset) 0 else step.recommendedRestSeconds(), loopId = loopId.takeIf { superset },
            )
        }
    }
    return ProgramTimeEstimator.formatMinutes(ProgramTimeEstimator.estimateSeconds(exercises, loops, steps.values.associateBy { it.id }, startCountdownSeconds))
}
