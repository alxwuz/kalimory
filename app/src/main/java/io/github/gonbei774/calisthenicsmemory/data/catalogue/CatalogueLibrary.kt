package io.github.gonbei774.calisthenicsmemory.data.catalogue

import androidx.room.withTransaction
import io.github.gonbei774.calisthenicsmemory.data.AppDatabase
import io.github.gonbei774.calisthenicsmemory.data.Exercise
import io.github.gonbei774.calisthenicsmemory.data.ExerciseGroup
import io.github.gonbei774.calisthenicsmemory.data.v2.ExerciseKind
import io.github.gonbei774.calisthenicsmemory.data.v2.Laterality

/** A step's text in the user's language when it is added; the library keeps it as written then. */
data class CatalogueStepText(val name: String, val description: String, val chainName: String)

sealed interface CatalogueAddResult {
    val exerciseId: Long

    /** A new library exercise, linked to the step. */
    data class Added(override val exerciseId: Long) : CatalogueAddResult

    /** The user already had an exercise of that name and kind; it is now linked instead of duplicated. */
    data class Linked(override val exerciseId: Long) : CatalogueAddResult

    /** The step was already in the library. */
    data class AlreadyInLibrary(override val exerciseId: Long) : CatalogueAddResult

    /** An exercise of that name and kind exists but is linked to another step; nothing changed. */
    data class NameTaken(override val exerciseId: Long) : CatalogueAddResult
}

/** The step as an exercise of the library: its chain is the group, its difficulty the level, its move-on standard the target. */
private fun CatalogueStep.toExercise(name: String, chainName: String) = Exercise(
    name = name,
    type = if (kind == ExerciseKind.ISOMETRIC) "Isometric" else "Dynamic",
    group = chainName,
    sortOrder = difficulty,
    laterality = if (laterality == Laterality.UNILATERAL) "Unilateral" else "Bilateral",
    targetSets = moveOn.sets,
    targetValue = moveOn.value,
    // A rest that suits the step, rather than the app-wide default.
    restInterval = recommendedRestSeconds(),
    catalogId = id,
)

/** Below every id the library or a deleted exercise can have. */
private const val OFFER_IDS = -(1L shl 40)
private val places: Map<String, Int> by lazy { Catalogue.steps.withIndex().associate { (i, step) -> step.id to i } }

/** The step as a picker offers it before it is in the library: an exercise like any other, with an id of its own that is never stored. */
fun CatalogueStep.offered(name: String, chainName: String): Exercise = toExercise(name, chainName).copy(id = OFFER_IDS - places.getValue(id))

/** Whether this is a step offered from the catalogue and not yet one of the person's exercises. */
val Exercise.isOffered: Boolean get() = id <= OFFER_IDS

/**
 * Adds catalogue steps to the user's library. A step becomes an ordinary exercise: its
 * chain is the group, its difficulty the level, its move-on standard the target. The user can
 * change all of it afterwards; the link stays.
 */
object CatalogueLibrary {
    suspend fun add(database: AppDatabase, step: CatalogueStep, text: CatalogueStepText): CatalogueAddResult =
        database.withTransaction {
            val exercises = database.exerciseDao()
            exercises.getExerciseByCatalogId(step.id)?.let { return@withTransaction CatalogueAddResult.AlreadyInLibrary(it.id) }

            exercises.findExerciseByNameIgnoringCase(text.name, step.toExercise(text.name, text.chainName).type)?.let { existing ->
                return@withTransaction if (existing.catalogId == null) {
                    exercises.updateExercise(existing.copy(catalogId = step.id))
                    val sides = if (existing.laterality == "Unilateral") Laterality.UNILATERAL else Laterality.BILATERAL
                    database.workoutSessionDao().reclaimDeletedExercise(existing.id, existing.name, step.kind, sides)
                    CatalogueAddResult.Linked(existing.id)
                } else {
                    CatalogueAddResult.NameTaken(existing.id)
                }
            }

            val groups = database.exerciseGroupDao()
            if (groups.getGroupByName(text.chainName) == null) {
                // After every existing group; the group count can repeat an order once one is deleted.
                groups.insertGroup(ExerciseGroup(name = text.chainName, displayOrder = groups.nextGroupDisplayOrder()))
            }
            val id = exercises.insertExercise(
                step.toExercise(text.name, text.chainName).copy(displayOrder = exercises.getMaxDisplayOrder() + 1, description = text.description)
            )
            database.workoutSessionDao().reclaimDeletedExercise(id, text.name, step.kind, step.laterality)
            CatalogueAddResult.Added(id)
        }
}
