package io.github.gonbei774.calisthenicsmemory.service

import android.app.Application
import android.content.res.Configuration
import androidx.test.core.app.ApplicationProvider
import io.github.gonbei774.calisthenicsmemory.workout.SpokenCue
import io.github.gonbei774.calisthenicsmemory.workout.SpokenSet
import io.github.gonbei774.calisthenicsmemory.workout.text
import java.util.Locale
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/** What is said: counts agree with their noun, and a side is named. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "en")
class SpokenCueWordsTest {
    private val application = ApplicationProvider.getApplicationContext<Application>()

    private fun labels(locale: Locale) = AndroidSpokenCueLabels(
        application.createConfigurationContext(Configuration(application.resources.configuration).apply { setLocale(locale) }),
    )

    @Test fun `english`() {
        val en = labels(Locale.ENGLISH)
        assertEquals("Set 2 of 3", SpokenCue.Set(SpokenSet(2, 3, null)).text(en))
        assertEquals("Set 1 of 3, Left", SpokenCue.Set(SpokenSet(1, 3, "Left")).text(en))
        assertEquals("Rest, 45 seconds", SpokenCue.Rest(45).text(en))
        assertEquals("Rest, 1 second", SpokenCue.Rest(1).text(en))
        assertEquals("Rest, 4 minutes", SpokenCue.Rest(240).text(en))
        assertEquals("Rest, 1 minute 30 seconds", SpokenCue.Rest(90).text(en))
        assertEquals("Work, 30 seconds", SpokenCue.Work(30).text(en))
    }
}
