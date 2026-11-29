import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';

class CoursesScreen extends ConsumerWidget {
  const CoursesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final AppState state = ref.watch(appProvider);

    return ScreenScaffold(
      title: 'Tutor courses',
      subtitle: 'AI classroom is free. Pay only for tutor content.',
      showBack: false,
      children: [
        for (final course in MockData.courses) ...[
          SurfaceCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: AppColors.periwinkle,
                        borderRadius: BorderRadius.circular(14),
                      ),
                      child: Icon(
                        course.isNotes
                            ? Icons.science_outlined
                            : Icons.menu_book_outlined,
                        color: AppColors.indigo,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(course.title,
                              style: Theme.of(context).textTheme.titleMedium),
                          const SizedBox(height: 4),
                          Text(course.subtitle,
                              style: Theme.of(context).textTheme.bodySmall),
                        ],
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 14),
                Text(course.detail, style: Theme.of(context).textTheme.bodySmall),
                const SizedBox(height: 14),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    AppPill(
                      label: course.practiceLabel,
                      background: AppColors.mint,
                      foreground: AppColors.mintInk,
                    ),
                    AppPill(label: course.priceLabel),
                  ],
                ),
                const SizedBox(height: 18),
                if (state.isPurchased(course.title))
                  SoftButton(
                    label: 'Purchased · Open course',
                    icon: Icons.check_circle_rounded,
                    onPressed: () => ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(content: Text('${course.title} is ready')),
                    ),
                  )
                else
                  PrimaryButton(
                    label: course.actionLabel,
                    icon: Icons.lock_open_rounded,
                    onPressed: () {
                      ref.read(appProvider.notifier).purchase(course.title);
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(content: Text('${course.title} unlocked')),
                      );
                    },
                  ),
              ],
            ),
          ),
          const SizedBox(height: 14),
        ],
        SurfaceCard(
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
          child: Row(
            children: [
              const Icon(Icons.shopping_bag_outlined, color: AppColors.indigo),
              const SizedBox(width: 10),
              Text(
                'Purchased ${state.purchasedCount} course'
                '${state.purchasedCount == 1 ? '' : 's'}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
        const SizedBox(height: 18),
        Center(
          child: AppPill(
            label: 'Open tutor studio',
            icon: Icons.video_call_outlined,
            onTap: () => context.go('/studio'),
          ),
        ),
      ],
    );
  }
}
