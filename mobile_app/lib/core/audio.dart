import 'package:flutter/foundation.dart';
import 'package:flutter_tts/flutter_tts.dart';

class AppAudio {
  AppAudio._();

  static final AppAudio instance = AppAudio._();

  final FlutterTts _tts = FlutterTts();
  bool _initialized = false;
  String? lastError;

  Future<void> _init() async {
    if (_initialized) {
      return;
    }
    try {
      await _tts.awaitSpeakCompletion(true);
      await _tts.setVolume(1.0);
      await _tts.setPitch(1.0);
      _initialized = true;
    } catch (error) {
      lastError = 'TTS init failed: $error';
      debugPrint(lastError);
    }
  }

  Future<bool> speak(
    String text, {
    String language = 'English',
    double rate = 0.45,
  }) async {
    final String trimmed = text.trim();
    if (trimmed.isEmpty) {
      lastError = 'No text to speak.';
      return false;
    }
    await _init();
    try {
      await _tts.stop();
      final String locale = switch (language) {
        'Bengali' => 'bn-BD',
        'Hindi' => 'hi-IN',
        _ => 'en-US',
      };
      final dynamic available = await _tts.isLanguageAvailable(locale);
      final bool localeAvailable =
          available == true || available == 1 || available == '1';
      final String targetLocale =
          localeAvailable || locale == 'en-US' ? locale : 'en-US';
      await _tts.setLanguage(targetLocale);
      await _tts.setSpeechRate(rate);
      await _tts.setVolume(1.0);
      await _tts.setPitch(1.0);
      dynamic result = await _tts.speak(trimmed);
      bool ok = result == null || result == 1 || result == '1' || result == true;
      if (!ok) {
        // Retry once with default engine/locale - emulators often fail on first attempt.
        await _tts.setLanguage('en-US');
        result = await _tts.speak(trimmed);
        ok = result == null || result == 1 || result == '1' || result == true;
      }
      if (!ok) {
        final dynamic engines = await _tts.getEngines;
        final dynamic defaultEngine = await _tts.getDefaultEngine;
        lastError =
            'TTS could not start playback (engine: $defaultEngine, engines: $engines). '
            'On Android emulator check Text-to-speech output and volume.';
        debugPrint('TTS speak failed result=$result $lastError');
      } else {
        lastError = null;
      }
      return ok;
    } catch (error) {
      lastError = 'TTS speak failed: $error';
      debugPrint(lastError);
      return false;
    }
  }

  Future<void> stop() async {
    if (!_initialized) {
      return;
    }
    try {
      await _tts.stop();
    } catch (error) {
      debugPrint('TTS stop failed: $error');
    }
  }
}
