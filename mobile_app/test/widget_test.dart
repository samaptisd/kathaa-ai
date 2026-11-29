import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:kathaa_ai/core/router.dart';
import 'package:kathaa_ai/main.dart';

Widget _buildApp() => ProviderScope(
      child: KathaaApp(router: createRouter()),
    );

Future<void> _settle(WidgetTester tester) async {
  await tester.pump(const Duration(milliseconds: 400));
  await tester.pump();
}

Future<void> _tap(WidgetTester tester, Finder finder) async {
  await tester.ensureVisible(finder);
  await _settle(tester);
  await tester.tap(finder);
  await _settle(tester);
}

void main() {
  testWidgets('home shows greeting and opens chapter upload', (tester) async {
    await tester.pumpWidget(_buildApp());
    await _settle(tester);

    expect(find.text('Namaste, Riya'), findsOneWidget);
    expect(find.text('Resume session'), findsOneWidget);

    await _tap(tester, find.text('+ Upload new chapter'));

    expect(find.text('New chapter'), findsOneWidget);
    expect(find.text('Drop PDF or take photo'), findsOneWidget);
  });

  testWidgets('bottom navigation opens tutor courses', (tester) async {
    await tester.pumpWidget(_buildApp());
    await _settle(tester);

    await _tap(tester, find.text('Courses'));

    expect(find.text('Tutor courses'), findsOneWidget);
    expect(find.text('Unlock tutor notes'), findsOneWidget);
  });

  testWidgets('quick check advances through questions to results', (tester) async {
    await tester.pumpWidget(_buildApp());
    await _settle(tester);

    await _tap(tester, find.text('Study'));
    await _tap(tester, find.text('Quick check'));

    const answers = [
      'Sunlight, water and air',
      'To make their food',
      'Leaf',
      'Chlorophyll',
    ];
    for (int i = 0; i < 4; i++) {
      expect(find.text('Question ${i + 1} of 4'), findsOneWidget);
      await _tap(tester, find.text(answers[i]));
      await _tap(tester, find.text(i == 3 ? 'See results' : 'Next question'));
    }

    expect(find.text('Great work!'), findsOneWidget);
    expect(find.text('Homework (3 questions)'), findsOneWidget);
  });

  testWidgets('profile logs out and login resumes the session', (tester) async {
    await tester.pumpWidget(_buildApp());
    await _settle(tester);

    await tester.ensureVisible(find.text('Me'));
    await tester.tap(find.text('Me'));
    await _settle(tester);

    expect(find.text('Log out'), findsOneWidget);
    await tester.ensureVisible(find.text('Log out'));
    await tester.tap(find.text('Log out'));
    await _settle(tester);

    expect(find.text('Log out?'), findsOneWidget);
    await tester.tap(find.widgetWithText(FilledButton, 'Log out'));
    await _settle(tester);

    expect(find.text('Welcome back'), findsOneWidget);
    await tester.ensureVisible(find.text('Continue as Riya'));
    await tester.tap(find.text('Continue as Riya'));
    await _settle(tester);

    expect(find.text('Namaste, Riya'), findsOneWidget);
  });

  testWidgets('create account personalizes the home screen', (tester) async {
    await tester.pumpWidget(_buildApp());
    await _settle(tester);

    await tester.ensureVisible(find.text('Me'));
    await tester.tap(find.text('Me'));
    await _settle(tester);
    await tester.ensureVisible(find.text('Log out'));
    await tester.tap(find.text('Log out'));
    await _settle(tester);
    await tester.tap(find.widgetWithText(FilledButton, 'Log out'));
    await _settle(tester);

    await tester.ensureVisible(find.text('New here? Create account'));
    await tester.tap(find.text('New here? Create account'));
    await _settle(tester);

    await tester.enterText(find.byType(TextField).at(0), 'Arjun');
    await tester.enterText(find.byType(TextField).at(1), 'arjun@example.com');
    await tester.enterText(find.byType(TextField).at(2), 'secret123');
    await tester.enterText(find.byType(TextField).at(3), 'secret123');
    await _settle(tester);
    await tester.ensureVisible(
      find.widgetWithText(FilledButton, 'Create account'),
    );
    await tester.tap(find.widgetWithText(FilledButton, 'Create account'));
    await _settle(tester);

    expect(find.text('Namaste, Arjun'), findsOneWidget);

    await tester.ensureVisible(find.text('Me'));
    await tester.tap(find.text('Me'));
    await _settle(tester);
    expect(find.text('arjun@example.com'), findsOneWidget);
  });

  testWidgets('home opens sign-up with an editable name field', (tester) async {
    await tester.pumpWidget(_buildApp());
    await _settle(tester);

    await tester.ensureVisible(find.text('Create account'));
    await tester.tap(find.text('Create account'));
    await tester.pump(const Duration(milliseconds: 400));
    await _settle(tester);

    expect(
      find.widgetWithText(FilledButton, 'Create account'),
      findsOneWidget,
    );
    final TextField nameField =
        tester.widget<TextField>(find.byType(TextField).first);
    expect(nameField.controller!.text, isEmpty);

    await tester.enterText(find.byType(TextField).first, 'Meera');
    await _settle(tester);
    expect(
      tester.widget<TextField>(find.byType(TextField).first).controller!.text,
      'Meera',
    );
  });
}
