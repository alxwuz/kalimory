package io.github.gonbei774.calisthenicsmemory.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.compositeOver
import androidx.compose.ui.graphics.luminance

/**
 * The exercise figure's own colours. They are the same in every theme, as a picture's are; only the outline, the
 * [floor] and the shadow follow the [ground] it stands on. "Far" is the side of the body turned away from us.
 */
class FigureColors(
    val ground: Color,
    val body: Color = Color(0xFFE9BEA0), val farBody: Color = Color(0xFFD6AA8D),
    val muscle: Color = Color(0xFFC83E14), val farMuscle: Color = Color(0xFFB63E1C),
    val shorts: Color = Color(0xFF464E6E), val farShorts: Color = Color(0xFF3A415E),
    val hair: Color = Color(0xFF4A3228),
    val gear: Color = Color(0xFF8C807A), val gearTop: Color = Color(0xFFB0A59E), val gearSide: Color = Color(0xFF766A64),
    val band: Color = Color(0xFF26786E),
) {
    private val dark = ground.luminance() < 0.3f
    val shoe = if (dark) Color(0xFF6E6876) else Color(0xFF34303A)
    val line = if (dark) Color(0xFF4A2E22) else Color(0xFF784E3A)
    val floor = (if (dark) Color.White.copy(alpha = 0.07f) else Color.Black.copy(alpha = 0.05f)).compositeOver(ground)
    val shadow = (if (dark) Color.Black.copy(alpha = 0.35f) else Color.Black.copy(alpha = 0.13f)).compositeOver(ground)
}

@Composable
fun figureColors(ground: Color = MaterialTheme.colorScheme.surfaceContainerHigh) = FigureColors(ground)
