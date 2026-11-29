import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final AppState state = ref.watch(appProvider);

    return ScreenScaffold(
      title: 'Namaste, ${state.learnerName}',
      subtitle: '${state.className} · ${state.languages}',
      showBack: false,
      children: [
        const SizedBox(height: 8),
        SurfaceCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const SectionLabel('CONTINUE'),
              const SizedBox(height: 12),
              Text(MockData.chapterTitle, style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 6),
              Text(
                'State 04 · Read aloud · ${state.readsCompleted} of '
                '${state.readsTotal} reads',
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 18),
              AppProgressBar(value: state.readsCompleted / state.readsTotal),
              const SizedBox(height: 20),
              PrimaryButton(
                label: 'Resume session',
                icon: Icons.play_arrow_rounded,
                onPressed: () => context.go('/reading'),
              ),
              const SizedBox(height: 10),
              Center(
                child: AppPill(
                  label: 'Day-2 revision · 3 min',
                  background: AppColors.periwinkle,
                  onTap: () => context.go('/study'),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 14),
        SurfaceCard(
          onTap: () => context.go('/coach'),
          child: Row(
            children: [
              Container(
                padding: const EdgeInsets.all(10),
                decoration: const BoxDecoration(
                  color: AppColors.softRed,
                  shape: BoxShape.circle,
                ),
                child: const Icon(Icons.record_voice_over_rounded,
                    color: AppColors.redInk, size: 20),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Yesterday’s mistake words:',
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                    const SizedBox(height: 4),
                    Text(
                      MockData.mistakeWords.join(', '),
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
              const Icon(Icons.chevron_right_rounded, color: AppColors.muted),
            ],
          ),
        ),
        const SizedBox(height: 14),
        SurfaceCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Text(
                      'Chapters passed ${state.chaptersPassed} of '
                      '${state.chaptersTotal}',
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                  ),
                  AppPill(
                    label: 'Mastery test · Unlocks at 70%',
                    background: AppColors.softYellow,
                    foreground: const Color(0xFF92610A),
                  ),
                ],
              ),
              const SizedBox(height: 14),
              AppProgressBar(value: state.masteryPercent / 100),
              const SizedBox(height: 8),
              Text(
                '${state.masteryPercent}% mastery',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
        const SizedBox(height: 20),
        Center(
          child: Wrap(
            alignment: WrapAlignment.center,
            spacing: 10,
            runSpacing: 10,
            children: [
              AppPill(
                label: '+ Upload new chapter',
                icon: Icons.add_rounded,
                onTap: () => context.go('/chapter/new'),
              ),
              AppPill(
                label: 'Create account',
                icon: Icons.person_add_rounded,
                onTap: () => context.go('/account/new'),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
