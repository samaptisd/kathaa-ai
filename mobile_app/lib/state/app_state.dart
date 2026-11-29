import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:kathaa_ai/data/mock_data.dart';

class AppState {
  const AppState({
    this.signedIn = true,
    this.learnerName = MockData.learnerName,
    this.className = MockData.className,
    this.languages = MockData.languages,
    this.email = '',
    this.readsCompleted = 2,
    this.readsTotal = 3,
    this.chaptersPassed = 1,
    this.chaptersTotal = 4,
    this.masteryPercent = 65,
    this.quizCorrect = 8,
    this.quizTotal = 10,
    this.selectedVoice = 'Bengali',
    this.homeworkSaved = false,
    this.homeworkSnapped = false,
    this.purchasedCourses = const {'Class 5 English Reading'},
    this.publishedCourses = const {},
    this.loggedMistakes = const {},
    this.earnings = 4470,
    this.students = 30,
  });

  final bool signedIn;
  final String learnerName;
  final String className;
  final String languages;
  final String email;
  final int readsCompleted;
  final int readsTotal;
  final int chaptersPassed;
  final int chaptersTotal;
  final int masteryPercent;
  final int quizCorrect;
  final int quizTotal;
  final String selectedVoice;
  final bool homeworkSaved;
  final bool homeworkSnapped;
  final Set<String> purchasedCourses;
  final Set<String> publishedCourses;
  final Set<String> loggedMistakes;
  final int earnings;
  final int students;

  int get purchasedCount => purchasedCourses.length;
  bool isPurchased(String title) => purchasedCourses.contains(title);
  bool isPublished(String title) => publishedCourses.contains(title);

  AppState copyWith({
    bool? signedIn,
    String? learnerName,
    String? className,
    String? languages,
    String? email,
    int? readsCompleted,
    int? readsTotal,
    int? chaptersPassed,
    int? chaptersTotal,
    int? masteryPercent,
    int? quizCorrect,
    int? quizTotal,
    String? selectedVoice,
    bool? homeworkSaved,
    bool? homeworkSnapped,
    Set<String>? purchasedCourses,
    Set<String>? publishedCourses,
    Set<String>? loggedMistakes,
    int? earnings,
    int? students,
  }) {
    return AppState(
      signedIn: signedIn ?? this.signedIn,
      learnerName: learnerName ?? this.learnerName,
      className: className ?? this.className,
      languages: languages ?? this.languages,
      email: email ?? this.email,
      readsCompleted: readsCompleted ?? this.readsCompleted,
      readsTotal: readsTotal ?? this.readsTotal,
      chaptersPassed: chaptersPassed ?? this.chaptersPassed,
      chaptersTotal: chaptersTotal ?? this.chaptersTotal,
      masteryPercent: masteryPercent ?? this.masteryPercent,
      quizCorrect: quizCorrect ?? this.quizCorrect,
      quizTotal: quizTotal ?? this.quizTotal,
      selectedVoice: selectedVoice ?? this.selectedVoice,
      homeworkSaved: homeworkSaved ?? this.homeworkSaved,
      homeworkSnapped: homeworkSnapped ?? this.homeworkSnapped,
      purchasedCourses: purchasedCourses ?? this.purchasedCourses,
      publishedCourses: publishedCourses ?? this.publishedCourses,
      loggedMistakes: loggedMistakes ?? this.loggedMistakes,
      earnings: earnings ?? this.earnings,
      students: students ?? this.students,
    );
  }
}

class AppNotifier extends Notifier<AppState> {
  @override
  AppState build() => const AppState();

  void logout() => state = state.copyWith(signedIn: false);

  void login() => state = state.copyWith(signedIn: true);

  void createAccount({
    required String name,
    required String className,
    required String languages,
    required String email,
  }) {
    state = AppState(
      learnerName: name,
      className: className,
      languages: languages,
      email: email,
    );
  }

  void completeRead() {
    if (state.readsCompleted >= state.readsTotal) {
      return;
    }
    state = state.copyWith(readsCompleted: state.readsCompleted + 1);
  }

  void selectVoice(String voice) => state = state.copyWith(selectedVoice: voice);

  void snapHomework() => state = state.copyWith(homeworkSnapped: true);

  void saveHomework() => state = state.copyWith(homeworkSaved: true);

  void recordQuizResult(int correct, int total) {
    state = state.copyWith(quizCorrect: correct, quizTotal: total);
  }

  void purchase(String title) {
    if (state.isPurchased(title)) {
      return;
    }
    state = state.copyWith(
      purchasedCourses: {...state.purchasedCourses, title},
    );
  }

  void publishCourse(String title) {
    if (state.isPublished(title)) {
      return;
    }
    state = state.copyWith(
      publishedCourses: {...state.publishedCourses, title},
      earnings: state.earnings + 149,
      students: state.students + 1,
    );
  }

  void addMistake(String word) {
    if (!MockData.mistakeWords.contains(word) ||
        state.loggedMistakes.contains(word)) {
      return;
    }
    state = state.copyWith(
      loggedMistakes: {...state.loggedMistakes, word},
    );
  }
}

final appProvider = NotifierProvider<AppNotifier, AppState>(AppNotifier.new);
