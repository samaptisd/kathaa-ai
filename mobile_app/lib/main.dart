import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:kathaa_ai/core/router.dart';
import 'package:kathaa_ai/core/theme.dart';

void main() {
  runApp(ProviderScope(child: KathaaApp()));
}

class KathaaApp extends StatelessWidget {
  KathaaApp({super.key, GoRouter? router}) : router = router ?? appRouter;

  final GoRouter router;

  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(
      title: 'Kathaa AI',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light,
      routerConfig: router,
    );
  }
}
