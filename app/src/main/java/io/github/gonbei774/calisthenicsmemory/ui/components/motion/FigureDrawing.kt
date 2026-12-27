package io.github.gonbei774.calisthenicsmemory.ui.components.motion

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.lerp
import io.github.gonbei774.calisthenicsmemory.data.catalogue.Muscle
import io.github.gonbei774.calisthenicsmemory.data.motion.Camera
import io.github.gonbei774.calisthenicsmemory.data.motion.ExerciseMotion
import io.github.gonbei774.calisthenicsmemory.data.motion.Joints
import io.github.gonbei774.calisthenicsmemory.data.motion.Limb
import io.github.gonbei774.calisthenicsmemory.data.motion.PropKind
import io.github.gonbei774.calisthenicsmemory.data.motion.Slice
import io.github.gonbei774.calisthenicsmemory.data.motion.Vec
import io.github.gonbei774.calisthenicsmemory.data.motion.slice
import io.github.gonbei774.calisthenicsmemory.ui.theme.FigureColors
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.acos
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.round
import kotlin.math.sign
import kotlin.math.sin
import kotlin.math.sqrt

/*
 * Draws the exercise figure: a body of rounded limbs with its working muscles, and the gear it uses. Everything is a
 * solid shape seen by the motion's camera and painted from back to front. scripts/motion/draw.py draws the same
 * picture to check the poses: change the two together.
 */

/** A circle on the screen; a run of them is a limb. Its radius is in the figure's own units. */
private class Dot(val at: Offset, val radius: Float)

/** A place along a bone, how thick the limb is there, and for a muscle how far it lies to its side. */
private class Stop(val t: Float, val radius: Float, val aside: Float = 0f)

private val UPPER_ARM = listOf(Stop(0f, 5.9f), Stop(.22f, 5.9f), Stop(.55f, 5f), Stop(1f, 4f))
private val FOREARM = listOf(Stop(0f, 4f), Stop(.25f, 4.6f), Stop(.6f, 3.7f), Stop(1f, 2.9f))
private val THIGH = listOf(Stop(0f, 8.6f), Stop(.3f, 8.6f), Stop(.65f, 7.2f), Stop(1f, 5.4f))
private val SHIN = listOf(Stop(0f, 5.2f), Stop(.28f, 5.9f), Stop(.6f, 4.6f), Stop(1f, 3.3f))
private val SHORTS = listOf(Stop(0f, 9.2f), Stop(.2f, 9.3f), Stop(.4f, 8.7f))

private val DELTOID = listOf(Stop(-.05f, 6.4f), Stop(.18f, 5.6f), Stop(.36f, 2.5f))
private val TRICEPS = listOf(Stop(.25f, 3.4f, 3f), Stop(.5f, 3.9f, 2.8f), Stop(.85f, 2.6f, 2f))
private val BICEPS = listOf(Stop(.3f, 2.8f, 3f), Stop(.58f, 3.7f, 2.6f), Stop(.9f, 2.2f, 2f))
private val GRIP = listOf(Stop(.12f, 3.2f), Stop(.3f, 3.9f), Stop(.72f, 1.8f))
private val CALF = listOf(Stop(.08f, 3f, 2.6f), Stop(.3f, 4.3f, 2.4f), Stop(.66f, 2f, 1.6f))

/** A muscle of the thigh: below the hem of the shorts, and as it shows through them. */
private class ThighMuscle(val muscle: Muscle, val bare: List<Stop>, val covered: List<Stop>)
private val THIGH_MUSCLES = listOf(
    ThighMuscle(Muscle.QUADRICEPS, listOf(Stop(.22f, 5.5f, 4.2f), Stop(.55f, 5.4f, 3.4f), Stop(.94f, 3f, 2.6f)), listOf(Stop(.18f, 5.6f, 4.6f), Stop(.42f, 5.6f, 4f))),
    ThighMuscle(Muscle.HAMSTRINGS, listOf(Stop(.25f, 5.2f, 4.4f), Stop(.6f, 4.8f, 3.6f), Stop(.95f, 2.6f, 2.6f)), listOf(Stop(.22f, 5.2f, 4.6f), Stop(.42f, 5f, 4.2f))),
    ThighMuscle(Muscle.ADDUCTORS, listOf(Stop(.05f, 5f, 4.6f), Stop(.4f, 4.4f, 3.8f), Stop(.8f, 2f, 3f)), listOf(Stop(.05f, 5f, 4.6f), Stop(.42f, 4.4f, 3.8f))),
    ThighMuscle(Muscle.ABDUCTORS, listOf(Stop(0f, 5.6f, 4f), Stop(.3f, 4.6f, 3.8f), Stop(.62f, 2f, 3.8f)), listOf(Stop(0f, 5.6f, 4.4f), Stop(.3f, 4.6f, 4.4f))),
    ThighMuscle(Muscle.GLUTES, emptyList(), listOf(Stop(-.12f, 7f, 4.5f), Stop(.1f, 6f, 4.8f), Stop(.24f, 2.5f, 5f))),
)

/** A muscle on the trunk: from [low] to [high] along the spine and [from] to [to] degrees around it, where 0 is the front. */
private class TrunkMuscle(val muscle: Muscle, val low: Float, val high: Float, val from: Float, val to: Float, val paired: Boolean = true)
private val TRUNK_MUSCLES = listOf(
    TrunkMuscle(Muscle.CHEST, .62f, .9f, 3f, 72f), TrunkMuscle(Muscle.ABDOMINALS, .16f, .6f, -34f, 34f, paired = false),
    TrunkMuscle(Muscle.LATS, .34f, .82f, 78f, 152f), TrunkMuscle(Muscle.MIDDLE_BACK, .56f, .92f, 122f, 178f),
    TrunkMuscle(Muscle.TRAPS, .84f, 1.03f, 100f, 179f), TrunkMuscle(Muscle.LOWER_BACK, .12f, .4f, 142f, 178f),
)
private val GLUTES = TrunkMuscle(Muscle.GLUTES, -.12f, .15f, 105f, 178f)

private val HELD = setOf(PropKind.RINGS, PropKind.BAND_HAND, PropKind.BAND_HANDS)
private const val LINE = 1.1f
private const val FLOOR = -4f
/** A lying figure is not blown up past the size a standing one would have in a view this many units tall. */
private const val SMALLEST_VIEW = 105f
private const val SMALLEST_STILL = 66f
private const val SMALLEST_CLOSE = 46f

/**
 * [hot] says how hard each muscle works: 1 for those doing the work, less for those that help. A [still] picture is
 * small: it is framed on its own and leaves out the ground and the soft light.
 */
internal fun DrawScope.drawFigure(motion: ExerciseMotion, joints: Joints, hot: Map<Muscle, Float>, colors: FigureColors, still: Boolean, along: Float = 0f) {
    val (left, bottom, right, top) = if (still) motion.stillBounds else motion.bounds
    val fit = if (still) 1f else .94f
    val scale = min(min(size.width * fit / (right - left), size.height * fit / (top - bottom)), size.height / (if (motion.close) SMALLEST_CLOSE else if (still) SMALLEST_STILL else SMALLEST_VIEW))
    FigurePainter(this, motion, joints, hot, colors, still, along, scale, Offset((left + right) / 2, (bottom + top) / 2)).paint(left, right)
}

private class FigurePainter(
    private val scope: DrawScope, private val motion: ExerciseMotion, private val j: Joints, private val hot: Map<Muscle, Float>,
    private val c: FigureColors, private val still: Boolean, private val along: Float, private val scale: Float, private val middle: Offset,
) {
    private val camera: Camera = motion.camera
    /** What to paint, with how near it is. */
    private val parts = mutableListOf<Pair<Float, () -> Unit>>()

    fun paint(left: Float, right: Float) {
        if (motion.floor && !still) ground(left, right)
        gear()
        for (i in 0..1) { arm(i); leg(i) }
        trunk()
        head()
        parts.sortedBy { it.first }.forEach { it.second() }
    }

    // Shapes

    private fun at(p: Vec) = Offset(
        scope.size.width / 2 + ((p dot camera.right) - middle.x) * scale,
        scope.size.height / 2 - ((p dot camera.up) - middle.y) * scale,
    )

    private fun near(p: Vec) = p dot camera.toward

    /** Adds a closed outline, always the same way round, so overlapping pieces of one path never cut holes. */
    private fun Path.loop(points: List<Offset>) {
        var area = 0f
        points.forEachIndexed { i, p -> val q = points[(i + 1) % points.size]; area += p.x * q.y - q.x * p.y }
        (if (area < 0) points.asReversed() else points).forEachIndexed { i, p -> if (i == 0) moveTo(p.x, p.y) else lineTo(p.x, p.y) }
        close()
    }

    /** A run of circles joined by their common edges. */
    private fun rounded(dots: List<Dot>, grow: Float = 0f) = Path().apply {
        fun size(d: Dot) = max(d.radius + grow, .5f) * scale
        dots.zipWithNext { a, b ->
            val r0 = size(a)
            val r1 = size(b)
            val way = b.at - a.at
            val far = way.getDistance()
            if (far > 1e-3f && far > abs(r0 - r1)) {
                val turn = atan2(way.y, way.x)
                val open = acos((r0 - r1) / far)
                fun edge(d: Dot, r: Float, angle: Float) = Offset(d.at.x + r * cos(angle), d.at.y + r * sin(angle))
                loop(listOf(edge(a, r0, turn + open), edge(b, r1, turn + open), edge(b, r1, turn - open), edge(a, r0, turn - open)))
            }
        }
        dots.forEach { addOval(Rect(it.at, size(it)), Path.Direction.Clockwise) }
    }

    private fun fill(dots: List<Dot>, color: Color, grow: Float = 0f) = scope.drawPath(rounded(dots, grow), color)

    private fun alongBone(a: Vec, b: Vec, stops: List<Stop>, side: Vec? = null) = stops.map { s ->
        val p = a + (b - a) * s.t
        Dot(at(if (side == null) p else p + side * s.aside), s.radius)
    }

    /** Light from the upper left: a smaller, lighter copy set toward it. */
    private fun shade(dots: List<Dot>, color: Color, amount: Float = .16f) {
        if (still) return
        fill(dots.map { Dot(Offset(it.at.x - it.radius * .26f * scale, it.at.y - it.radius * .3f * scale), it.radius * .52f) }, lerp(color, Color.White, amount))
    }

    /** Muscles that help are a paler shade of the ones that do the work. */
    private fun tone(muscle: Muscle, color: Color, quiet: Color) = if ((hot[muscle] ?: 0f) >= 1f) color else lerp(color, quiet, .55f)

    /** A muscle lying along a bone on its [side], inside the limb. */
    private fun strip(limb: Path, a: Vec, b: Vec, stops: List<Stop>, side: Vec, color: Color) {
        if (near(side) < -.75f) return
        scope.clipPath(limb) { drawPath(rounded(alongBone(a, b, stops, side)), color) }
    }

    private fun bent(l: Limb) = ((l.joint - l.root).unit dot (l.end - l.joint).unit) < .8f

    // Body

    private fun depthOf(l: Limb) = (near(l.root) + near(l.joint) * 2 + near(l.end)) / 4

    private fun arm(i: Int) {
        val l = j.arms[i]
        val far = near(l.root) < near(j.arms[1 - i].root) - 8
        val skin = if (far) c.farBody else c.body
        val heat = if (far) c.farMuscle else c.muscle
        val upper = alongBone(l.root, l.joint, UPPER_ARM)
        val lower = alongBone(l.joint, l.end, FOREARM)
        val palms = j.palms
        val hand = if (palms != null) listOf(Dot(at(l.end), 2.6f)) else hand(l)
        fun drawUpper() {
            val limb = rounded(upper)
            scope.drawPath(limb, skin)
            shade(upper, skin)
            if (Muscle.SHOULDERS in hot) scope.clipPath(limb) { drawPath(rounded(alongBone(l.root, l.joint, DELTOID)), tone(Muscle.SHOULDERS, heat, skin)) }
            if (Muscle.TRICEPS in hot) strip(limb, l.root, l.joint, TRICEPS, l.bend, tone(Muscle.TRICEPS, heat, skin))
            if (Muscle.BICEPS in hot) strip(limb, l.root, l.joint, BICEPS, -l.bend, tone(Muscle.BICEPS, heat, skin))
        }
        fun drawLower() {
            val limb = rounded(lower)
            scope.drawPath(limb, skin)
            shade(lower, skin)
            if (Muscle.FOREARMS in hot) scope.clipPath(limb) { drawPath(rounded(alongBone(l.joint, l.end, GRIP)), tone(Muscle.FOREARMS, heat, skin)) }
        }
        val depth = depthOf(l)
        if (palms != null) parts += max(depth, near(l.end)) + .5f to { fingers(i, palms[i], j.thumbs?.get(i) ?: j.up, skin) }
        parts += depth to {
            listOf(hand, upper, lower).forEach { fill(it, c.line, LINE) }
            fill(hand, skin)
            if (near(l.end) >= near(l.root)) {
                drawUpper()
                if (bent(l)) fill(lower.drop(1), c.line, LINE * .6f)
                drawLower()
            } else {
                drawLower()
                if (bent(l)) fill(upper.drop(1), c.line, LINE * .6f)
                drawUpper()
            }
        }
    }

    /** A hand with fingers, for exercises of the wrist and hand. [f] is the way they point, [t] the way the thumb does. */
    private fun fingers(i: Int, f: Vec, t: Vec, skin: Color) {
        val h = j.arms[i].end
        val right = (i == 0) xor motion.facing xor motion.mirror
        val inside = if (right) t cross f else f cross t
        val closed = max(j.grip, 0f)
        val bend = j.grip * (if (j.grip > 0) 165 else 70) * PI.toFloat() / 180
        fun finger(k: Int): List<Dot> {
            val root = h + f * 7.2f + t * ((1.5f - k) * 1.75f)
            // The middle finger is the longest.
            val shorter = .5f * abs(k - 1.2f)
            val middle = root + (f * cos(bend * .55f) + inside * sin(bend * .55f) + t * ((1.5f - k) * .13f * (1 - closed))) * (3.6f - shorter)
            return listOf(Dot(at(root), 1.35f), Dot(at(middle), 1.25f), Dot(at(middle + (f * cos(bend) + inside * sin(bend)) * (3.2f - shorter)), 1f))
        }
        val thumb = listOf(
            Dot(at(h + f * 2.4f + t * 2.2f), 1.6f), Dot(at(h + f * 4.6f + t * (5.2f - 2.4f * closed) + inside * (2.4f * closed)), 1.4f),
            Dot(at(h + f * (7f - .8f * closed) + t * (6.6f - 6 * closed) + inside * (3.6f * closed)), 1.1f),
        )
        val palm = listOf(
            Dot(at(h + f * .6f), 2.6f), Dot(at(h + f * 3.4f + t * 1.5f), 2.6f), Dot(at(h + f * 6.4f + t * 2.2f), 1.9f),
            Dot(at(h + f * 6.4f - t * 2.4f), 1.8f), Dot(at(h + f * 3.4f - t * 1.2f), 2.6f), Dot(at(h + f * .6f), 2.6f),
        )
        val all = (0..3).sortedBy { near(t * (1.5f - it)) }.map(::finger)
        // Seen from inside, the fingers and thumb lie over the palm.
        val open = near(inside) > 0
        (if (open) listOf(palm) + all + listOf(thumb) else listOf(thumb) + all + listOf(palm)).forEach {
            fill(it, c.line, .55f)
            fill(it, skin)
        }
    }

    /** Flat on the floor, a fist around what it holds, or loose. */
    private fun hand(l: Limb): List<Dot> {
        val h = l.end
        val way = (l.end - l.joint).unit
        return when {
            (motion.floor && h.y < 6.5f || onTop(h)) && way.y < -.4f -> {
                val fingers = when {
                    j.up.y < -.7f -> -j.chestFront
                    j.up.y > .7f -> j.chestFront
                    // On the back the fingers point to the feet.
                    j.chestFront.y > .5f -> -j.up
                    else -> j.up
                }.copy(y = 0f).let { if (it.length > .1f) it.unit else Vec(1f, 0f, 0f) }
                listOf(Dot(at(h), 3f), Dot(at(h + fingers * 6f), 2.6f))
            }
            holds(h) -> listOf(Dot(at(h - way), 3.4f), Dot(at(h + way * 1.2f), 3.9f))
            else -> listOf(Dot(at(h), 3f), Dot(at(h + way * 3.5f), 3.5f), Dot(at(h + way * 7f), 2.4f))
        }
    }

    private fun onTop(h: Vec) = motion.props.any { (kind, v) -> kind == PropKind.BENCH && h.x > v[0] - 3 && h.x < v[1] + 3 && h.y - v[3] in -2f..5f }

    private fun holds(h: Vec) = motion.props.any { (kind, v) ->
        when (kind) {
            in HELD -> true
            PropKind.BAR, PropKind.LOW_BAR -> hypot(h.x - v[0], h.y - v[1]) < 6
            PropKind.BAR_WIDE, PropKind.PARALLEL -> abs(h.y - v.last()) < 6
            PropKind.POLE -> abs(h.x - v[0]) < 7
            else -> false
        }
    }

    private fun leg(i: Int) {
        val l = j.legs[i]
        val toe = j.toes[i]
        val far = near(l.root) < near(j.legs[1 - i].root) - 4
        val skin = if (far) c.farBody else c.body
        val heat = if (far) c.farMuscle else c.muscle
        val cloth = if (far) c.farShorts else c.shorts
        val thigh = alongBone(l.root, l.joint, THIGH)
        val shin = alongBone(l.joint, l.end, SHIN)
        val down = (l.end - l.joint).unit
        val sole = if (abs(down dot toe) < .95f) down.square(toe) else Vec(0f, 0f, 0f)
        val heel = l.end - toe * 3.2f + sole * 3.4f
        val shoe = listOf(Dot(at(heel), 3.4f), Dot(at(l.end + toe * 4f + sole * 3.2f), 3.7f), Dot(at(l.end + toe * 11f + sole * 4.2f), 2.6f))
        val ankle = listOf(Dot(at(l.end), 3.6f), Dot(at(heel + toe * 3f), 3.6f))
        val outside = j.hipSide * (if (i == 0) 1f else -1f)
        fun side(m: Muscle) = when (m) {
            Muscle.QUADRICEPS -> l.bend
            Muscle.HAMSTRINGS -> -l.bend
            Muscle.ADDUCTORS -> -outside
            Muscle.ABDUCTORS -> outside
            else -> -j.hipFront
        }
        fun drawThigh() {
            val limb = rounded(thigh)
            scope.drawPath(limb, skin)
            shade(thigh, skin)
            val working = THIGH_MUSCLES.filter { it.muscle in hot }
            working.filter { it.bare.isNotEmpty() }.forEach { strip(limb, l.root, l.joint, it.bare, side(it.muscle), tone(it.muscle, heat, skin)) }
            val shorts = alongBone(l.root, l.joint, SHORTS)
            val covered = rounded(shorts)
            scope.drawPath(covered, cloth)
            shade(shorts, cloth, .1f)
            // Muscles show through the shorts, a little darker, so the working part is never hidden.
            working.forEach { strip(covered, l.root, l.joint, it.covered, side(it.muscle), tone(it.muscle, lerp(heat, cloth, .25f), cloth)) }
        }
        fun drawShin() {
            val limb = rounded(shin)
            scope.drawPath(limb, skin)
            shade(shin, skin)
            if (Muscle.CALVES in hot) strip(limb, l.joint, l.end, CALF, -l.bend, tone(Muscle.CALVES, heat, skin))
            fill(ankle, skin)
            fill(shoe, c.shoe)
            shade(shoe, c.shoe, .18f)
        }
        // Between parallel bars the legs are behind the near one.
        val between = abs(l.end.z) < 14 && motion.props.any { it.kind == PropKind.PARALLEL }
        parts += (if (between) min(depthOf(l), depthOf(j.arms[0]) - .2f) else depthOf(l)) to {
            listOf(shoe, shin, thigh).forEach { fill(it, c.line, LINE) }
            if (near(l.end) >= near(l.root)) {
                drawThigh()
                if (bent(l)) fill(shin.drop(1), c.line, LINE * .6f)
                drawShin()
            } else {
                drawShin()
                if (bent(l)) fill(thigh.drop(1), c.line, LINE * .6f)
                drawThigh()
            }
        }
    }

    /**
     * The outline of a slice of the trunk, as the camera sees it: an ellipse with a little thickness along the spine.
     * Plain numbers, as this runs a hundred times a frame.
     */
    private fun oval(s: Slice, grow: Float): List<Offset> {
        val along = s.side cross s.front
        val o = at(s.middle)
        val sideX = s.side dot camera.right
        val sideY = s.side dot camera.up
        val frontX = s.front dot camera.right
        val frontY = s.front dot camera.up
        val alongX = along dot camera.right
        val alongY = along dot camera.up
        return List(OVAL_POINTS) { q ->
            val x = COS[q]
            val y = SIN[q]
            val side = s.width * (x * sideX + y * sideY)
            val front = s.depth * (x * frontX + y * frontY)
            val thick = SLICE_THICKNESS * (x * alongX + y * alongY)
            val h = max(sqrt(side * side + front * front + thick * thick), 1e-6f)
            val a = s.width * side / h
            val b = s.depth * front / h
            val c = SLICE_THICKNESS * thick / h
            Offset(o.x + (a * sideX + b * frontX + c * alongX + x * grow) * scale, o.y - (a * sideY + b * frontY + c * alongY + y * grow) * scale)
        }
    }

    private fun solid(slices: List<Slice>, grow: Float = 0f) = Path().apply { slices.forEach { loop(oval(it, grow)) } }

    private fun trunk() {
        val count = if (still) 20 else 40
        val slices = List(count + 1) { j.slice(-.13f + 1.16f * it / count) }
        val neck = listOf(Dot(at(j.neck - j.up * 3f), 5.6f), Dot(at(j.neck + j.crown * 5f), 4.9f), Dot(at(j.head - j.crown * 4f), 4.9f))
        // The outline of the hips goes behind the legs, so body and thighs run into each other.
        parts += -800f to { scope.drawPath(solid(slices.take(count * 3 / 10), LINE), c.line) }
        val depth = near(j.slice(.5f).middle) + 1
        fun drawNeck() {
            fill(neck, c.body)
            if (Muscle.NECK in hot) fill(neck.map { Dot(it.at, it.radius * .8f) }, tone(Muscle.NECK, c.muscle, c.body))
        }
        // Leaning away from us the head is behind the chest, and the neck behind the chin.
        val away = near(j.head) < depth
        if (away) parts += near(j.head) - .1f to { fill(neck, c.line, LINE); drawNeck() }
        parts += depth to {
            if (!away) fill(neck, c.line, LINE)
            scope.drawPath(solid(slices.drop(count * 9 / 40), LINE), c.line)
            if (!away) drawNeck()
            val skin = solid(slices)
            scope.drawPath(skin, c.body)
            if (!still) {
                val light = slices.subList(count / 8, count * 37 / 40).map { s ->
                    val wide = abs(s.width * (s.side dot camera.right)) + abs(s.depth * (s.front dot camera.right))
                    at(s.middle).let { Dot(Offset(it.x - wide * .3f * scale, it.y - 2 * scale), min(wide, 9f) * .42f) }
                }
                fill(light, lerp(c.body, Color.White, .14f))
            }
            spine()
            TRUNK_MUSCLES.filter { it.muscle in hot }.forEach { patch(skin, it, tone(it.muscle, c.muscle, c.body)) }
            scope.drawPath(solid(List(13) { j.slice(-.13f + .33f * it / 12) }, .5f), c.shorts)
            if (Muscle.GLUTES in hot) patch(skin, GLUTES, tone(Muscle.GLUTES, lerp(c.muscle, c.shorts, .2f), c.shorts))
        }
    }

    /** The line of the spine tells the back from the front. */
    private fun spine() {
        val line = List(9) { j.slice(.16f + .66f * it / 8) }
        if (near(line[4].front) >= -.2f) return
        val path = Path().apply { line.forEachIndexed { i, s -> at(s.middle - s.front * (s.depth * .98f)).let { if (i == 0) moveTo(it.x, it.y) else lineTo(it.x, it.y) } } }
        scope.drawPath(path, lerp(c.body, c.line, .3f), style = Stroke(1.1f * scale, cap = StrokeCap.Round, join = StrokeJoin.Round))
    }

    /** Paints a muscle on the trunk's skin. The part of it that is out of sight is drawn in to the outline. */
    private fun patch(skin: Path, m: TrunkMuscle, color: Color) {
        fun facing(s: Slice) = degrees(atan2(near(s.side) / s.width, near(s.front) / s.depth))
        val half = (m.to - m.from) / 2
        val toward = facing(j.slice((m.low + m.high) / 2))
        for (side in if (m.paired) listOf(1f, -1f) else listOf(1f)) {
            val centre = around(side * (m.from + m.to) / 2 - toward)
            if (abs(centre) - half > 84) continue
            val points = List(OVAL_POINTS) { q ->
                val a = 2 * PI.toFloat() * q / OVAL_POINTS
                // A little squarer than an ellipse.
                fun square(x: Float) = sign(x) * abs(x).pow(.75f)
                val s = j.slice((m.low + m.high) / 2 + (m.high - m.low) / 2 * square(sin(a)))
                val mid = toward + around(facing(s) - toward)
                val turn = (mid + (toward + centre + side * half * square(cos(a)) - mid).coerceIn(-90f, 90f)) * PI.toFloat() / 180
                at(s.middle + s.front * (s.depth * cos(turn)) + s.side * (s.width * sin(turn)))
            }
            scope.clipPath(skin) { drawPath(Path().apply { loop(points) }, color) }
        }
    }

    private fun head() {
        val up = j.crown
        val face = j.face
        val ball = j.head + up * 1.5f
        val skull = listOf(Dot(at(ball), 9.6f), Dot(at(j.head - up * 3.2f + face * 1.8f), 7.6f))
        val nose = listOf(Dot(at(j.head + face * 8.2f - up * 1.5f), 1.9f), Dot(at(j.head + face * 9.6f - up * 3f), 1.6f))
        parts += near(j.head) to {
            fill(nose, c.line, LINE)
            fill(skull, c.line, LINE)
            val behind = near(face) < -.15f
            if (behind) fill(nose, c.body)
            fill(skull, c.body)
            if (!behind) fill(nose, c.body)
            shade(skull, c.body, .12f)
            hair(ball)
            for (side in listOf(.36f, -.36f)) {
                val eye = (face + j.faceSide * side - up * .02f).unit
                if (near(eye) > .12f) fill(listOf(Dot(at(ball + eye * 9f), 1.15f)), c.line)
            }
        }
    }

    /** Hair is a cap on the skull; where its edge is out of sight it follows the outline of the head. */
    private fun hair(ball: Vec) {
        val axis = (j.crown - j.face * .72f).unit
        val along = (j.faceSide cross axis).unit
        val low = cos(HAIR_EDGE)
        val edge = List(HAIR_POINTS) { q ->
            val w = 2 * PI.toFloat() * q / HAIR_POINTS
            axis * low + (j.faceSide * cos(w) + along * sin(w)) * sin(HAIR_EDGE)
        }
        val shown = edge.map { near(it) > 0 }
        val top = rounded(listOf(Dot(at(ball), 9.6f)), .5f)
        if (shown.none { it }) {
            if (near(axis) > 0) scope.drawPath(top, c.hair)
            return
        }
        val outline = if (shown.all { it }) edge else {
            val first = edge.indices.first { shown[it] && !shown[(it + HAIR_POINTS - 1) % HAIR_POINTS] }
            val seen = edge.indices.map { (first + it) % HAIR_POINTS }.filter { shown[it] }.map { edge[it] }
            fun angle(n: Vec) = atan2(n dot camera.up, n dot camera.right)
            fun rim(w: Float) = camera.right * cos(w) + camera.up * sin(w)
            val start = angle(seen.last())
            var way = (angle(seen.first()) - start).mod(2 * PI.toFloat())
            if ((rim(start + way / 2) dot axis) < low) way -= 2 * PI.toFloat()
            seen + List(13) { rim(start + way * it / 12) }
        }
        scope.clipPath(top) { drawPath(Path().apply { loop(outline.map { at(ball + it * 10.4f) }) }, c.hair) }
    }

    // Surroundings

    private fun ground(left: Float, right: Float) {
        // A round mat, level in the picture, as far away as the hip where the movement starts.
        val wide = (right - left) / 2 + 4
        val middle = Offset(scope.size.width / 2, at(motion.poses.first().hip.copy(y = FLOOR)).y)
        val half = Size(wide * scale, max(wide * .2f, 9f) * scale)
        val corner = Offset(middle.x - half.width, middle.y - half.height)
        scope.drawOval(c.floor, corner, half * 2f)
        if (motion.travel != 0f) lines(Path().apply { addOval(Rect(corner, half * 2f)) })
        val shadow = Path()
        // The higher a part is, the smaller its shadow.
        fun cast(vararg parts: Pair<Vec, Float>) = parts.toList().zipWithNext { (p, r), (q, s) ->
            fun size(v: Vec, radius: Float) = radius * max(.35f, 1 - v.y / 150)
            for (k in 0..8) {
                val f = k / 8f
                val o = at((p + (q - p) * f).copy(y = FLOOR))
                val x = (size(p, r) + (size(q, s) - size(p, r)) * f) * scale
                shadow.addOval(Rect(o.x - x, o.y - x * .32f, o.x + x, o.y + x * .32f), Path.Direction.Clockwise)
            }
        }
        cast(j.hip to 11f, j.neck to 12f, j.head to 9f)
        j.arms.forEach { cast(it.root to 5f, it.joint to 4f, it.end to 4f) }
        j.legs.forEach { cast(it.root to 8f, it.joint to 6f, it.end to 5f) }
        scope.drawPath(shadow, c.shadow)
    }

    /** Lines across the way, fixed to the ground, so the ground is seen to pass by. A whole number of them fits one repetition. */
    private fun lines(mat: Path) {
        val gap = abs(motion.travel) / max(1f, round(abs(motion.travel) / 26))
        scope.clipPath(mat) {
            for (k in -12..12) (k * gap - along).let { drawLine(lerp(c.floor, c.shadow, .8f), at(Vec(it, FLOOR, -60f)), at(Vec(it, FLOOR, 60f)), 1.6f * scale) }
        }
    }

    private fun rod(a: Vec, b: Vec, radius: Float = 2f, color: Color = c.gear, depth: Float = near((a + b) * .5f), joined: Boolean = false) {
        // The second part of a bar is painted a little way into the first, so no seam shows.
        val dots = listOf(Dot(at(if (joined) a + (a - b).unit * 3f else a), radius), Dot(at(b), radius))
        parts += depth to {
            fill(listOf(Dot(at(a), radius), dots[1]), c.line, .5f)
            fill(dots, color)
            if (!still) fill(dots.map { Dot(Offset(it.at.x, it.at.y - radius * .3f * scale), radius * .35f) }, lerp(color, Color.White, .35f))
        }
    }

    private fun box(x0: Float, x1: Float, y0: Float, y1: Float, z: Float) {
        fun face(color: Color, vararg corners: Vec) {
            val path = Path().apply { loop(corners.map(::at)) }
            scope.drawPath(path, color)
            scope.drawPath(path, c.line, style = Stroke(.8f * scale, join = StrokeJoin.Round))
        }
        // Boxes stand behind the figure, and only three of their sides can be seen.
        parts += -900f to {
            val end = if (camera.toward.x > 0) x1 else x0
            face(c.gearSide, Vec(end, y0, -z), Vec(end, y1, -z), Vec(end, y1, z), Vec(end, y0, z))
            face(c.gear, Vec(x0, y0, z), Vec(x1, y0, z), Vec(x1, y1, z), Vec(x0, y1, z))
            face(c.gearTop, Vec(x0, y1, -z), Vec(x1, y1, -z), Vec(x1, y1, z), Vec(x0, y1, z))
        }
    }

    private fun wall(x: Float) = parts.add(-1000f to {
        val path = Path().apply { loop(listOf(Vec(x, FLOOR, -48f), Vec(x, TALL, -48f), Vec(x, TALL, 48f), Vec(x, FLOOR, 48f)).map(::at)) }
        scope.drawPath(path, lerp(c.ground, c.gear, .28f))
        scope.drawPath(path, lerp(c.ground, c.gear, .55f), style = Stroke(.9f * scale, join = StrokeJoin.Round))
    })

    private fun ring(hand: Vec, top: Vec) = parts.add(near(hand) + .5f to {
        fill(listOf(Dot(at(top), .7f), Dot(at(hand + Vec(0f, 5f, 0f)), .7f)), c.gear)
        scope.drawCircle(c.line, 5f * scale, at(hand), style = Stroke(3f * scale))
        scope.drawCircle(c.gearTop, 5f * scale, at(hand), style = Stroke(2f * scale))
    })

    private fun plate() = parts.add(near(j.hip) + 12 to {
        val o = at(j.hip - Vec(0f, 42f, 0f))
        fill(listOf(Dot(at(j.hip), .7f), Dot(at(j.hip - Vec(0f, 32f, 0f)), .7f)), c.line)
        scope.drawCircle(c.line, 11.8f * scale, o)
        scope.drawCircle(c.gear, 11f * scale, o)
        scope.drawCircle(c.line, 3f * scale, o)
    })

    private fun gear() {
        val hands = j.arms.map { it.end }
        val ankles = j.legs.map { it.end }
        fun band(a: Vec, b: Vec) = rod(a, b, 1.2f, c.band)
        fun pad(p: Vec) = Vec(p.x, min(p.y - 3, 0f) - 2, p.z).let { rod(it - Vec(8f, 0f, 0f), it + Vec(8f, 0f, 0f), 2.2f, c.band, near(it) - 5) }
        // The near half of a bar passes in front of the body, but behind the arm that holds it.
        val held = if (holds(hands[0])) depthOf(j.arms[0]) - .1f else null
        motion.props.forEach { (kind, v) ->
            when (kind) {
                PropKind.BAR, PropKind.LOW_BAR -> {
                    rod(Vec(v[0], v[1], -42f), Vec(v[0], v[1], 0f))
                    val half = near(Vec(v[0], v[1], 21f))
                    rod(Vec(v[0], v[1], 0f), Vec(v[0], v[1], 42f), depth = if (held != null) min(held, half) else half, joined = true)
                    if (kind == PropKind.LOW_BAR) for (z in listOf(-42f, 42f)) rod(Vec(v[0], FLOOR, z), Vec(v[0], v[1], z), 1.8f)
                }
                PropKind.BAR_WIDE -> rod(Vec(v[0], v[2], 0f), Vec(v[1], v[2], 0f))
                PropKind.PARALLEL -> for (z in listOf(15f, -15f)) {
                    val a = Vec(v[0] - 42, v[1], z)
                    val b = Vec(v[0] + 42, v[1], z)
                    rod(a, b, depth = held?.takeIf { z > 0 } ?: near((a + b) * .5f))
                    if (motion.floor) for (x in listOf(-36f, 36f)) rod(Vec(v[0] + x, FLOOR, z), Vec(v[0] + x, v[1], z), 1.6f)
                }
                PropKind.BENCH -> box(v[0], v[1], v[2], v[3], if (motion.facing) ExerciseMotion.BENCH_FACING else ExerciseMotion.BENCH_SIDE)
                PropKind.WALL -> wall(v[0])
                PropKind.POLE -> rod(Vec(v[0], FLOOR, 0f), Vec(v[0], TALL, 0f), 2.4f)
                PropKind.RINGS -> hands.forEach { ring(it, Vec(if (motion.facing) it.x else v[0], v[1], it.z)) }
                PropKind.BAND -> band(Vec(v[0], v[1], 0f), Vec(v[2], v[3], 0f))
                PropKind.BAND_HAND -> band(Vec(v[0], v[1], 0f), hands[0])
                PropKind.BAND_HANDS -> band(hands[0], hands[1])
                PropKind.BAND_FOOT -> band(Vec(v[0], v[1], 0f), ankles[0])
                PropKind.BAND_FEET -> band(ankles[0], ankles[1])
                PropKind.SLIDER_HANDS -> hands.forEach(::pad)
                PropKind.SLIDER_FEET -> ankles.forEach(::pad)
                PropKind.WEIGHT -> plate()
            }
        }
    }

    private companion object {
        const val OVAL_POINTS = 24
        val COS = FloatArray(OVAL_POINTS) { cos(2 * PI.toFloat() * it / OVAL_POINTS) }
        val SIN = FloatArray(OVAL_POINTS) { sin(2 * PI.toFloat() * it / OVAL_POINTS) }
        const val SLICE_THICKNESS = 5f
        const val HAIR_POINTS = 32
        /** Degrees from the middle of the hair to its edge, in radians. */
        const val HAIR_EDGE = 1.2915f
        /** How high walls and poles go; the picture cuts them off. */
        const val TALL = 215f

        fun degrees(radians: Float) = radians * 180 / PI.toFloat()
        /** An angle between -180 and 180. */
        fun around(degrees: Float) = (degrees + 540).mod(360f) - 180
    }
}
