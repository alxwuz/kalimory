package io.github.gonbei774.calisthenicsmemory.data

import android.content.Context
import androidx.core.content.edit
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Equipment
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Placement

/** How much someone trains when they first open the app. */
enum class TrainingNow { RARELY, SOMETIMES, OFTEN }

/** What someone trains for, and what a ready-made workout is good at. */
enum class TrainingGoal { STRENGTH, SKILLS, FITNESS, MOBILITY }

/** What the welcome guide asked about the person. Every answer is optional, and it only decides which workouts are suggested. */
data class TrainingProfile(
    val birthYear: Int? = null,
    val now: TrainingNow? = null,
    val goal: TrainingGoal? = null,
    /** How long a workout may take. */
    val minutes: Int? = null,
    /** The best single set by chain, for [Placement]. */
    val best: Map<String, Int> = emptyMap(),
) {
    val isEmpty: Boolean get() = this == TrainingProfile()
}

/** Everything the welcome guide asks, as the person left it. */
data class GuideAnswers(
    val profile: TrainingProfile = TrainingProfile(),
    val weightG: Int? = null,
    /** Training days a week, the app's weekly goal. */
    val days: Int? = null,
    /** Null until chosen; empty means no equipment. */
    val owned: Set<Equipment>? = null,
) {
    val best: Map<String, Int> get() = profile.best
}

class TrainingProfilePreferences(context: Context) {
    private val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)

    fun get() = TrainingProfile(
        birthYear = prefs.getInt(KEY_BIRTH_YEAR, 0).takeIf { it > 0 },
        now = TrainingNow.entries.firstOrNull { it.name == prefs.getString(KEY_NOW, null) },
        goal = TrainingGoal.entries.firstOrNull { it.name == prefs.getString(KEY_GOAL, null) },
        minutes = prefs.getInt(KEY_MINUTES, 0).takeIf { it > 0 },
        best = Placement.questions.map { it.chainId }.filter { prefs.contains(KEY_BEST + it) }.associateWith { prefs.getInt(KEY_BEST + it, 0) },
    )

    fun set(profile: TrainingProfile) = prefs.edit {
        // An answer taken back is forgotten.
        clear()
        profile.birthYear?.let { putInt(KEY_BIRTH_YEAR, it) }
        profile.now?.let { putString(KEY_NOW, it.name) }
        profile.goal?.let { putString(KEY_GOAL, it.name) }
        profile.minutes?.let { putInt(KEY_MINUTES, it) }
        // A row left at 0 says nothing.
        profile.best.filterValues { it != 0 }.forEach { (chain, sets) -> putInt(KEY_BEST + chain, sets) }
    }

    private companion object {
        const val PREFS_NAME = "training_profile"
        const val KEY_BIRTH_YEAR = "birth_year"
        const val KEY_NOW = "now"
        const val KEY_GOAL = "goal"
        const val KEY_MINUTES = "minutes"
        const val KEY_BEST = "best_"
    }
}
