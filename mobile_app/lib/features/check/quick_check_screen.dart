import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';
import 'package:speech_to_text/speech_recognition_result.dart';
import 'package:speech_to_text/speech_to_text.dart';

class QuickCheckScreen extends ConsumerStatefulWidget {
  const QuickCheckScreen({super.key});

  @override
  ConsumerState<QuickCheckScreen> createState() => _QuickCheckScreenState();
}

class _QuickCheckScreenState extends ConsumerState<QuickCheckScreen> {
  final SpeechToText _speech = SpeechToText();
  int _index = 0;
  int? _selected;
  int _correct = 0;
  bool _listening = false;
  bool _speechReady = false;
  String _heard = '';

  @override
  void dispose() {
    _speech.stop();
    super.dispose();
  }

  QuizQuestion get _question => MockData.questions[_index];

  void _choose(int optionIndex) {
    if (_selected != null) {
      return;
    }
    setState(() => _selected = optionIndex);
    if (optionIndex == _question.correctIndex) {
      _correct++;
    }
  }

  Future<void> _ensureSpeech() async {
    if (_speechReady) {
      return;
    }
    _speechReady = await _speech.initialize(
      onError: (error) {
        if (!mounted) {
          return;
        }
        setState(() => _listening = false);
        final String msg = error.errorMsg;
        final bool benign = msg.contains('timeout') || msg.contains('no_match');
        final String text = benign
            ? 'Didn’t catch that. Try again, speak clearly, or tap an option.'
            : msg.contains('network')
                ? 'Voice input needs network/speech service. Check connection or tap an option.'
                : 'Voice input error: $msg';
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text)));
      },
      onStatus: (status) {
        if (!mounted) {
          return;
        }
        if (status == 'notListening' || status == 'done') {
          setState(() => _listening = false);
        }
      },
    );
  }

  int? _matchOption(String words) {
    final String normalized = words.toLowerCase().trim();
    if (normalized.isEmpty) {
      return null;
    }
    final List<String> options = _question.options;
    for (int i = 0; i < options.length; i++) {
      final String option = options[i].toLowerCase();
      if (normalized == option || normalized.contains(option) || option.contains(normalized)) {
        return i;
      }
    }
    const Map<String, int> ordinals = {
      'one': 0, 'first': 0, '1': 0, 'a': 0,
      'two': 1, 'second': 1, '2': 1, 'b': 1,
      'three': 2, 'third': 2, '3': 2, 'c': 2,
      'four': 3, 'fourth': 3, '4': 3, 'd': 3,
    };
    for (final MapEntry<String, int> entry in ordinals.entries) {
      if (normalized.contains(entry.key) && entry.value < options.length) {
        return entry.value;
      }
    }
    return null;
  }

  void _onSpeechResult(SpeechRecognitionResult result) {
    if (!mounted) {
      return;
    }
    setState(() => _heard = result.recognizedWords);
    final int? match = _matchOption(result.recognizedWords);
    if (match != null && _selected == null) {
      _speech.stop();
      setState(() => _listening = false);
      _choose(match);
      return;
    }
    if (result.finalResult && _selected == null && result.recognizedWords.trim().isNotEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Heard "$_heard". Tap the matching option or try again.')),
      );
    }
  }

  Future<void> _answerByVoice() async {
    if (_listening || _selected != null) {
      return;
    }
    await _ensureSpeech();
    if (!_speechReady) {
      if (!mounted) {
        return;
      }
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Microphone/speech not available on this device.'),
        ),
      );
      return;
    }
    setState(() {
      _listening = true;
      _heard = '';
    });
    await _speech.listen(
      onResult: _onSpeechResult,
      listenOptions: SpeechListenOptions(
        listenMode: ListenMode.dictation,
        cancelOnError: false,
        partialResults: true,
        autoPunctuation: false,
        listenFor: const Duration(seconds: 12),
        pauseFor: const Duration(seconds: 4),
      ),
    );
  }

  void _next() {
    _speech.stop();
    if (_index < MockData.questions.length - 1) {
      setState(() {
        _index++;
        _selected = null;
        _heard = '';
        _listening = false;
      });
      return;
    }
    ref
        .read(appProvider.notifier)
        .recordQuizResult(_correct, MockData.questions.length);
    context.go('/results');
  }

  @override
  Widget build(BuildContext context) {
    final QuizQuestion question = _question;

    return ScreenScaffold(
      title: 'Quick check',
      subtitle: 'Question ${_index + 1} of ${MockData.questions.length}',
      children: [
        AppProgressBar(
          value: (_index + 1) / MockData.questions.length,
          height: 8,
        ),
        const SizedBox(height: 20),
        SurfaceCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(question.hint, style: Theme.of(context).textTheme.bodySmall),
              const SizedBox(height: 10),
              Text(question.prompt, style: Theme.of(context).textTheme.titleLarge),
            ],
          ),
        ),
        const SizedBox(height: 16),
        for (int i = 0; i < question.options.length; i++) ...[
          SurfaceCard(
            onTap: () => _choose(i),
            color: _selected == i ? AppColors.periwinkle : AppColors.card,
            padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    question.options[i],
                    style: Theme.of(context).textTheme.bodyLarge,
                  ),
                ),
                if (_selected == i)
                  Icon(
                    i == question.correctIndex
                        ? Icons.check_circle_rounded
                        : Icons.cancel_rounded,
                    color: i == question.correctIndex
                        ? AppColors.mintInk
                        : AppColors.redInk,
                  ),
              ],
            ),
          ),
          const SizedBox(height: 12),
        ],
        const SizedBox(height: 4),
        SoftButton(
          label: _listening ? 'Listening… tap an option to stop' : 'Answer by voice',
          icon: Icons.mic_none_rounded,
          onPressed: _answerByVoice,
        ),
        if (_listening || _heard.isNotEmpty) ...[
          const SizedBox(height: 8),
          Text(
            _heard.isEmpty ? 'Say the option, or “option one/two/three”.' : 'Heard: $_heard',
            style: Theme.of(context).textTheme.bodySmall,
            textAlign: TextAlign.center,
          ),
        ],
        const SizedBox(height: 18),
        PrimaryButton(
          label: _index == MockData.questions.length - 1
              ? 'See results'
              : 'Next question',
          icon: Icons.arrow_forward_rounded,
          onPressed: _selected == null ? null : _next,
        ),
      ],
    );
  }
}
