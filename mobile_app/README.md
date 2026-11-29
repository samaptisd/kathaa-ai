# Kathaa AI mobile app

Every Child's Personal AI Tutor — Flutter client for the Kathaa AI classroom.

The app is an offline, interactive prototype of the learner and tutor journeys. It shares the product direction with the Django web app in [`..`](../README.md), but currently keeps all state in memory with Riverpod. Backend APIs, OCR, speech recognition, payments, and notifications are not connected yet.

## Prototype status

- Four-tab shell: Home, Study, Courses, and Me
- Learner flow: chapter upload simulation, read aloud, pronunciation coach, quick check, and results
- Home progress: continue session, revision, mistake words, and mastery progress
- Account: demo sign-in, sign-up with validation, and logout
- Marketplace: course browsing and purchase/unlock state
- Tutor studio: course editor, struggle analytics, and publishing
- Sample content in `lib/data/mock_data.dart`
- Design references in `docs/design/pages/` and [`../design.pdf`](../design.pdf)

State resets when the app restarts. No credentials or learner data are persisted.

## Requirements

- Flutter 3.41+ with Dart 3.11.5
- Android SDK and Java 17 for Android builds
- macOS with Xcode for iOS builds

## Run locally

```bash
cd mobile_app
flutter pub get
flutter run
```

## Verify

```bash
flutter analyze
flutter test
```

Widget tests in `test/widget_test.dart` cover navigation, quick-check progression, sign-in resume, sign-up validation, and personalized account state.

## Build

```bash
flutter build apk --release
flutter build appbundle --release
flutter build ios --release
flutter build web
```

iOS builds require macOS and Xcode. Web builds are supported by the `web/` runner.

## Project structure

- `lib/main.dart`: app entry point
- `lib/core/router.dart`: `go_router` routes
- `lib/core/theme.dart`: Material 3 theme and color tokens
- `lib/state/app_state.dart`: Riverpod app state
- `lib/data/mock_data.dart`: demo chapters, sessions, courses, and words
- `lib/features/`: learner, tutor, and account screens
- `android/`, `ios/`, `web/`: platform runners
- `test/`: widget tests
- `docs/design/pages/`: exported design screens

## Backend integration

The Django API is documented at `/api/v1/docs/` and exposed under `/api/v1/` by the web app. To connect this client, replace mock data and in-memory state with API calls and persisted secure storage. HTTP, storage, audio, camera, document scanning, notifications, and payment dependencies are already declared in `pubspec.yaml`.

## Resources

- [Learn Flutter](https://docs.flutter.dev/get-started/learn-flutter)
- [Write your first Flutter app](https://docs.flutter.dev/get-started/codelab)
- [Flutter documentation](https://docs.flutter.dev/)
