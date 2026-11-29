import 'dart:math' as math;

import 'package:flutter/material.dart';

class AiPulseBackground extends StatefulWidget {
  const AiPulseBackground({super.key});

  @override
  State<AiPulseBackground> createState() => _AiPulseBackgroundState();
}

class _AiPulseBackgroundState extends State<AiPulseBackground>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 4),
    )..repeat();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return RepaintBoundary(
      child: AnimatedBuilder(
        animation: _controller,
        builder: (context, _) => CustomPaint(
          painter: _AiPulsePainter(_controller.value),
          child: const SizedBox.expand(),
        ),
      ),
    );
  }
}

class _AiPulsePainter extends CustomPainter {
  const _AiPulsePainter(this.progress);

  final double progress;

  @override
  void paint(Canvas canvas, Size size) {
    if (size.width < 8 || size.height < 8) {
      return;
    }
    for (int i = 0; i < 3; i++) {
      final double phase = (progress + i / 3) % 1;
      final double radius = 90 + phase * 170;
      final Offset center = Offset(
        size.width * (i == 1 ? 0.88 : 0.12),
        size.height * (0.18 + i * 0.13),
      );
      final double alpha = 0.08 * (1 - phase);
      canvas.drawCircle(
        center,
        radius,
        Paint()..color = const Color(0xFF5046E5).withValues(alpha: alpha),
      );
      canvas.drawCircle(
        center,
        radius * 0.6,
        Paint()..color = const Color(0xFF5046E5).withValues(alpha: alpha),
      );
    }

    final Paint wave = Paint()
      ..color = const Color(0x335046E5)
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 6;
    const int bars = 18;
    for (int i = 0; i < bars; i++) {
      final double x = 24 + (i * (size.width - 48) / (bars - 1));
      final double amplitude = 10 +
          28 *
              (0.5 +
                  0.5 *
                      math.sin(progress * math.pi * 4 + i * 0.55));
      final double baseline = size.height - 44;
      canvas.drawLine(
        Offset(x, baseline - amplitude / 2),
        Offset(x, baseline + amplitude / 2),
        wave,
      );
    }
  }

  @override
  bool shouldRepaint(covariant _AiPulsePainter oldDelegate) =>
      oldDelegate.progress != progress;
}
