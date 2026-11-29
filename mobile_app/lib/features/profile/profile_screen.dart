import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/core/widgets.dart';
import 'package:kathaa_ai/data/mock_data.dart';
import 'package:kathaa_ai/state/app_state.dart';

class ProfileScreen extends ConsumerStatefulWidget {
  const ProfileScreen({super.key});

  @override
  ConsumerState<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends ConsumerState<ProfileScreen> {
  bool _notifications = true;

  @override
  Widget build(BuildContext context) {
    final AppState state = ref.watch(appProvider);

    return ScreenScaffold(
      title: 'Me',
      subtitle: 'Your profile and preferences',
      showBack: false,
      children: [
        SurfaceCard(
          child: Column(
            children: [
              CircleAvatar(
                radius: 34,
                backgroundColor: AppColors.indigo,
                child: Text(
                  state.learnerName.isEmpty
                      ? '?'
                      : state.learnerName.substring(0, 1).toUpperCase(),
                  style: const TextStyle(
                    fontSize: 30,
                    fontWeight: FontWeight.w700,
                    color: Colors.white,
                  ),
                ),
              ),
              const SizedBox(height: 12),
              Text(state.learnerName,
                  style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 4),
              Text(
                '${state.className} · ${state.languages}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
              if (state.email.isNotEmpty) ...[
                const SizedBox(height: 4),
                Text(state.email, style: Theme.of(context).textTheme.bodySmall),
              ],
            ],
          ),
        ),
        const SizedBox(height: 14),
        Row(
          children: [
            Expanded(
              child: SurfaceCard(
                child: Column(
                  children: [
                    Text('${state.chaptersPassed}/${state.chaptersTotal}',
                        style: Theme.of(context).textTheme.titleLarge),
                    const SizedBox(height: 4),
                    Text('Chapters passed',
                        style: Theme.of(context).textTheme.bodySmall),
                  ],
                ),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: SurfaceCard(
                child: Column(
                  children: [
                    Text('${state.masteryPercent}%',
                        style: Theme.of(context).textTheme.titleLarge),
                    const SizedBox(height: 4),
                    Text('Mastery', style: Theme.of(context).textTheme.bodySmall),
                  ],
                ),
              ),
            ),
          ],
        ),
        const SizedBox(height: 18),
        const SectionLabel('PREFERENCES'),
        const SizedBox(height: 8),
        SurfaceCard(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
          child: Column(
            children: [
              _SettingRow(
                icon: Icons.record_voice_over_rounded,
                label: 'Voice language',
                value: state.selectedVoice,
                onTap: () {
                  final int current =
                      MockData.voices.indexOf(state.selectedVoice);
                  final String next = MockData.voices[
                      (current + 1) % MockData.voices.length];
                  ref.read(appProvider.notifier).selectVoice(next);
                },
              ),
              const Divider(height: 1),
              SwitchListTile(
                secondary: const Icon(Icons.notifications_none_rounded,
                    color: AppColors.indigo),
                title: Text('Homework reminders',
                    style: Theme.of(context).textTheme.bodyLarge),
                value: _notifications,
                onChanged: (value) => setState(() => _notifications = value),
              ),
              const Divider(height: 1),
              _SettingRow(
                icon: Icons.download_done_rounded,
                label: 'Downloaded chapters',
                value: '2',
                onTap: () => ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('Chapters available offline')),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 22),
        Center(
          child: SoftButton(
            label: 'Create another account',
            icon: Icons.person_add_alt_rounded,
            onPressed: () => context.go('/account/new'),
          ),
        ),
        const SizedBox(height: 12),
        Center(
          child: SoftButton(
            label: 'Log out',
            icon: Icons.logout_rounded,
            foreground: AppColors.redInk,
            onPressed: () async {
              final bool? confirm = await showDialog<bool>(
                context: context,
                builder: (dialogContext) => AlertDialog(
                  title: const Text('Log out?'),
                  content: const Text(
                    'You will need to continue as Riya to resume.',
                  ),
                  actions: [
                    TextButton(
                      onPressed: () => Navigator.of(dialogContext).pop(false),
                      child: const Text('Cancel'),
                    ),
                    FilledButton(
                      onPressed: () => Navigator.of(dialogContext).pop(true),
                      child: const Text('Log out'),
                    ),
                  ],
                ),
              );
              if (!mounted || confirm != true) {
                return;
              }
              ref.read(appProvider.notifier).logout();
            },
          ),
        ),
        const SizedBox(height: 18),
        Text(
          'Kathaa AI · offline prototype',
          textAlign: TextAlign.center,
          style: Theme.of(context).textTheme.bodySmall,
        ),
      ],
    );
  }
}

class _SettingRow extends StatelessWidget {
  const _SettingRow({
    required this.icon,
    required this.label,
    required this.value,
    required this.onTap,
  });

  final IconData icon;
  final String label;
  final String value;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return ListTile(
      leading: Icon(icon, color: AppColors.indigo),
      title: Text(label, style: Theme.of(context).textTheme.bodyLarge),
      trailing: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(value, style: Theme.of(context).textTheme.bodySmall),
          const SizedBox(width: 4),
          const Icon(Icons.chevron_right_rounded, color: AppColors.muted),
        ],
      ),
      onTap: onTap,
    );
  }
}
