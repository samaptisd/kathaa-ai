import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';

class StudyScreen extends ConsumerWidget {
  const StudyScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final AppState state = ref.watch(appProvider);

    return ScreenScaffold(
      title: 'Study',
      subtitle: '${state.className} · Your learning path',
      showBack: false,
      children: [
        SurfaceCard(
          color: AppColors.periwinkle,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text('Current chapter', style: Theme.of(context).textTheme.bodySmall),
              const SizedBox(height: 6),
              Text(MockData.chapterTitle,
                  style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 14),
              AppProgressBar(value: state.readsCompleted / state.readsTotal),
              const SizedBox(height: 8),
              Text(
                '${state.readsCompleted} of ${state.readsTotal} reads done',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
        const SizedBox(height: 18),
        for (final session in MockData.sessions) ...[
          SurfaceCard(
            onTap: () => context.go(session.route),
            child: Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: session.done ? AppColors.mint : AppColors.periwinkle,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(
                    session.icon,
                    color: session.done ? AppColors.mintInk : AppColors.indigo,
                  ),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(session.title,
                          style: Theme.of(context).textTheme.titleMedium),
                      const SizedBox(height: 4),
                      Text(session.detail,
                          style: Theme.of(context).textTheme.bodySmall),
                    ],
                  ),
                ),
                const Icon(Icons.chevron_right_rounded, color: AppColors.muted),
              ],
            ),
          ),
          const SizedBox(height: 12),
        ],
        const SizedBox(height: 6),
        Center(
          child: AppPill(
            label: '+ Upload new chapter',
            icon: Icons.add_rounded,
            onTap: () => context.go('/chapter/new'),
          ),
        ),
      ],
    );
  }
}
