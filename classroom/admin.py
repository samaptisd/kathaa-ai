from django.contrib import admin

from .models import (
    ChapterTest,
    FinalExam,
    Homework,
    HomeworkSubmission,
    QuizAnswer,
    QuizQuestion,
    ReadingAttempt,
    RecallProgress,
    Score,
    Session,
    StateTransition,
    WordEvent,
)

admin.site.register(Session)
admin.site.register(StateTransition)
admin.site.register(ReadingAttempt)
admin.site.register(WordEvent)
admin.site.register(QuizQuestion)
admin.site.register(QuizAnswer)
admin.site.register(Score)
admin.site.register(Homework)
admin.site.register(HomeworkSubmission)
admin.site.register(ChapterTest)
admin.site.register(FinalExam)
admin.site.register(RecallProgress)
