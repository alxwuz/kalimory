package io.github.gonbei774.calisthenicsmemory.ui.screens

/** One accepted problem: where it shows, how its text starts, and why it is accepted for now. */
internal data class KnownProblem(val screen: String, val locale: String, val start: String, val reason: String)

/**
 * Problems the catalogue audit reports that are accepted until the redesign slice that removes
 * them. The list may only shrink: a new defect is fixed, never added here, and an entry that no
 * longer occurs fails [ScreenCatalogueTest] until it is deleted.
 */
internal object ScreenCatalogueKnown {
    val all = listOf(
        // Found when pseudo-locales were added: en-XA is long accented text.
        KnownProblem("ProgramEdit", "en-rXA", "\"[Ŕéšţ »60« š", "The rest value and unit in a program row are cut"),
    )

    fun matching(screen: String, locale: String) = all.filter { it.screen == screen && it.locale == locale }
}
