import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/features/check/quick_check_screen.dart';
import 'package:kathaa_ai/features/chapter/chapter_upload_screen.dart';
import 'package:kathaa_ai/features/coach/pronunciation_screen.dart';
import 'package:kathaa_ai/features/courses/courses_screen.dart';
import 'package:kathaa_ai/features/home/home_screen.dart';
import 'package:kathaa_ai/features/profile/login_screen.dart';
import 'package:kathaa_ai/features/profile/profile_screen.dart';
import 'package:kathaa_ai/features/reading/reading_screen.dart';
import 'package:kathaa_ai/features/results/results_screen.dart';
import 'package:kathaa_ai/features/shell.dart';
import 'package:kathaa_ai/features/study/study_screen.dart';
import 'package:kathaa_ai/features/studio/studio_screen.dart';

GoRouter createRouter() => GoRouter(
  initialLocation: '/home',
  routes: [
    GoRoute(
      path: '/',
      redirect: (_, _) => '/home',
    ),
    GoRoute(
      path: '/account/new',
      builder: (_, _) => const LoginScreen(initialSignUp: true),
    ),
    ShellRoute(
      builder: (context, _, child) => AppShell(child: child),
      routes: [
        GoRoute(path: '/home', builder: (_, _) => const HomeScreen()),
        GoRoute(path: '/study', builder: (_, _) => const StudyScreen()),
        GoRoute(path: '/courses', builder: (_, _) => const CoursesScreen()),
        GoRoute(path: '/me', builder: (_, _) => const ProfileScreen()),
        GoRoute(
          path: '/chapter/new',
          builder: (_, _) => const ChapterUploadScreen(),
        ),
        GoRoute(path: '/reading', builder: (_, _) => const ReadingScreen()),
        GoRoute(path: '/coach', builder: (_, _) => const PronunciationScreen()),
        GoRoute(
          path: '/quick-check',
          builder: (_, _) => const QuickCheckScreen(),
        ),
        GoRoute(path: '/results', builder: (_, _) => const ResultsScreen()),
        GoRoute(path: '/studio', builder: (_, _) => const StudioScreen()),
      ],
    ),
  ],
);

final GoRouter appRouter = createRouter();
