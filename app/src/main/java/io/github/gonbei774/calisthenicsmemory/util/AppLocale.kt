package io.github.gonbei774.calisthenicsmemory.util

import android.annotation.SuppressLint
import android.app.LocaleManager
import android.content.Context
import android.content.res.Configuration
import android.os.Build
import android.os.LocaleList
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
    // The phone's regional choices, such as the first day of the week, stay; its digits and calendar do not.
    val english = Locale.Builder().setLanguage("en").setRegion(system.country)
        .apply { system.unicodeLocaleKeys.filter { it != "nu" && it != "ca" }.forEach { setUnicodeLocaleKeyword(it, system.getUnicodeLocaleType(it)) } }
        .build()
    Locale.setDefault(english)
    // Only the locale is overridden, so rotation, the dark theme and the font size still follow the phone.
    val override = Configuration().apply {
        fontScale = 0f
        setLocale(english)
    }
    return context.createConfigurationContext(override)
}

/** An older version kept its language with the system (Android 13+). It would hide the phone's region, so it is cleared. */
fun forgetOldAppLanguage(context: Context) {
    if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) return
    val locales = context.getSystemService(LocaleManager::class.java) ?: return
    if (!locales.applicationLocales.isEmpty) locales.applicationLocales = LocaleList.getEmptyLocaleList()
}
