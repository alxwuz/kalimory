package io.github.gonbei774.calisthenicsmemory.data.motion

import android.content.Context
import io.github.gonbei774.calisthenicsmemory.R
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * The figure that shows how an exercise is done. A pose says where the hip, hands and feet are; elbows and
 * knees follow from that, so a planted hand stays planted while the body moves. The poses are written in
 * scripts/motion, whose rig.py does the same sums to preview them: change the two together.
 * The figure stands about 170 units tall; y runs up from the floor at 0.
 */
data class Point(val x: Float, val y: Float)

private const val TORSO = 50f
private const val NECK = 9f
private const val UPPER_ARM = 28f
private const val FOREARM = 27f
private const val THIGH = 42f
private const val SHIN = 41f
private const val FOOT = 13f
private const val SHOULDER_HALF = 15f
private const val HIP_HALF = 8f
private const val NO_TOE = 999f

enum class PropKind { BAR, BAR_WIDE, BENCH, WALL, POLE, RINGS, PARALLEL, BAND, BAND_HAND, BAND_HANDS, BAND_FOOT, BAND_FEET, SLIDER_HANDS, SLIDER_FEET, WEIGHT }

/** Something to train on or with; what [at] holds depends on the kind (see PROPS in scripts/motion/rig.py). */
data class Prop(val kind: PropKind, val at: List<Float>)

data class Pose(
    val hip: Point, val torso: Float, val head: Float, val curve: Float, val hold: Int, val move: Int,
    val hands: List<Point>, val feet: List<Point>, val elbows: List<Float>, val knees: List<Float>,
    /** The way each foot points, or null for square to the shin. */
    val toes: List<Float?>,
    /** Limbs placed by angle, whose ends move with their joint when the figure faces us: hands, then feet. */
    val free: List<Boolean>,
)

data class Arm(val shoulder: Point, val elbow: Point, val hand: Point)
data class Leg(val hip: Point, val knee: Point, val ankle: Point, val toe: Point)

/** Every joint of a pose. [bow] is how far the middle of the spine leaves the straight line; [arms] and [legs] are near, then far. */
data class Joints(val hip: Point, val neck: Point, val bow: Point, val head: Point, val arms: List<Arm>, val legs: List<Leg>)

class ExerciseMotion(val facing: Boolean, val round: Boolean, val floor: Boolean, val props: List<Prop>, val poses: List<Pose>) {
    private class Move(val from: Pose, val to: Pose, val hold: Int, val move: Int)

    // Forward through the poses, then back the same way or straight from the last to the first.
    private val path: List<Move> = when {
        poses.size < 2 -> emptyList()
        round -> poses.indices.map { i -> Move(poses[i], poses[(i + 1) % poses.size], poses[i].hold, poses[i].move) }
        else -> (0 until poses.lastIndex).map { i -> Move(poses[i], poses[i + 1], poses[i].hold, poses[i].move) } +
            (poses.lastIndex downTo 1).map { i -> Move(poses[i], poses[i - 1], poses[i].hold, poses[i - 1].move) }
    }

    /** One whole repetition, in milliseconds; 0 for a single pose. */
    val duration: Long = path.sumOf { (it.hold + it.move).toLong() }

    /** The most telling still: the pose furthest from where the movement starts. */
    val still: Joints by lazy {
        val all = poses.map(::solve)
        fun corners(j: Joints) = listOf(j.hip, j.neck, j.head) + j.arms.flatMap { listOf(it.elbow, it.hand) } + j.legs.flatMap { listOf(it.knee, it.ankle) }
        all.maxBy { pose -> corners(pose).zip(corners(all.first())) { a, b -> hypot(a.x - b.x, a.y - b.y) }.sum() }
    }

    fun at(millis: Long): Joints {
        if (duration <= 0) return still
        var left = millis % duration
        for (leg in path) {
            if (left < leg.hold) return solve(leg.from)
            left -= leg.hold
            if (left < leg.move) return solve(mix(leg.from, leg.to, ease(left.toFloat() / leg.move)))
            left -= leg.move
        }
        return solve(poses.first())
    }

    /** Smooth at both ends, as a controlled rep is. */
    private fun ease(t: Float) = t * t * (3 - 2 * t)

    private fun neckOf(p: Pose): Point = polar(p.hip, p.torso, 2 * sqrt(max((TORSO / 2) * (TORSO / 2) - p.curve * p.curve * 0.9f, 1f)))

    /**
     * Between two poses. A planted hand or foot stays where it is; one that travels swings around its shoulder
     * or hip, so a straight leg stays straight on its way up. A swing of about half a turn goes past the front of
     * the body. A joint that bends the other way in the next pose swings there through the depth of the picture.
     */
    private fun mix(a: Pose, b: Pose, t: Float): Pose {
        fun num(x: Float, y: Float) = x + (y - x) * t
        fun point(x: Point, y: Point) = Point(num(x.x, y.x), num(x.y, y.y))
        val near = if (t < 0.5f) a else b
        val body = near.copy(
            hip = point(a.hip, b.hip), torso = a.torso + turn(a.torso, b.torso) * t, head = num(a.head, b.head), curve = num(a.curve, b.curve),
            elbows = List(2) { num(a.elbows[it], b.elbows[it]) }, knees = List(2) { num(a.knees[it], b.knees[it]) },
            toes = List(2) { i -> a.toes[i]?.let { x -> b.toes[i]?.let { y -> x + turn(x, y) * t } } },
        )
        fun travel(x: Point, y: Point, from: Point, to: Point, root: Point, side: Int): Point {
            if (hypot(x.x - y.x, x.y - y.y) < PLANTED) return point(x, y)
            val first = degrees(atan2(x.y - from.y, x.x - from.x))
            var swing = turn(first, degrees(atan2(y.y - to.y, y.x - to.x)))
            if (abs(swing) > HALF_TURN) {
                val front = if (facing) 180f * side else a.torso + turn(a.torso, b.torso) / 2 - 90
                if (cos((first + swing / 2 - front) * PI / 180) < 0) swing -= if (swing > 0) 360 else -360
            }
            val end = polar(root, first + swing * t, num(hypot(x.x - from.x, x.y - from.y), hypot(y.x - to.x, y.y - to.y)))
            // A foot jumping back skims the floor; it does not swing through it.
            return if (floor) end.copy(y = max(end.y, minOf(4f, x.y, y.y))) else end
        }
        val neck = neckOf(body)
        return body.copy(
            hands = List(2) { travel(a.hands[it], b.hands[it], neckOf(a), neckOf(b), neck, it) },
            feet = List(2) { travel(a.feet[it], b.feet[it], a.hip, b.hip, body.hip, it) },
        )
    }

    fun solve(p: Pose): Joints {
        val neck = neckOf(p)
        val across = polar(Point(0f, 0f), p.torso + 90, 1f)
        val lean = if (p.curve == 0f) 0f else degrees(atan2(-p.curve * 2, hypot(neck.x - p.hip.x, neck.y - p.hip.y) / 2))
        val head = polar(neck, p.torso + lean * 0.8f + p.head, NECK + HEAD)
        fun joint(middle: Point, half: Float, i: Int): Point {
            val side = if (!facing) 0f else if (i == 0) -half else half
            return Point(middle.x + across.x * side, middle.y + across.y * side)
        }
        fun end(target: Point, middle: Point, joint: Point, free: Boolean) =
            if (free) Point(target.x + joint.x - middle.x, target.y + joint.y - middle.y) else target
        val arms = List(2) { i ->
            val shoulder = joint(neck, SHOULDER_HALF, i)
            val (elbow, hand) = bend(shoulder, end(p.hands[i], neck, shoulder, p.free[i]), UPPER_ARM, FOREARM, p.elbows[i])
            Arm(shoulder, elbow, hand)
        }
        val legs = List(2) { i ->
            val socket = joint(p.hip, HIP_HALF, i)
            val (knee, ankle) = bend(socket, end(p.feet[i], p.hip, socket, p.free[2 + i]), THIGH, SHIN, p.knees[i])
            val toe = p.toes[i] ?: (degrees(atan2(ankle.y - knee.y, ankle.x - knee.x)) + 90 * p.knees[i])
            Leg(socket, knee, ankle, polar(ankle, toe, FOOT))
        }
        return Joints(p.hip, neck, Point(across.x * p.curve, across.y * p.curve), head, arms, legs)
    }

    /** What has to fit in the picture: left, bottom, right, top. */
    val bounds: List<Float> by lazy { boundsOf(if (duration <= 0) listOf(still) else List(BOUNDS_SAMPLES) { at(duration * it / BOUNDS_SAMPLES) }) }

    private val stillFrame: List<Float> by lazy { boundsOf(listOf(still)) }

    /** The same for [still] alone. */
    fun stillBounds(): List<Float> = stillFrame

    private fun boundsOf(moments: List<Joints>): List<Float> {
        val xs = mutableListOf<Float>()
        val ys = mutableListOf<Float>()
        fun add(p: Point, margin: Float = 5f) {
            xs += p.x - margin; xs += p.x + margin
            ys += p.y - margin; ys += p.y + margin
        }
        moments.forEach { j ->
            add(j.head, HEAD + 2)
            add(j.hip, 9f)
            j.arms.forEach { add(it.elbow); add(it.hand) }
            j.legs.forEach { add(it.knee, 7f); add(it.toe); add(it.ankle) }
        }
        props.forEach { (kind, at) ->
            when (kind) {
                PropKind.BAR, PropKind.BAND_HAND, PropKind.BAND_FOOT -> add(Point(at[0], at[1]), 6f)
                PropKind.BENCH -> { add(Point(at[0], at[2]), 0f); add(Point(at[1], at[3]), 0f) }
                PropKind.BAND -> { add(Point(at[0], at[1])); add(Point(at[2], at[3])) }
                PropKind.WALL, PropKind.POLE -> xs += at[0]
                else -> Unit
            }
        }
        if (floor) ys += -6f
        return listOf(xs.min(), ys.min(), xs.max(), ys.max())
    }

    companion object {
        const val HEAD = 11f
        private const val BOUNDS_SAMPLES = 24
        /** Closer than this, two targets are one place to hold on to. */
        private const val PLANTED = 1.5f
        private const val HALF_TURN = 150f

        /** From one angle to another, the short way round. */
        private fun turn(from: Float, to: Float) = (to - from + 540).mod(360f) - 180

        private fun degrees(radians: Float) = (radians * 180 / PI).toFloat()

        private fun polar(from: Point, angle: Float, length: Float): Point {
            val a = angle * PI / 180
            return Point(from.x + (cos(a) * length).toFloat(), from.y + (sin(a) * length).toFloat())
        }

        /** The joint between [a] and [b], and where the limb ends when [b] is out of its reach. */
        private fun bend(a: Point, b: Point, first: Float, second: Float, side: Float): Pair<Point, Point> {
            val dx = b.x - a.x
            val dy = b.y - a.y
            val distance = max(hypot(dx, dy), 1e-4f)
            val reach = distance.coerceIn(abs(first - second) + 0.01f, first + second - 0.01f)
            val ux = dx / distance
            val uy = dy / distance
            val along = (first * first - second * second + reach * reach) / (2 * reach)
            val off = sqrt(max(first * first - along * along, 0f)) * side
            return Point(a.x + ux * along - uy * off, a.y + uy * along + ux * off) to Point(a.x + ux * reach, a.y + uy * reach)
        }
    }
}

/** The motions of the catalogue's steps, from res/raw/exercise_motions.json (written by scripts/motion/generate.py). */
object ExerciseMotions {
    /** One motion as stored: each pose is a flat row of [POSE_SIZE] numbers, in the order [pose] reads them. */
    @Serializable
    private class Stored(val facing: Boolean = false, val round: Boolean = false, val floor: Boolean = true, val props: List<StoredProp> = emptyList(), val poses: List<List<Float>>)

    @Serializable
    private class StoredProp(val kind: PropKind, val at: List<Float> = emptyList())

    private const val POSE_SIZE = 22
    @Volatile private var loaded: Map<String, ExerciseMotion>? = null

    /** Read once and kept. The view model reads it early, off the main thread, so a screen rarely waits for it. */
    fun all(context: Context): Map<String, ExerciseMotion> = loaded ?: synchronized(this) {
        loaded ?: parse(context.resources.openRawResource(R.raw.exercise_motions).bufferedReader().use { it.readText() }).also { loaded = it }
    }

    fun of(context: Context, stepId: String): ExerciseMotion? = all(context)[stepId]

    fun parse(json: String): Map<String, ExerciseMotion> = Json.decodeFromString<Map<String, Stored>>(json).mapValues { (_, stored) ->
        ExerciseMotion(stored.facing, stored.round, stored.floor, stored.props.map { Prop(it.kind, it.at) }, stored.poses.map(::pose))
    }

    private fun pose(row: List<Float>): Pose {
        require(row.size == POSE_SIZE) { "A pose has $POSE_SIZE numbers, not ${row.size}" }
        val limbs = row[21].toInt()
        return Pose(
            Point(row[0], row[1]), row[2], row[3], row[4], row[5].toInt(), row[6].toInt(),
            listOf(Point(row[7], row[8]), Point(row[9], row[10])), listOf(Point(row[11], row[12]), Point(row[13], row[14])),
            listOf(row[15], row[16]), listOf(row[17], row[18]), listOf(row[19], row[20]).map { toe -> toe.takeIf { it != NO_TOE } },
            List(4) { limbs shr it and 1 == 1 },
        )
    }
}
