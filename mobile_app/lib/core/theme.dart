import 'package:flutter/material.dart';

abstract final class AppColors {
  static const background = Color(0xFFF9F8F4);
  static const card = Colors.white;
  static const ink = Color(0xFF1F2233);
  static const muted = Color(0xFF777B8F);
  static const indigo = Color(0xFF5046E5);
  static const periwinkle = Color(0xFFEEF2FE);
  static const mint = Color(0xFFD0FAE4);
  static const mintInk = Color(0xFF18794E);
  static const softRed = Color(0xFFFEE2E1);
  static const redInk = Color(0xFFB42318);
  static const softYellow = Color(0xFFFEF3C6);
  static const reading = Color(0xFFFFFDF6);
  static const border = Color(0xFFE8E7F1);
}

class AppTheme {
  const AppTheme._();

  static ThemeData get light {
    final TextTheme text = Typography.material2021().black.copyWith(
      headlineLarge: const TextStyle(
        fontSize: 30,
        fontWeight: FontWeight.w700,
        letterSpacing: -0.6,
        color: AppColors.ink,
      ),
      headlineMedium: const TextStyle(
        fontSize: 24,
        fontWeight: FontWeight.w700,
        letterSpacing: -0.4,
        color: AppColors.ink,
      ),
      titleLarge: const TextStyle(
        fontSize: 20,
        fontWeight: FontWeight.w700,
        color: AppColors.ink,
      ),
      titleMedium: const TextStyle(
        fontSize: 16,
        fontWeight: FontWeight.w600,
        color: AppColors.ink,
      ),
      bodyLarge: const TextStyle(fontSize: 16, color: AppColors.ink),
      bodyMedium: const TextStyle(fontSize: 14, color: AppColors.ink),
      bodySmall: const TextStyle(fontSize: 12, color: AppColors.muted),
    );

    return ThemeData(
      useMaterial3: true,
      scaffoldBackgroundColor: AppColors.background,
      colorScheme: ColorScheme.fromSeed(
        seedColor: AppColors.indigo,
        primary: AppColors.indigo,
        surface: AppColors.card,
        error: AppColors.redInk,
      ),
      textTheme: text,
      cardTheme: CardThemeData(
        color: AppColors.card,
        elevation: 0,
        surfaceTintColor: Colors.transparent,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      ),
      iconTheme: const IconThemeData(color: AppColors.indigo),
      dividerTheme: const DividerThemeData(color: AppColors.border),
    );
  }
}
