package io.github.gonbei774.calisthenicsmemory.ui.screens.view

import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.time.YearMonth
import java.util.Locale

/** The calendar's month title: the month's name, then the year. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
class CalendarTitleTest {
    private val november = YearMonth.of(2026, 11)

    @Test fun `English puts the month first`() = assertEquals("November 2026", formatYearMonth(november, Locale.ENGLISH))
}
