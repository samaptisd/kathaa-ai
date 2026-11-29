import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';

class ResultsScreen extends ConsumerWidget {
  const ResultsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final AppState state = ref.watch(appProvider);
    final double score = state.quizTotal == 0
        ? 0
        : state.quizCorrect / state.quizTotal;

    return ScreenScaffold(
      title: 'Great work!',
      subtitle: 'State 08–09 · Results',
      children: [
        SurfaceCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              Text(
                '${state.quizCorrect}/${state.quizTotal}',
                style: Theme.of(context).textTheme.headlineLarge?.copyWith(
                      fontSize: 48,
                      color: AppColors.indigo,
                    ),
              ),
              const SizedBox(height: 10),
              AppProgressBar(value: score),
              const SizedBox(height: 14),
              Text(
                'Missed: ${MockData.missedConcept}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
        const SizedBox(height: 18),
        SurfaceCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text('Homework (3 questions)',
                      style: Theme.of(context).textTheme.titleMedium),
                  if (state.homeworkSaved)
                    const Icon(Icons.check_circle_rounded,
                        color: AppColors.mintInk, size: 20),
                ],
              ),
              const SizedBox(height: 16),
              for (int i = 0; i < MockData.homework.length; i++) ...[
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('${i + 1}.',
                        style: Theme.of(context).textTheme.titleMedium),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        MockData.homework[i],
                        style: Theme.of(context).textTheme.bodyLarge,
                      ),
                    ),
                  ],
                ),
                if (i != MockData.homework.length - 1)
                  const SizedBox(height: 14),
              ],
              if (state.homeworkSnapped) ...[
                const SizedBox(height: 16),
                AppPill(
                  label: 'Handwritten homework captured',
                  icon: Icons.check_rounded,
                  background: AppColors.mint,
                  foreground: AppColors.mintInk,
                ),
              ],
            ],
          ),
        ),
        const SizedBox(height: 20),
        PrimaryButton(
          label: state.homeworkSnapped
              ? 'Homework captured'
              : 'Snap handwritten homework',
          icon: Icons.photo_camera_rounded,
          onPressed: () {
            ref.read(appProvider.notifier).snapHomework();
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(content: Text('Homework captured in offline demo')),
            );
          },
        ),
        const SizedBox(height: 12),
        SoftButton(
          label: state.homeworkSaved ? 'Saved for tomorrow' : 'Save for tomorrow',
          icon: Icons.bookmark_border_rounded,
          onPressed: () {
            ref.read(appProvider.notifier).saveHomework();
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(content: Text('Saved for tomorrow')),
            );
          },
        ),
        const SizedBox(height: 16),
        Center(
          child: AppPill(
            label: 'Back to home',
            onTap: () => context.go('/home'),
            icon: Icons.home_outlined,
          ),
        ),
      ],
    );
  }
}
