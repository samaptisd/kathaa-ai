import 'package:flutter/material.dart';

class QuizQuestion {
  const QuizQuestion({
    required this.prompt,
    required this.hint,
    required this.options,
    required this.correctIndex,
  });

  final String prompt;
  final String hint;
  final List<String> options;
  final int correctIndex;
}

class TutorCourse {
  const TutorCourse({
    required this.title,
    required this.subtitle,
    required this.detail,
    required this.practiceLabel,
    required this.priceLabel,
    required this.actionLabel,
    required this.isNotes,
  });

  final String title;
  final String subtitle;
  final String detail;
  final String practiceLabel;
  final String priceLabel;
  final String actionLabel;
  final bool isNotes;
}

class StudySession {
  const StudySession({
    required this.title,
    required this.detail,
    required this.route,
    required this.icon,
    required this.done,
  });

  final String title;
  final String detail;
  final String route;
  final IconData icon;
  final bool done;
}

class MockData {
  static const String learnerName = 'Riya';
  static const String className = 'Class 5';
  static const String languages = 'Bengali + English';
  static const List<String> classes = [
    'Class 1',
    'Class 2',
    'Class 3',
    'Class 4',
    'Class 5',
    'Class 6',
    'Class 7',
    'Class 8',
  ];
  static const List<String> languageOptions = [
    'Bengali',
    'Hindi',
    'English',
    'Bengali + English',
    'Hindi + English',
  ];
  static const String chapterTitle = 'Ch. 2: Our Environment';
  static const String extractedText =
      'Plants prepare their own food through photosynthesis. '
      'Leaves use sunlight, water and carbon dioxide to make food. '
      'Chlorophyll gives leaves their green colour.';
  static const String readingText = 'Plants prepare their own '
      'food through pho-to-syn-the-sis';
  static const List<String> syllables = ['pho', 'to', 'syn', 'the', 'sis'];
  static const String heardWord = 'foto-sintis';
  static const String coachTip =
      'Good try! Break it into 5 beats and repeat with me.';
  static const List<String> voices = ['Bengali', 'Hindi', 'English'];
  static const List<String> mistakeWords = ['photosynthesis', 'chlorophyll'];
  static const List<String> homework = [
    'Spell and use “chlorophyll”',
    'Explain photosynthesis in 2 lines',
    'Name 2 things plants need',
  ];
  static const List<String> struggleTopics = [
    'photosynthesis',
    'chlorophyll',
  ];
  static const List<int> strugglePercentages = [78, 64];
  static const String missedConcept = 'role of chlorophyll';

  static const List<QuizQuestion> questions = [
    QuizQuestion(
      prompt: 'What do plants use to make their food?',
      hint: 'Think about what a plant gets from the soil.',
      options: ['Sunlight, water and air', 'Only soil', 'Moonlight'],
      correctIndex: 0,
    ),
    QuizQuestion(
      prompt: 'Why do plants need sunlight?',
      hint: 'Like a solar-powered tiffin box: sunlight cooks the food.',
      options: ['To make their food', 'To stay warm', 'To grow taller'],
      correctIndex: 0,
    ),
    QuizQuestion(
      prompt: 'Which part of the plant makes food?',
      hint: 'It is usually green and flat.',
      options: ['Root', 'Leaf', 'Flower'],
      correctIndex: 1,
    ),
    QuizQuestion(
      prompt: 'What gives leaves their green colour?',
      hint: 'It also helps capture sunlight.',
      options: ['Chlorophyll', 'Water', 'Sugar'],
      correctIndex: 0,
    ),
  ];

  static const List<TutorCourse> courses = [
    TutorCourse(
      title: 'Class 5 Science',
      subtitle: 'by Tutor · Kolkata · 8 chapters',
      detail: 'Notes, Practice sheets, Mentoring',
      practiceLabel: 'AI practice: FREE',
      priceLabel: 'Notes ₹149',
      actionLabel: 'Unlock tutor notes',
      isNotes: true,
    ),
    TutorCourse(
      title: 'Class 5 English Reading',
      subtitle: 'by Tutor · Howrah · 6 chapters',
      detail: 'Reading notes, Word games, Audio',
      practiceLabel: 'AI practice: FREE',
      priceLabel: 'Course ₹149',
      actionLabel: 'Unlock course',
      isNotes: false,
    ),
  ];

  static const List<StudySession> sessions = [
    StudySession(
      title: 'Read aloud',
      detail: 'Ch. 2 · Pass 2 of 3',
      route: '/reading',
      icon: Icons.mic_rounded,
      done: false,
    ),
    StudySession(
      title: 'AI pronunciation coach',
      detail: 'Fix photosynthesis',
      route: '/coach',
      icon: Icons.autorenew_rounded,
      done: false,
    ),
    StudySession(
      title: 'Quick check',
      detail: '4 questions · 3 min',
      route: '/quick-check',
      icon: Icons.quiz_rounded,
      done: false,
    ),
    StudySession(
      title: 'Day-2 revision',
      detail: 'Mistake words · 3 min',
      route: '/results',
      icon: Icons.history_rounded,
      done: true,
    ),
  ];
}
