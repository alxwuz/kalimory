package io.github.gonbei774.calisthenicsmemory.data.catalogue

import io.github.gonbei774.calisthenicsmemory.R
import io.github.gonbei774.calisthenicsmemory.data.v2.ExerciseKind
import io.github.gonbei774.calisthenicsmemory.data.v2.Laterality
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.w3c.dom.Element
import java.io.File
import javax.xml.parsers.DocumentBuilderFactory

/**
 * Rules every catalogue entry must keep as it grows (#166), checked against the real files so a
 * contributor sees what to fix before review. Structure is in [CatalogueTest].
 */
class CatalogueValidatorTest {
    private val res = File("src/main/res").let { if (it.exists()) it else File("app/src/main/res") }
    private val steps = Catalogue.chains.flatMap { chain -> chain.steps.map { chain to it } }

    private fun strings(dir: String): Map<String, String> {
        val document = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(File(res, "$dir/catalogue_strings.xml"))
        val nodes = document.getElementsByTagName("string")
        return (0 until nodes.length).associate { i -> (nodes.item(i) as Element).let { it.getAttribute("name") to it.textContent } }
    }

    private val english = strings("values")

    /** Names compare without case, spaces, punctuation or a trailing plural s, so "Wall slide" and "Wall slides" are one name. */
    private fun normal(name: String) = name.lowercase().filter { it.isLetterOrDigit() }.removeSuffix("s")

    @Test fun `step names are unique`() {
        val names = steps.map { (_, step) -> step.id to english.getValue(resName(step.name)) }
        val clashes = names.groupBy { normal(it.second) }.filterValues { it.size > 1 }.values.map { group -> group.map { it.first } }
        assertEquals("Steps with the same name (a duplicate name is refused by the library for the same kind)", emptyList<List<String>>(), clashes)
    }

    @Test fun `chain names are unique`() {
        val names = Catalogue.chains.map { it.id to english.getValue(resName(it.name)) }
        val clashes = names.groupBy { normal(it.second) }.filterValues { it.size > 1 }.values.map { group -> group.map { it.first } }
        assertEquals(emptyList<List<String>>(), clashes)
    }

    @Test fun `every step says how to do it and what goes wrong`() {
        steps.forEach { (_, step) ->
            val cues = english.getValue(resName(step.cues)).split("\\n")
            val mistakes = english.getValue(resName(step.mistakes)).split("\\n")
            assertTrue("${step.id}: ${cues.size} steps", cues.size in 4..6)
            assertTrue("${step.id}: ${mistakes.size} mistakes", mistakes.size in 2..3)
            (cues + mistakes).forEach { cue -> assertTrue("${step.id}: '$cue'", cue.isNotBlank() && cue == cue.trim() && !cue.contains("  ")) }
        }
    }

    @Test fun `names and descriptions stay a length the screens can hold`() {
        steps.forEach { (_, step) ->
            val name = english.getValue(resName(step.name))
            val description = english.getValue(resName(step.description))
            assertTrue("${step.id} name ${name.length}", name.length <= 32)
            assertTrue("${step.id} description ${description.length}", description.length in 40..160 && description.endsWith("."))
        }
    }

    @Test fun `standards are sensible for the kind of work`() {
        steps.forEach { (_, step) ->
            val (w, m) = step.working to step.moveOn
            assertTrue("${step.id} sets", w.sets in 1..5 && m.sets in 1..5)
            assertTrue("${step.id} value", w.value >= 1 && w.value < m.value)
            if (step.kind == ExerciseKind.ISOMETRIC) assertTrue("${step.id} hold", m.value <= 120)
            else assertTrue("${step.id} reps", m.value <= 50)
        }
    }

    @Test fun `muscles are one to three primary, few secondary and never both`() {
        steps.forEach { (_, step) ->
            assertTrue("${step.id} primary", step.primaryMuscles.size in 1..3)
            assertTrue("${step.id} secondary", step.secondaryMuscles.size <= 6)
            assertTrue("${step.id} overlap", step.primaryMuscles.intersect(step.secondaryMuscles).isEmpty())
        }
    }

    @Test fun `no catalogue string carries a format placeholder`() {
        english.forEach { (key, text) -> assertTrue(key, !text.contains('%') && !text.contains('{')) }
    }

    @Test fun `wording that invites unsafe training is not used`() {
        // Whole phrases only: "never bounce" is a safe cue and must stay allowed.
        val banned = listOf("until it hurts", "lock your knees", "force the", "bounce into", "jerk the")
        english.values.forEach { text -> banned.forEach { assertTrue("'$it' in: $text", !text.lowercase().contains(it)) } }
    }

    @Test fun `a rep-counted move that alternates sides says what counts as one rep`() {
        val alternates = Regex("alternat|switch(ing)? (sides|legs|arms)|side to side|one side and then the other|opposite", RegexOption.IGNORE_CASE)
        val problems = steps.filter { (chain, step) -> step.kind == ExerciseKind.DYNAMIC && chain.pattern != MovementPattern.MOBILITY }
            .filter { (_, step) -> step.laterality == Laterality.BILATERAL }
            .filter { (_, step) ->
                val text = english.getValue(resName(step.description)) + "\n" + english.getValue(resName(step.cues))
                alternates.containsMatchIn(text) && !Regex("one rep|counts as (one|a)", RegexOption.IGNORE_CASE).containsMatchIn(text)
            }.map { it.second.id }
        assertEquals("alternating steps that never say what one rep is (say e.g. \"Both sides count as one rep\")", emptyList<String>(), problems)
    }

    @Test fun `every id that has shipped still resolves`() {
        val ledger = File("../scripts/catalogue/released_ids.txt").let { if (it.exists()) it else File("scripts/catalogue/released_ids.txt") }
        val ids = ledger.readLines().filter { it.isNotBlank() && !it.startsWith("#") }
        assertTrue("ledger has ${ids.size} ids", ids.size > 100)
        assertEquals("Ids were removed or renamed; an id is never reused", emptyList<String>(), ids.filter { Catalogue.step(it) == null })
    }

    /** The resource entry name of a string id, from the English file by its text (names are unique keys). */
    private fun resName(id: Int): String = names.getValue(id)

    private val names: Map<Int, String> by lazy {
        val fields = R.string::class.java.fields
        fields.filter { it.name.startsWith("cat_") }.associate { it.getInt(null) to it.name }
    }
}
