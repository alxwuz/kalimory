package io.github.gonbei774.calisthenicsmemory.util

import android.app.Application
import android.content.res.Configuration
import androidx.test.core.app.ApplicationProvider
import java.time.DayOfWeek
import java.time.Month
import java.time.format.TextStyle
import java.time.temporal.WeekFields
import java.util.Locale
import org.junit.Assert.assertEquals
import org.junit.Assert.assertSame
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
class AppLocaleTest {
    private fun phone(tag: String) = ApplicationProvider.getApplicationContext<Application>().createConfigurationContext(
        Configuration().apply {
            fontScale = 0f
            setLocale(Locale.forLanguageTag(tag))
        }
    )

    @Test fun `a German phone reads English and keeps its region's week`() {
        val default = Locale.getDefault()
        try {
            val locale = withEnglishText(phone("de-DE")).resources.configuration.locales[0]
            assertEquals("en-DE", locale.toLanguageTag())
            assertEquals("December", Month.DECEMBER.getDisplayName(TextStyle.FULL, locale))
            assertEquals(DayOfWeek.MONDAY, WeekFields.of(locale).firstDayOfWeek)
        } finally {
            Locale.setDefault(default)
        }
    }

    @Test fun `the phone's own first day of the week stays, its digits do not`() {
        val default = Locale.getDefault()
        try {
            val locale = withEnglishText(phone("ar-EG-u-fw-mon-nu-arab")).resources.configuration.locales[0]
            assertEquals("en-EG-u-fw-mon", locale.toLanguageTag())
        } finally {
            Locale.setDefault(default)
        }
    }

    @Test fun `an English phone is left as it is`() {
        val english = phone("en-GB")
        assertSame(english, withEnglishText(english))
    }
}
