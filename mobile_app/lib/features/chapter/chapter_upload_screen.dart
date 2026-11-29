import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';

class ChapterUploadScreen extends StatefulWidget {
  const ChapterUploadScreen({super.key});

  @override
  State<ChapterUploadScreen> createState() => _ChapterUploadScreenState();
}

class _ChapterUploadScreenState extends State<ChapterUploadScreen> {
  bool _extracting = false;
  bool _extracted = false;

  Future<void> _simulateExtraction() async {
    if (_extracting) {
      return;
    }
    setState(() {
      _extracting = true;
      _extracted = false;
    });
    await Future<void>.delayed(const Duration(milliseconds: 800));
    if (!mounted) {
      return;
    }
    setState(() {
      _extracting = false;
      _extracted = true;
    });
  }

  @override
  Widget build(BuildContext context) {
    return ScreenScaffold(
      title: 'New chapter',
      subtitle: 'Upload a PDF or snap a photo',
      children: [
        SurfaceCard(
          onTap: _simulateExtraction,
          color: AppColors.reading,
          padding: const EdgeInsets.symmetric(vertical: 34, horizontal: 20),
          child: Column(
            children: [
              Icon(
                _extracting ? Icons.hourglass_top_rounded : Icons.upload_file_rounded,
                size: 42,
                color: AppColors.indigo,
              ),
              const SizedBox(height: 14),
              Text(
                _extracting ? 'Reading your chapter…' : 'Drop PDF or take photo',
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.titleMedium,
              ),
              const SizedBox(height: 6),
              Text(
                'Offline demo · sample text is used automatically',
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.bodySmall,
              ),
              if (_extracting) ...[
                const SizedBox(height: 18),
                const AppProgressBar(value: 0.6),
              ],
            ],
          ),
        ),
        const SizedBox(height: 14),
        Row(
          children: [
            Expanded(
              child: SoftButton(
                label: 'Camera',
                icon: Icons.photo_camera_rounded,
                onPressed: _simulateExtraction,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: SoftButton(
                label: 'PDF',
                icon: Icons.picture_as_pdf_rounded,
                onPressed: _simulateExtraction,
              ),
            ),
          ],
        ),
        if (_extracted) ...[
          const SizedBox(height: 18),
          const SectionLabel('TEXT EXTRACTED'),
          const SizedBox(height: 8),
          SurfaceCard(
            child: Text(
              MockData.extractedText,
              style: Theme.of(context).textTheme.bodyLarge?.copyWith(height: 1.5),
            ),
          ),
          const SizedBox(height: 14),
          SurfaceCard(
            child: Column(
              children: [
                _InfoRow(label: 'Words', value: '412'),
                const SizedBox(height: 12),
                _InfoRow(label: 'Concept level', value: 'Medium'),
                const SizedBox(height: 12),
                _InfoRow(label: 'Estimated time', value: '18 min'),
                const Divider(height: 26),
                _InfoRow(label: 'Study', value: '12 min'),
                const SizedBox(height: 12),
                _InfoRow(label: 'Practice', value: '6 min'),
              ],
            ),
          ),
          const SizedBox(height: 18),
          PrimaryButton(
            label: 'Start session',
            icon: Icons.arrow_forward_rounded,
            onPressed: () => context.go('/reading'),
          ),
        ],
      ],
    );
  }
}

class _InfoRow extends StatelessWidget {
  const _InfoRow({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(label, style: Theme.of(context).textTheme.bodySmall),
        Text(value, style: Theme.of(context).textTheme.titleMedium),
      ],
    );
  }
}
