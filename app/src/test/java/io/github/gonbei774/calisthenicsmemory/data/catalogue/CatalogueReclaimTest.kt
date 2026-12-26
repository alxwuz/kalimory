package io.github.gonbei774.calisthenicsmemory.data.catalogue

import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import io.github.gonbei774.calisthenicsmemory.data.AppDatabase
import io.github.gonbei774.calisthenicsmemory.data.Exercise
import io.github.gonbei774.calisthenicsmemory.data.rank.Standing
import io.github.gonbei774.calisthenicsmemory.data.v2.CompatibilityHistory
import io.github.gonbei774.calisthenicsmemory.data.v2.ExerciseKind
import io.github.gonbei774.calisthenicsmemory.data.v2.HistorySet
import io.github.gonbei774.calisthenicsmemory.data.v2.Laterality
import io.github.gonbei774.calisthenicsmemory.data.v2.ManualSet
import io.github.gonbei774.calisthenicsmemory.data.v2.ManualWorkout
import io.github.gonbei774.calisthenicsmemory.data.v2.ManualWorkoutWriter
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneId

/** A step deleted from the library and added again from the catalogue gets back the sets that stayed in Progress. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
class CatalogueReclaimTest {
    private val db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), AppDatabase::class.java).allowMainThreadQueries().build()
    private val wall = Catalogue.step("push.wall")!!

    @After fun close() = db.close()

    private suspend fun add(name: String = "Wall push-up") = CatalogueLibrary.add(db, wall, CatalogueStepText(name, "", "Push-up")).exerciseId
    private suspend fun history(): List<HistorySet> = CompatibilityHistory.read(db, ZoneId.of("UTC"))
    private suspend fun standing() = Standing.of(db.exerciseDao().getAllExercises().first(), history(), emptyList())
    private suspend fun delete(id: Long) = db.exerciseDao().deleteExerciseAndTodoTasks(db.exerciseDao().getExerciseById(id)!!)

    private suspend fun train(id: Long, name: String = "Wall push-up") = ManualWorkoutWriter.write(
        db,
        ManualWorkout(
            id, name, ExerciseKind.DYNAMIC, Laterality.BILATERAL, null, null, LocalDate.of(2026, 9, 1), LocalTime.of(8, 0),
            List(wall.moveOn.sets) { ManualSet(wall.moveOn.value, null, null, null, null) }, "", 0,
        ),
        ZoneId.of("UTC"),
    )

    @Test fun `rank, XP and history come back`() = runBlocking {
        val first = add()
        train(first)
        val before = standing()
        assertTrue(wall.id in before.mastered)

        delete(first)
        assertTrue(standing().mastered.isEmpty())
        assertTrue(history().all { it.exerciseId < 0 })

        val again = add()
        assertEquals(before, standing())
        assertTrue(history().all { it.exerciseId == again })
        assertTrue(db.workoutSessionDao().observeDeletedExercises().first().isEmpty())
    }

    @Test fun `they come back to an exercise made by hand and then linked`() = runBlocking {
        val first = add()
        train(first)
        delete(first)
        val own = db.exerciseDao().insertExercise(Exercise(name = "Wall push-up", type = "Dynamic"))
        assertEquals(own, add())
        assertTrue(history().all { it.exerciseId == own })
    }

    @Test fun `another exercise's sets stay where they are`() = runBlocking {
        val first = add("Old name")
        train(first, "Old name")
        delete(first)
        add()
        assertTrue(history().all { it.exerciseId < 0 })
    }
}
