package io.github.gonbei774.calisthenicsmemory.data.motion

import android.content.Context
import io.github.gonbei774.calisthenicsmemory.R
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import java.util.concurrent.ConcurrentHashMap
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

/*
 * The figure that shows how an exercise is done. A pose says where the hip, hands and feet are; elbows and
 * knees follow from that, so a planted hand stays planted while the body moves. The poses are written in
 * scripts/motion, whose rig.py does the same sums to preview them: change the two together.
 * The figure stands about 170 units tall; x runs right, y up from the floor at 0, z toward the viewer.
 */

/** A place or a direction in space. */
data class Vec(val x: Float, val y: Float, val z: Float) {
    operator fun plus(o: Vec) = Vec(x + o.x, y + o.y, z + o.z)
    operator fun minus(o: Vec) = Vec(x - o.x, y - o.y, z - o.z)
    operator fun times(k: Float) = Vec(x * k, y * k, z * k)
    operator fun unaryMinus() = Vec(-x, -y, -z)
    infix fun dot(o: Vec) = x * o.x + y * o.y + z * o.z
    infix fun cross(o: Vec) = Vec(y * o.z - z * o.y, z * o.x - x * o.z, x * o.y - y * o.x)
    val length: Float get() = sqrt(this dot this)
    val unit: Vec get() = this * (1 / max(length, 1e-6f))

    /** This direction made square to [u]. */
    fun square(u: Vec) = (this - u * (this dot u)).unit

    /** Turned by [degrees] toward [other], which is square to it. */
    fun turned(other: Vec, degrees: Float) = this * cos(rad(degrees)) + other * sin(rad(degrees))
}

internal fun rad(degrees: Float) = (degrees * PI / 180).toFloat()
private fun deg(radians: Float) = (radians * 180 / PI).toFloat()

/** The direction [degrees] in the plane of the picture. */
private fun flat(degrees: Float) = Vec(cos(rad(degrees)), sin(rad(degrees)), 0f)

private const val TORSO = 50f
private const val NECK_AND_HEAD = 20f
private const val UPPER_ARM = 28f
private const val FOREARM = 27f
private const val THIGH = 42f
private const val SHIN = 41f
private const val SHOULDER_HALF = 15.5f
private const val HIP_HALF = 8f
private const val NO_TOE = 999f
private val TOWARD_US = Vec(0f, 0f, 1f)

enum class PropKind { BAR, LOW_BAR, BAR_WIDE, BENCH, WALL, POLE, RINGS, PARALLEL, BAND, BAND_HAND, BAND_HANDS, BAND_FOOT, BAND_FEET, SLIDER_HANDS, SLIDER_FEET, WEIGHT }

/** Something to train on or with; what [at] holds depends on the kind (see PROPS in scripts/motion/rig.py). */
data class Prop(val kind: PropKind, val at: List<Float>)

data class Pose(
    val hip: Vec,
    /** The way from hip to shoulders in the picture, and how far it leans out of it. */
    val torso: Float, val tilt: Float,
    /** Turns of the shoulders and of the hips around the spine. */
    val twist: Float, val hipTwist: Float,
    val head: Float, val nod: Float, val look: Float, val curve: Float, val splay: Float,
    /** How far the shoulders ride up toward the ears, or are pulled down. */
    val shrug: Float,
    /** How far the pelvis tips sideways, the near hip up. */
    val hipTilt: Float,
    val hold: Int, val move: Int,
    val hands: List<Vec>, val feet: List<Vec>,
    /** Which way each joint bends, in degrees around its limb. */
    val elbows: List<Float>, val knees: List<Float>,
    /** The way each foot points, or null for square to the shin. */
    val toes: List<Float?>,
    /** Limbs placed by angle, whose ends move with their joint: hands, then feet. */
    val free: List<Boolean>,
    /** For exercises of the hands: the ways the fingers and the thumb point, near hand first, and how far the fingers close. */
    val palms: List<Vec>? = null, val thumbs: List<Vec>? = null, val grip: Float = 0f,
) {
    /** The same pose, further along the floor. */
    fun moved(x: Float): Pose = Vec(x, 0f, 0f).let { by -> if (x == 0f) this else copy(hip = hip + by, hands = hands.map { it + by }, feet = feet.map { it + by }) }
}

/** An arm or a leg; [bend] is the side its middle joint points to. */
data class Limb(val root: Vec, val joint: Vec, val end: Vec, val bend: Vec)

/** Every joint of a pose, near side first, and the ways the body faces. [bow] is how far the middle of the spine leaves the straight line. */
class Joints(
    val hip: Vec, val neck: Vec, val bow: Vec, val head: Vec, val up: Vec, val crown: Vec, val face: Vec, val faceSide: Vec,
    val chestSide: Vec, val chestFront: Vec, val hipSide: Vec, val hipFront: Vec,
    val arms: List<Limb>, val legs: List<Limb>, val toes: List<Vec>,
    val palms: List<Vec>?, val thumbs: List<Vec>?, val grip: Float,
) {
    /** Joints that say where the body is, for comparing two moments. */
    val corners: List<Vec> get() = listOf(hip, neck, head) + arms.flatMap { listOf(it.joint, it.end) } + legs.flatMap { listOf(it.joint, it.end) }
}

/** Where we look from: [yaw] degrees round toward the figure's front, and a little from above. */
class Camera(yaw: Float) {
    private val y = rad(yaw)
    private val p = rad(PITCH)
    val right = Vec(cos(y), 0f, -sin(y))
    val up = Vec(-sin(y) * sin(p), cos(p), -cos(y) * sin(p))
    val toward = Vec(sin(y) * cos(p), sin(p), cos(y) * cos(p))

    private companion object { const val PITCH = 11f }
}

class ExerciseMotion(val facing: Boolean, val round: Boolean, val floor: Boolean, val mirror: Boolean, val close: Boolean, val travel: Float, walks: Boolean, private val shown: Int?, yaw: Float, val props: List<Prop>, val poses: List<Pose>) {
    /** From one pose to the next. [start] and [end] are 1 when the body keeps moving there and 0 when it comes to rest. */
    private class Move(val from: Pose, val to: Pose, val move: Int, val start: Float, val end: Float) { val hold get() = from.hold }

    val camera = Camera(yaw)

    /** Hands and feet that move lift off, move on and are set down, across the floor or up the wall at this x. */
    private val steps = walks || travel != 0f
    private val wall: Float? = props.firstOrNull { it.kind == PropKind.WALL }?.at?.first()

    // Forward through the poses, then back the same way or straight from the last to the first.
    private val path: List<Move> = run {
        // Passing through a pose without a hold keeps moving; a hold or a turning point brings the body to rest.
        fun speed(i: Int) = if (poses[i].hold > 0 || !round && (i == 0 || i == poses.lastIndex)) 0f else 1f
        fun move(from: Int, to: Int, millis: Int, further: Float = 0f) = Move(poses[from], poses[to].moved(further), millis, speed(from), speed(to))
        when {
            poses.size < 2 -> emptyList()
            round -> poses.indices.map { i -> move(i, (i + 1) % poses.size, poses[i].move, if (i == poses.lastIndex) travel else 0f) }
            else -> (0 until poses.lastIndex).map { i -> move(i, i + 1, poses[i].move) } + (poses.lastIndex downTo 1).map { i -> move(i, i - 1, poses[i - 1].move) }
        }
    }

    /** One whole repetition, in milliseconds; 0 for a single pose. */
    val duration: Long = path.sumOf { (it.hold + it.move).toLong() }

    /** How far the camera has gone along at a moment of the repetition: poses stand on the ground they cross. */
    fun along(millis: Long): Float = if (travel == 0f || duration <= 0) 0f else travel * (millis % duration) / duration

    /** The most telling still: the pose named for it, or the one furthest from where the movement starts. */
    val still: Joints by lazy {
        val starts = path.runningFold(0L) { t, leg -> t + leg.hold + leg.move }
        val all = poses.mapIndexed { i, pose -> solve(if (travel == 0f) pose else pose.moved(-along(starts[i]))) }
        val start = all.first().corners
        shown?.let { all[it] } ?: all.maxBy { pose -> pose.corners.zip(start) { a, b -> (a - b).length }.sum() }
    }

    /** The same moment, or the start of the hold it falls in: while the body is still there is nothing to redraw. */
    fun settled(millis: Long): Long {
        if (duration <= 0) return 0
        if (travel != 0f) return millis % duration
        var start = 0L
        val moment = millis % duration
        for (leg in path) {
            if (moment < start + leg.hold) return start
            start += leg.hold + leg.move
            if (moment < start) return moment
        }
        return moment
    }

    fun at(millis: Long): Joints {
        if (duration <= 0) return still
        val back = -along(millis)
        var left = millis % duration
        for (leg in path) {
            if (left < leg.hold) return solve(leg.from.moved(back))
            left -= leg.hold
            if (left < leg.move) return solve(mix(leg.from, leg.to, ease(left.toFloat() / leg.move, leg.start, leg.end)).moved(back))
            left -= leg.move
        }
        return solve(poses.first())
    }

    /** Smooth from rest to rest, as a controlled rep is, or running on at either end. */
    private fun ease(t: Float, start: Float, end: Float): Float {
        val t2 = t * t
        val t3 = t2 * t
        return start * (t3 - 2 * t2 + t) + (3 * t2 - 2 * t3) + end * (t3 - t2)
    }

    private fun chordOf(curve: Float) = 2 * sqrt(max((TORSO / 2) * (TORSO / 2) - curve * curve * 0.9f, 1f))
    private fun neckOf(p: Pose): Vec = p.hip + flat(p.torso) * chordOf(p.curve)

    /**
     * Between two poses. A planted hand or foot stays where it is; one that travels swings around its shoulder
     * or hip, so a straight leg stays straight on its way up. A swing of about half a turn goes past the front of
     * the body. A joint that bends the other way in the next pose turns there through the outside.
     */
    private fun mix(a: Pose, b: Pose, t: Float): Pose {
        fun num(x: Float, y: Float) = x + (y - x) * t
        fun point(x: Vec, y: Vec) = x + (y - x) * t
        val body = (if (t < 0.5f) a else b).copy(
            hip = point(a.hip, b.hip), torso = a.torso + turn(a.torso, b.torso) * t, tilt = num(a.tilt, b.tilt),
            twist = num(a.twist, b.twist), hipTwist = num(a.hipTwist, b.hipTwist),
            head = num(a.head, b.head), nod = num(a.nod, b.nod), look = num(a.look, b.look), curve = num(a.curve, b.curve), splay = num(a.splay, b.splay),
            shrug = num(a.shrug, b.shrug), hipTilt = num(a.hipTilt, b.hipTilt), grip = num(a.grip, b.grip),
            palms = a.palms?.zip(b.palms.orEmpty(), ::point), thumbs = a.thumbs?.zip(b.thumbs.orEmpty(), ::point),
            elbows = List(2) { num(a.elbows[it], b.elbows[it]) }, knees = List(2) { num(a.knees[it], b.knees[it]) },
            toes = List(2) { i -> a.toes[i]?.let { x -> b.toes[i]?.let { y -> x + turn(x, y) * t } } },
        )
        fun travel(x: Vec, y: Vec, from: Vec, to: Vec, root: Vec, side: Int, half: Float): Vec {
            if (hypot(x.x - y.x, x.y - y.y) < PLANTED) return point(x, y)
            if (steps) return step(x, y, t, wall)
            val first = deg(atan2(x.y - from.y, x.x - from.x))
            var swing = turn(first, deg(atan2(y.y - to.y, y.x - to.x)))
            if (abs(swing) > HALF_TURN) {
                val front = if (facing) 180f * side else a.torso + turn(a.torso, b.torso) / 2 - 90 + if (mirror) 180 else 0
                if (cos(rad(first + swing / 2 - front)) < 0) swing -= if (swing > 0) 360 else -360
            }
            // The limb keeps its length in space: what it reaches out of the picture it gives up in it.
            val beside = if (facing) 0f else half * sideOf(side)
            val deep = x.z - a.hip.z - beside
            val deepTo = y.z - b.hip.z - beside
            val length = num(Vec(x.x - from.x, x.y - from.y, deep).length, Vec(y.x - to.x, y.y - to.y, deepTo).length)
            val reach = sqrt(max(length * length - num(deep, deepTo) * num(deep, deepTo), 0f))
            val end = flat(first + swing * t) * reach
            // A foot jumping back skims the floor; it does not swing through it.
            val high = if (floor) max(root.y + end.y, minOf(4f, x.y, y.y)) else root.y + end.y
            return Vec(root.x + end.x, high, num(x.z, y.z))
        }
        val neck = neckOf(body)
        return body.copy(
            hands = List(2) { travel(a.hands[it], b.hands[it], neckOf(a), neckOf(b), neck, it, SHOULDER_HALF) },
            feet = List(2) { travel(a.feet[it], b.feet[it], a.hip, b.hip, body.hip, it, HIP_HALF) },
        )
    }

    fun solve(p: Pose): Joints {
        val away = if (mirror) -1f else 1f
        val chord = chordOf(p.curve)
        fun leaned(way: Vec) = way * cos(rad(p.tilt)) + TOWARD_US * sin(rad(p.tilt))
        val up = leaned(flat(p.torso)).unit
        val side = if (facing) flat(p.torso - 90) else TOWARD_US.square(up)
        val front = if (facing) (TOWARD_US * away).square(up) else flat(p.torso - 90) * away
        val neck = p.hip + up * chord
        // The head follows the bend of the spine at its top end.
        val lean = if (p.curve == 0f) 0f else deg(atan2(-p.curve * 2, chord / 2))
        val crown = (leaned(flat(p.torso + lean * 0.8f + p.head)) + front * (sin(rad(p.nod)) / cos(rad(p.nod)))).unit
        val chestSide = side.turned(front, p.twist)
        val chestFront = front.turned(-side, p.twist)
        val hipSide = side.turned(front, p.hipTwist)
        val hipFront = front.turned(-side, p.hipTwist)

        fun limb(i: Int, middle: Vec, root: Vec, target: Vec, free: Boolean, first: Float, second: Float, bend: Float) =
            reach(root, if (free) target + root - middle else target, first, second, bend, if (facing) TOWARD_US else TOWARD_US * sideOf(i), up)

        val legs = List(2) { i -> limb(i, p.hip, p.hip + hipSide.turned(up, p.hipTilt) * (HIP_HALF * sideOf(i)), p.feet[i], p.free[2 + i], THIGH, SHIN, p.knees[i]) }
        return Joints(
            hip = p.hip, neck = neck, bow = flat(p.torso + 90) * p.curve, head = neck + crown * NECK_AND_HEAD, up = up, crown = crown,
            face = chestFront.turned(chestSide, p.look).square(crown), faceSide = chestSide.turned(-chestFront, p.look),
            chestSide = chestSide, chestFront = chestFront, hipSide = hipSide, hipFront = hipFront,
            arms = List(2) { i -> limb(i, neck, neck + chestSide * (SHOULDER_HALF * sideOf(i)) + up * p.shrug, p.hands[i], p.free[i], UPPER_ARM, FOREARM, p.elbows[i]) },
            legs = legs, palms = p.palms?.map { it.unit }, thumbs = p.palms?.let { palms -> p.thumbs?.zip(palms) { thumb, palm -> thumb.square(palm.unit) } }, grip = p.grip,
            toes = List(2) { i ->
                // Square to the shin, the way the knee points; facing us, forward.
                // Facing us a foot on the floor lies flat, whichever way the shin leans.
                val level = facing && floor && legs[i].end.y < 5.5f && hypot(hipFront.x, hipFront.z) > .3f
                val point = p.toes[i]?.let(::flat) ?: if (level) hipFront.copy(y = 0f).unit
                else (if (facing) hipFront else legs[i].bend).square((legs[i].end - legs[i].joint).unit)
                (point + (if (facing) hipSide else TOWARD_US) * (sideOf(i) * sin(rad(p.splay)) / cos(rad(p.splay)))).unit
            },
        )
    }

    /** What has to fit in the picture, on the camera's plane: left, bottom, right, top. */
    val bounds: List<Float> by lazy { boundsOf(if (duration <= 0) listOf(still) else List(BOUNDS_SAMPLES) { at(duration * it / BOUNDS_SAMPLES) }, props) }

    /** The same for [still] alone. */
    val stillBounds: List<Float> by lazy { boundsOf(listOf(still), emptyList()) }

    private fun boundsOf(moments: List<Joints>, gear: List<Prop>): List<Float> {
        val xs = mutableListOf<Float>()
        val ys = mutableListOf<Float>()
        fun put(p: Vec, margin: Float) {
            val x = p dot camera.right
            val y = p dot camera.up
            xs += x - margin; xs += x + margin
            ys += y - margin; ys += y + margin
        }
        if (close) {
            moments.forEach { j -> j.arms.forEach { put(it.joint, 6f); put(it.end, 15f) } }
            return listOf(xs.min(), ys.min(), xs.max(), ys.max())
        }
        moments.forEach { j ->
            put(j.head, 13f); put(j.hip, 11f); put(j.neck, 9f)
            j.arms.forEach { put(it.joint, 6f); put(it.end, 10f) }
            j.legs.forEachIndexed { i, leg -> put(leg.joint, 7f); put(leg.end, 8f); put(leg.end + j.toes[i] * 12f, 4f) }
        }
        gear.forEach { (kind, v) ->
            when (kind) {
                PropKind.BAR, PropKind.LOW_BAR -> put(Vec(v[0], v[1], 0f), 6f)
                PropKind.BAR_WIDE -> { put(Vec(v[0], v[2], 0f), 3f); put(Vec(v[1], v[2], 0f), 3f) }
                PropKind.BENCH -> {
                    val deep = if (facing) BENCH_FACING else BENCH_SIDE
                    for (x in listOf(v[0], v[1])) for (y in listOf(v[2], v[3])) for (z in listOf(-deep, deep)) put(Vec(x, y, z), 1f)
                }
                PropKind.PARALLEL -> { put(Vec(v[0] - 42, v[1], 15f), 3f); put(Vec(v[0] + 42, v[1], -15f), 3f) }
                PropKind.WALL, PropKind.POLE -> put(Vec(v[0], 40f, 0f), 3f)
                PropKind.BAND_HAND, PropKind.BAND_FOOT -> put(Vec(v[0], v[1], 0f), 3f)
                PropKind.BAND -> { put(Vec(v[0], v[1], 0f), 3f); put(Vec(v[2], v[3], 0f), 3f) }
                else -> Unit
            }
        }
        if (floor) ys += -10f
        return listOf(xs.min(), ys.min(), xs.max(), ys.max())
    }

    companion object {
        /** Half the depth of a bench or box, seen from the side and from the front. */
        const val BENCH_SIDE = 26f
        const val BENCH_FACING = 16f
        private const val BOUNDS_SAMPLES = 24
        /** Closer than this, two targets are one place to hold on to. */
        private const val PLANTED = 1.5f
        private const val HALF_TURN = 150f

        /** The near side is the first of each pair. */
        private fun sideOf(i: Int) = if (i == 0) 1f else -1f

        /** Lower than this a hand or foot is on the floor, or coming up from it or down to it. */
        private const val GROUND = 14f

        /**
         * A hand or foot on its way across the floor: it comes up before it moves on, and is over its place before it comes down.
         * Up a wall it leaves the wall first in the same way.
         */
        private fun step(x: Vec, y: Vec, t: Float, wall: Float?): Vec {
            val quarter = (t * PI / 2).toFloat()
            if (wall != null && min(x.y, y.y) >= GROUND) {
                val from = abs(x.x - wall)
                val to = abs(y.x - wall)
                val (off, up) = when {
                    from < GROUND && to > from + 1 -> sin(quarter) to t.pow(1.8f)
                    to < GROUND && from > to + 1 -> 1 - cos(quarter) to 1 - (1 - t).pow(1.8f)
                    else -> t to t
                }
                return Vec(x.x + (y.x - x.x) * off, x.y + (y.y - x.y) * up, x.z + (y.z - x.z) * t)
            }
            val (over, up) = when {
                x.y < GROUND && y.y > x.y + 1 -> t.pow(1.8f) to sin(quarter)
                y.y < GROUND && x.y > y.y + 1 -> 1 - (1 - t).pow(1.8f) to 1 - cos(quarter)
                else -> t to t
            }
            return Vec(x.x + (y.x - x.x) * over, x.y + (y.y - x.y) * up, x.z + (y.z - x.z) * over)
        }

        /** From one angle to another, the short way round. */
        private fun turn(from: Float, to: Float) = (to - from + 540).mod(360f) - 180

        /**
         * A limb from [a] toward [b], straightened when [b] is out of its reach. [bend] turns its joint around the
         * limb: 0 is left of the way from a to b, 180 right, 90 outward.
         */
        private fun reach(a: Vec, b: Vec, first: Float, second: Float, bend: Float, outward: Vec, up: Vec): Limb {
            val way = b - a
            val u = way.unit
            val reach = way.length.coerceIn(abs(first - second) + 0.01f, first + second - 0.01f)
            val left = if (hypot(u.x, u.y) > 0.05f) Vec(-u.y, u.x, 0f).unit else up
            val side = (left * cos(rad(bend)) + outward * sin(rad(bend))).square(u)
            val along = (first * first - second * second + reach * reach) / (2 * reach)
            val off = sqrt(max(first * first - along * along, 0f))
            return Limb(a, a + u * along + side * off, a + u * reach, side)
        }
    }
}

/**
 * The body's own shape: slices of the trunk along the spine, from under the hip to the neck. [middle] of the slice,
 * half its [width] along [side] and half its [depth] along [front].
 */
class Slice(val middle: Vec, val width: Float, val depth: Float, val side: Vec, val front: Vec)

fun Joints.slice(t: Float): Slice {
    val i = (1 until TRUNK.lastIndex).firstOrNull { t <= TRUNK[it][0] } ?: TRUNK.lastIndex
    val (t0, w0, d0) = TRUNK[i - 1]
    val (t1, w1, d1) = TRUNK[i]
    val k = ((t - t0) / (t1 - t0)).coerceIn(0f, 1f).let { it * it * (3 - 2 * it) }
    val mid = (hip + neck) * 0.5f + bow * 2f
    val middle = hip * ((1 - t) * (1 - t)) + mid * (2 * t * (1 - t)) + neck * (t * t)
    val along = ((mid - hip) * (2 * (1 - t)) + (neck - mid) * (2 * t)).unit
    val g = t.coerceIn(0f, 1f)
    val side = (hipSide * (1 - g) + chestSide * g).square(along)
    val front = (hipFront * (1 - g) + chestFront * g).let { it - along * (it dot along) }.square(side)
    return Slice(middle, w0 + (w1 - w0) * k, d0 + (d1 - d0) * k, side, front)
}

/** Along the spine from the hip (0) to the neck (1): half width, half depth. */
private val TRUNK = listOf(
    listOf(-0.13f, 7.5f, 6.5f), listOf(-0.04f, 11.4f, 8.8f), listOf(0.08f, 12.2f, 9.4f), listOf(0.22f, 11.4f, 8.4f), listOf(0.38f, 10.6f, 7.6f),
    listOf(0.55f, 12.4f, 8.6f), listOf(0.72f, 14.6f, 9.8f), listOf(0.86f, 14.8f, 8.8f), listOf(0.95f, 12f, 7f), listOf(1.03f, 7f, 5.4f),
)

/** The motions of the catalogue's steps, from res/raw/exercise_motions.json (written by scripts/motion/generate.py). */
object ExerciseMotions {
    /** One motion as stored: each pose is a flat row of [POSE_SIZE] numbers, in the order [pose] reads them. */
    @Serializable
    private class Stored(
        val facing: Boolean = false, val round: Boolean = false, val floor: Boolean = true, val mirror: Boolean = false, val close: Boolean = false, val travel: Float = 0f, val steps: Boolean = false, val still: Int? = null,
        val yaw: Float, val props: List<StoredProp> = emptyList(), val poses: List<List<Float>>,
        /** Per pose: both palms and both thumbs as directions, then the grip. */
        val hands: List<List<Float>>? = null,
    )

    @Serializable
    private class StoredProp(val kind: PropKind, val at: List<Float> = emptyList())

    private const val POSE_SIZE = 35
    @Volatile private var lines: Map<String, String>? = null
    private val read = ConcurrentHashMap<String, ExerciseMotion>()

    /**
     * The file holds one step a line (scripts/motion/generate.py), so a step is worked out alone, when it is first
     * drawn. Reading all of them at once kept the first screen waiting on a slow phone.
     */
    fun of(context: Context, stepId: String): ExerciseMotion? = read[stepId] ?: linesOf(context)[stepId]?.let { line ->
        motion(Json.decodeFromString<Stored>(line)).also { read[stepId] = it }
    }

    // Two threads may both split the file the first time; neither waits for the other.
    private fun linesOf(context: Context): Map<String, String> = lines ?: split(context.resources.openRawResource(R.raw.exercise_motions).bufferedReader().use { it.readText() }).also { lines = it }

    /** The stored motion of each step in [json], not yet read. */
    internal fun split(json: String): Map<String, String> = json.lineSequence().filter { it.startsWith('"') }.associate { line ->
        val end = line.indexOf('"', 1)
        line.substring(1, end) to line.substring(end + 2).removeSuffix(",")
    }

    fun parse(json: String): Map<String, ExerciseMotion> = split(json).mapValues { (_, line) -> motion(Json.decodeFromString<Stored>(line)) }

    private fun motion(m: Stored): ExerciseMotion {
        val poses = m.poses.map(::pose)
        val withHands = m.hands?.let { hands -> poses.zip(hands, ::handsOf) } ?: poses
        return ExerciseMotion(m.facing, m.round, m.floor, m.mirror, m.close, m.travel, m.steps, m.still, m.yaw, m.props.map { Prop(it.kind, it.at) }, withHands)
    }

    private fun handsOf(pose: Pose, row: List<Float>): Pose {
        val ways = row.take(12).chunked(3) { (x, y, z) -> Vec(x, y, z) }
        return pose.copy(palms = ways.take(2), thumbs = ways.drop(2), grip = row[12])
    }

    private fun pose(row: List<Float>): Pose {
        require(row.size == POSE_SIZE) { "A pose has $POSE_SIZE numbers, not ${row.size}" }
        val n = row.iterator()
        fun one() = n.next()
        fun place() = Vec(one(), one(), one())
        fun <T> two(read: () -> T) = List(2) { read() }
        return Pose(
            hip = place(), torso = one(), tilt = one(), twist = one(), hipTwist = one(), head = one(), nod = one(), look = one(), curve = one(), splay = one(), shrug = one(), hipTilt = one(),
            hold = one().toInt(), move = one().toInt(), hands = two(::place), feet = two(::place), elbows = two(::one), knees = two(::one),
            toes = two(::one).map { toe -> toe.takeIf { it != NO_TOE } },
            free = one().toInt().let { limbs -> List(4) { limbs shr it and 1 == 1 } },
        )
    }
}
