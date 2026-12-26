package io.github.gonbei774.calisthenicsmemory.util

import android.annotation.SuppressLint
import android.content.Context
import android.content.res.Configuration
import java.util.Locale

/**
 * The app's text is English only. [context] is returned unchanged when the phone is set to English,
 * and otherwise in English with the phone's region, so dates and weekday names are English too while
 * the first day of the week and the date order still follow the region. Every component with its own
 * base context applies it in attachBaseContext: the application, the activity and the workout service.
 */
// The app ships one language; there are no language splits to download.
@SuppressLint("AppBundleLocaleChanges")
fun withEnglishText(context: Context): Context {
    val system = context.resources.configuration.locales[0]
    if (system.language == "en") return context
    // A new locale, so the phone's own digits and calendar do not come along: digits are Western.
    val english = Locale("en", system.country)
    Locale.setDefault(english)
    // Only the locale is overridden, so rotation, the dark theme and the font size still follow the phone.
    val override = Configuration().apply {
        fontScale = 0f
        setLocale(english)
    }
    return context.createConfigurationContext(override)
}
