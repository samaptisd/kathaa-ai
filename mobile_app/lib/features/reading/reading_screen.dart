import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/ai_background.dart';
import 'package:kathaa_ai/core/audio.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';

class ReadingScreen extends ConsumerStatefulWidget {
  const ReadingScreen({super.key});

  @override
  ConsumerState<ReadingScreen> createState() => _ReadingScreenState();
}

class _ReadingScreenState extends ConsumerState<ReadingScreen> {
  Timer? _listenTimer;
  bool _listening = false;
  int _aligned = 0;
  bool _needsHelp = false;

  @override
  void dispose() {
    _listenTimer?.cancel();
    AppAudio.instance.stop();
    super.dispose();
  }

  void _startListening() {
    if (_listening) {
      return;
    }
    setState(() {
      _listening = true;
      _needsHelp = false;
      _aligned = 0;
    });
    ref.read(appProvider.notifier).completeRead();
    _listenTimer = Timer(const Duration(milliseconds: 1600), () {
      if (!mounted) {
        return;
      }
      setState(() {
        _listening = false;
        _aligned = 4;
        _needsHelp = true;
      });
    });
  }

  void _pause() {
    _listenTimer?.cancel();
    AppAudio.instance.stop();
    setState(() {
      _listening = false;
    });
  }

  Future<void> _hearSentence() async {
    final bool ok = await AppAudio.instance.speak(
      'Plants prepare their own food through photosynthesis.',
      language: ref.read(appProvider).selectedVoice,
    );
    if (!mounted || ok) {
      return;
    }
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          AppAudio.instance.lastError ??
              'Audio unavailable. Check device volume and TTS engine.',
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final AppState state = ref.watch(appProvider);

    return ScreenScaffold(
      title: 'Read aloud',
      subtitle: 'Ch. 2 · Pass ${state.readsCompleted} of ${state.readsTotal}',
      background: const AiPulseBackground(),
      children: [
        SurfaceCard(
          color: AppColors.reading,
          padding: const EdgeInsets.fromLTRB(22, 28, 22, 24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              Text(
                'Plants prepare their own',
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(height: 1.35),
                textAlign: TextAlign.center,
              ),
              Text(
                'food through',
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(height: 1.35),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 8),
              Text(
                MockData.syllables.join(' · '),
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                      color: AppColors.indigo,
                      height: 1.35,
                    ),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 22),
              Wrap(
                alignment: WrapAlignment.center,
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (int i = 0; i < MockData.syllables.length; i++)
                    _SyllableChip(
                      label: MockData.syllables[i],
                      state: i < _aligned
                          ? _SyllableState.aligned
                          : (_needsHelp && i == 4)
                              ? _SyllableState.wrong
                              : _SyllableState.idle,
                    ),
                ],
              ),
            ],
          ),
        ),
        const SizedBox(height: 22),
        Center(
          child: GestureDetector(
            onTap: _startListening,
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 220),
              width: 96,
              height: 96,
              decoration: BoxDecoration(
                color: AppColors.indigo,
                shape: BoxShape.circle,
                boxShadow: [
                  BoxShadow(
                    color: AppColors.indigo.withValues(alpha: _listening ? 0.45 : 0.22),
                    blurRadius: _listening ? 28 : 14,
                    spreadRadius: _listening ? 6 : 0,
                  ),
                ],
              ),
              child: Icon(
                Icons.mic_rounded,
                size: 42,
                color: Colors.white,
              ),
            ),
          ),
        ),
        const SizedBox(height: 12),
        Center(
          child: Text(
            _listening
                ? 'Listening… green = aligned, red = mispronounced'
                : (_needsHelp
                    ? 'One word needs a little help'
                    : 'Tap the mic and read the sentence aloud'),
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.bodySmall,
          ),
        ),
        const SizedBox(height: 20),
        Center(
          child: SoftButton(
            label: 'Hear sentence',
            icon: Icons.volume_up_rounded,
            onPressed: _hearSentence,
          ),
        ),
        const SizedBox(height: 10),
        Center(
          child: SoftButton(
            label: 'Pause',
            icon: Icons.pause_rounded,
            onPressed: _pause,
          ),
        ),
        if (_needsHelp) ...[
          const SizedBox(height: 22),
          PrimaryButton(
            label: 'Fix this word',
            icon: Icons.auto_fix_high_rounded,
            onPressed: () => context.go('/coach'),
          ),
          const SizedBox(height: 10),
          SoftButton(
            label: 'Continue to quick check',
            icon: Icons.arrow_forward_rounded,
            onPressed: () => context.go('/quick-check'),
          ),
        ],
      ],
    );
  }
}

enum _SyllableState { idle, aligned, wrong }

class _SyllableChip extends StatelessWidget {
  const _SyllableChip({required this.label, required this.state});

  final String label;
  final _SyllableState state;

  @override
  Widget build(BuildContext context) {
    final Color background = switch (state) {
      _SyllableState.aligned => AppColors.mint,
      _SyllableState.wrong => AppColors.softRed,
      _SyllableState.idle => AppColors.periwinkle,
    };
    final Color foreground = switch (state) {
      _SyllableState.aligned => AppColors.mintInk,
      _SyllableState.wrong => AppColors.redInk,
      _SyllableState.idle => AppColors.indigo,
    };

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
      decoration: BoxDecoration(
        color: background,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Text(
        label,
        style: TextStyle(
          fontSize: 15,
          fontWeight: FontWeight.w700,
          color: foreground,
        ),
      ),
    );
  }
}
