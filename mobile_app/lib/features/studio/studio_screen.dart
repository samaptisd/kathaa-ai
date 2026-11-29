import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';

class StudioScreen extends ConsumerStatefulWidget {
  const StudioScreen({super.key});

  @override
  ConsumerState<StudioScreen> createState() => _StudioScreenState();
}

class _StudioScreenState extends ConsumerState<StudioScreen> {
  final TextEditingController _titleController =
      TextEditingController(text: 'Class 5 Science');
  final TextEditingController _priceController =
      TextEditingController(text: '₹149');
  bool _notesUploaded = false;

  @override
  void dispose() {
    _titleController.dispose();
    _priceController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final AppState state = ref.watch(appProvider);
    final String title = _titleController.text.trim().isEmpty
        ? 'Untitled course'
        : _titleController.text.trim();
    final bool published = state.isPublished(title);

    return ScreenScaffold(
      title: 'Tutor studio',
      subtitle: 'Create once, earn 80% on every sale',
      children: [
        SurfaceCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const SectionLabel('THIS MONTH'),
              const SizedBox(height: 8),
              Text(
                '₹${state.earnings}',
                style: Theme.of(context).textTheme.headlineLarge?.copyWith(
                      color: AppColors.indigo,
                    ),
              ),
              const SizedBox(height: 8),
              Text(
                '80% royalty · ${state.students} students',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
        const SizedBox(height: 14),
        SurfaceCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text('New course', style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: 14),
              SoftButton(
                label: _notesUploaded ? 'Notes added' : 'Upload notes or PDF',
                icon: Icons.upload_file_rounded,
                onPressed: () => setState(() => _notesUploaded = true),
              ),
              const SizedBox(height: 18),
              _StudioField(label: 'Title', controller: _titleController),
              const SizedBox(height: 12),
              _StudioField(
                label: 'Price per chapter',
                controller: _priceController,
              ),
            ],
          ),
        ),
        const SizedBox(height: 14),
        SurfaceCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text('Where students struggle',
                  style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: 14),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (int i = 0;
                      i < MockData.struggleTopics.length;
                      i++) ...[
                    AppPill(
                      label:
                          '${MockData.struggleTopics[i]} ${MockData.strugglePercentages[i]}%',
                      background: i.isEven
                          ? AppColors.softRed
                          : AppColors.softYellow,
                      foreground: i.isEven
                          ? AppColors.redInk
                          : const Color(0xFF92610A),
                    ),
                  ],
                ],
              ),
            ],
          ),
        ),
        const SizedBox(height: 20),
        PrimaryButton(
          label: published ? 'Published' : 'Publish course',
          icon: published ? Icons.check_circle_rounded : Icons.publish_rounded,
          onPressed: published
              ? null
              : () {
                  ref.read(appProvider.notifier).publishCourse(title);
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(content: Text('$title published')),
                  );
                },
        ),
      ],
    );
  }
}

class _StudioField extends StatelessWidget {
  const _StudioField({required this.label, required this.controller});

  final String label;
  final TextEditingController controller;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        SizedBox(
          width: 132,
          child: Text(label, style: Theme.of(context).textTheme.bodySmall),
        ),
        Expanded(
          child: TextField(
            controller: controller,
            decoration: InputDecoration(
              filled: true,
              fillColor: AppColors.reading,
              contentPadding:
                  const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
                borderSide: const BorderSide(color: AppColors.border),
              ),
              enabledBorder: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
                borderSide: const BorderSide(color: AppColors.border),
              ),
            ),
            style: Theme.of(context).textTheme.bodyLarge,
          ),
        ),
      ],
    );
  }
}
