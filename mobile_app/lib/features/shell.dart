import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/theme.dart';
import 'package:kathaa_ai/features/profile/login_screen.dart';
import 'package:kathaa_ai/state/app_state.dart';

class AppShell extends ConsumerWidget {
  const AppShell({required this.child, super.key});

  final Widget child;

  static const List<String> _tabs = ['/home', '/study', '/courses', '/me'];

  static int _indexFor(String path) {
    if (path.startsWith('/courses') || path.startsWith('/studio')) {
      return 2;
    }
    if (path.startsWith('/study')) {
      return 1;
    }
    if (path.startsWith('/me')) {
      return 3;
    }
    return 0;
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final bool signedIn = ref.watch(appProvider).signedIn;
    if (!signedIn) {
      return const LoginScreen();
    }
    final String path = GoRouter.of(context).state.uri.path;

    return Scaffold(
      body: child,
      bottomNavigationBar: NavigationBar(
        selectedIndex: _indexFor(path),
        onDestinationSelected: (index) => context.go(_tabs[index]),
        backgroundColor: Colors.white,
        surfaceTintColor: Colors.transparent,
        indicatorColor: AppColors.periwinkle,
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home_rounded),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.menu_book_outlined),
            selectedIcon: Icon(Icons.menu_book_rounded),
            label: 'Study',
          ),
          NavigationDestination(
            icon: Icon(Icons.school_outlined),
            selectedIcon: Icon(Icons.school_rounded),
            label: 'Courses',
          ),
          NavigationDestination(
            icon: Icon(Icons.person_outline_rounded),
            selectedIcon: Icon(Icons.person_rounded),
            label: 'Me',
          ),
        ],
      ),
    );
  }
}
