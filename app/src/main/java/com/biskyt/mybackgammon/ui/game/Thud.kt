package com.biskyt.mybackgammon.ui.game

import android.content.Context
import android.media.AudioAttributes
import android.os.Build
import android.os.VibrationAttributes
import android.os.VibrationEffect
import android.os.Vibrator

/** The parts of the thud, in milliseconds, and how strong each one is (up to 255): a hard hit that dies away. */
private val THUD_MS = longArrayOf(70, 70)
private val THUD_STRENGTH = intArrayOf(255, 100)

/**
 * The thud of a stomp. It drives the vibration motor itself, as a game's own effect. The system's touch feedback
 * (`performHapticFeedback`) gave no thud on the owner's Galaxy Z Fold 6. A phone with no motor does nothing.
 */
internal fun Context.thud() {
    val vibrator = getSystemService(Vibrator::class.java) ?: return
    val effect = VibrationEffect.createWaveform(THUD_MS, THUD_STRENGTH, -1)
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
        vibrator.vibrate(effect, VibrationAttributes.createForUsage(VibrationAttributes.USAGE_MEDIA))
    } else {
        // Older versions of Android read a game's use as media too.
        @Suppress("DEPRECATION")
        vibrator.vibrate(effect, AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).build())
    }
}
