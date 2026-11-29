import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:kathaa_ai/core/ai_background.dart';
import 'package:kathaa_ai/core/audio.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';

class PronunciationScreen extends ConsumerStatefulWidget {
  const PronunciationScreen({super.key});

  @override
  ConsumerState<PronunciationScreen> createState() => _PronunciationScreenState();
}

class _PronunciationScreenState extends ConsumerState<PronunciationScreen> {
  bool _playingSlowly = false;

  @override
  void dispose() {
    AppAudio.instance.stop();
    super.dispose();
  }

  Future<void> _playSlowly() async {
    if (_playingSlowly) {
      return;
    }
    setState(() => _playingSlowly = true);
    final bool ok = await AppAudio.instance.speak(
      MockData.syllables.join(', '),
      language: ref.read(appProvider).selectedVoice,
      rate: 0.32,
    );
    if (!mounted) {
      return;
    }
    setState(() => _playingSlowly = false);
    if (!ok) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            AppAudio.instance.lastError ??
                'Audio unavailable. Check device volume and TTS engine.',
          ),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final AppState state = ref.watch(appProvider);
    final bool logged =
        state.loggedMistakes.contains(MockData.syllables.first);

    return ScreenScaffold(
      title: 'Let’s fix one word',
      subtitle: 'State 05 · AI coach',
      background: const AiPulseBackground(),
      children: [
        SurfaceCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const SectionLabel('YOU SAID'),
              const SizedBox(height: 8),
              Text(
                MockData.heardWord,
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                      color: AppColors.redInk,
                    ),
              ),
              const SizedBox(height: 18),
              const Divider(),
              const SizedBox(height: 18),
              const SectionLabel('SAY IT LIKE THIS'),
              const SizedBox(height: 10),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (final syllable in MockData.syllables)
                    AppPill(label: syllable),
                ],
              ),
            ],
          ),
        ),
        const SizedBox(height: 14),
        SurfaceCard(
          color: AppColors.periwinkle,
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                padding: const EdgeInsets.all(9),
                decoration: const BoxDecoration(
                  color: AppColors.indigo,
                  shape: BoxShape.circle,
                ),
                child: const Icon(Icons.smart_toy_rounded,
                    color: Colors.white, size: 20),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  '“${MockData.coachTip}”',
                  style: Theme.of(context).textTheme.bodyLarge?.copyWith(height: 1.4),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 18),
        const SectionLabel('VOICE'),
        const SizedBox(height: 10),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final voice in MockData.voices)
              AppPill(
                label: voice,
                background: state.selectedVoice == voice
                    ? AppColors.indigo
                    : AppColors.card,
                foreground: state.selectedVoice == voice
                    ? Colors.white
                    : AppColors.indigo,
                onTap: () => ref.read(appProvider.notifier).selectVoice(voice),
              ),
          ],
        ),
        const SizedBox(height: 22),
        SoftButton(
          label: _playingSlowly ? 'Playing slowly…' : 'Play slowly',
          icon: Icons.slow_motion_video_rounded,
          onPressed: _playSlowly,
        ),
        const SizedBox(height: 12),
        PrimaryButton(
          label: 'Repeat after me',
          icon: Icons.mic_none_rounded,
          onPressed: () async {
            final messenger = ScaffoldMessenger.of(context);
            final String voice = state.selectedVoice;
            ref.read(appProvider.notifier).addMistake(MockData.syllables.first);
            final bool ok = await AppAudio.instance.speak(
              '${MockData.syllables.join(' ')}. Now you try.',
              language: voice,
            );
            if (!mounted) {
              return;
            }
            messenger.showSnackBar(
              SnackBar(
                content: Text(
                  ok
                      ? 'Good try! Watch the green beats.'
                      : (AppAudio.instance.lastError ??
                          'Audio unavailable. Check device volume and TTS engine.'),
                ),
              ),
            );
          },
        ),
        const SizedBox(height: 14),
        SurfaceCard(
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
          child: Row(
            children: [
              Icon(
                logged ? Icons.check_circle_rounded : Icons.bookmark_border_rounded,
                color: logged ? AppColors.mintInk : AppColors.muted,
              ),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  logged
                      ? 'Logged to mistake ledger · photosynthesis'
                      : 'Logged to mistake ledger photosynthesis',
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
