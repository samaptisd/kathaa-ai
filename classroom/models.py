from django.db import models
from django.utils import timezone

from accounts.models import User
from chapters.models import Chapter


class State(models.TextChoices):
    UPLOAD = "01_UPLOAD", "01 Upload"
    ANALYZE = "02_ANALYZE", "02 Analyze"
    GREET = "03_GREET", "03 Greet"
    READ = "04_READ", "04 Read"
    CORRECT = "05_CORRECT", "05 Correct"
    EXPLAIN = "06_EXPLAIN", "06 Explain"
    QUIZ = "07_QUIZ", "07 Quiz"
    SCORE = "08_SCORE", "08 Score"
    HW_ASSIGN = "09_HW_ASSIGN", "09 Homework"
    NEXT_REV = "10_NEXT_REV", "10 Day-2"
    HW_CHECK = "11_HW_CHECK", "11 HW check"
    CH_TEST = "12_CH_TEST", "12 Test"
    FINAL_EXAM = "13_FINAL_EXAM", "13 Final exam"


STATE_ROUTES = {
    State.UPLOAD: "upload",
    State.ANALYZE: "upload",
    State.GREET: "upload",
    State.READ: "classroom-read",
    State.CORRECT: "classroom-read",
    State.EXPLAIN: "classroom-explain",
    State.QUIZ: "classroom-quiz",
    State.SCORE: "classroom-quiz",
    State.HW_ASSIGN: "classroom-homework",
    State.NEXT_REV: "revise",
    State.HW_CHECK: "classroom-homework",
    State.CH_TEST: "classroom-test",
    State.FINAL_EXAM: "classroom-test",
}


class Session(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="sessions")
    state = models.CharField(max_length=16, choices=State.choices, default=State.UPLOAD, db_index=True)
    state_data = models.JSONField(default=dict, blank=True)
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)
    demo_day_offset = models.PositiveIntegerField(default=2)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.user.username} · {self.chapter.title} · {self.state}"

    @property
    def state_number(self):
        return int(self.state[:2])

    @property
    def progress_percent(self):
        return min(100, round(self.state_number / 13 * 100))

    @property
    def resume_url(self):
        from django.urls import reverse

        route = STATE_ROUTES.get(self.state, "home")
        if route in {"classroom-read", "classroom-explain", "classroom-quiz", "classroom-homework", "classroom-test"}:
            return reverse(route, kwargs={"session_id": self.id})
        return reverse(route)


class StateTransition(models.Model):
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="transitions")
    from_state = models.CharField(max_length=16, choices=State.choices)
    to_state = models.CharField(max_length=16, choices=State.choices)
    actor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    note = models.CharField(max_length=220, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]


class RecallProgress(models.Model):
    class Phase(models.TextChoices):
        READ = "read", "3× Aloud read"
        BLUR = "blur", "Text auto-blurs"
        EXPLAIN = "explain", "2× Blind voice explain"
        SUMMARY = "summary", "1× Memory summary"
        DONE = "done", "Unlocked"

    session = models.OneToOneField(Session, on_delete=models.CASCADE, related_name="recall_progress")
    read_count = models.PositiveSmallIntegerField(default=0)
    blind_count = models.PositiveSmallIntegerField(default=0)
    summary_passed = models.BooleanField(default=False)
    phase = models.CharField(max_length=10, choices=Phase.choices, default=Phase.READ)
    attempts = models.JSONField(default=list, blank=True)
    unlocked_at = models.DateTimeField(null=True, blank=True)

    @property
    def is_complete(self):
        return self.read_count >= 3 and self.blind_count >= 2 and self.summary_passed

    def record(self, kind, payload=None):
        self.attempts.append({"kind": kind, "payload": payload or {}, "at": str(timezone.now())})
        self.save(update_fields=["attempts"])


class ReadingAttempt(models.Model):
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="reading_attempts")
    words_read = models.PositiveIntegerField(default=0)
    aligned_first_try = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)


class WordEvent(models.Model):
    class Source(models.TextChoices):
        WEBSOCKET = "ws", "WebSocket"
        FORM = "form", "Form"
        MOCK = "mock", "Demo"

    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="word_events")
    word = models.ForeignKey("chapters.ChapterWord", null=True, blank=True, on_delete=models.SET_NULL)
    expected = models.CharField(max_length=120)
    heard = models.CharField(max_length=120, blank=True)
    aligned = models.BooleanField(default=False)
    attempt_no = models.PositiveSmallIntegerField(default=1)
    source = models.CharField(max_length=8, choices=Source.choices, default=Source.WEBSOCKET)
    timestamp = models.DateTimeField(default=timezone.now)
    audio_uri = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["timestamp", "id"]
        indexes = [models.Index(fields=["session", "aligned"])]


class QuizQuestion(models.Model):
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="quiz_questions")
    order = models.PositiveSmallIntegerField(default=1)
    prompt = models.TextField()
    options = models.JSONField(default=list, blank=True)
    correct_index = models.PositiveSmallIntegerField(default=0)
    concept = models.CharField(max_length=180, blank=True)
    spoken = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]


class QuizAnswer(models.Model):
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name="answers")
    answer_index = models.IntegerField(null=True, blank=True)
    answer_text = models.TextField(blank=True)
    is_correct = models.BooleanField(default=False)
    spoken = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)


class Score(models.Model):
    session = models.OneToOneField(Session, on_delete=models.CASCADE, related_name="score")
    concept = models.PositiveSmallIntegerField(default=0)
    vocabulary = models.PositiveSmallIntegerField(default=0)
    own_words = models.PositiveSmallIntegerField(default=0)
    total = models.PositiveSmallIntegerField(default=0)
    missed_concepts = models.JSONField(default=list, blank=True)
    explanation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Homework(models.Model):
    session = models.OneToOneField(Session, on_delete=models.CASCADE, related_name="homework")
    questions = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class HomeworkSubmission(models.Model):
    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name="submissions")
    image = models.ImageField(upload_to="homework/", blank=True, null=True)
    graded_json = models.JSONField(default=dict, blank=True)
    spoken_feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ChapterTest(models.Model):
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="chapter_tests")
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="tests")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="chapter_tests")
    questions = models.JSONField(default=list, blank=True)
    answers = models.JSONField(default=list, blank=True)
    score_percent = models.PositiveSmallIntegerField(default=0)
    passed = models.BooleanField(default=False)
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    @property
    def pass_mark(self):
        return 70


class FinalExam(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="final_exams")
    chapters_passed = models.PositiveIntegerField(default=0)
    unlocked = models.BooleanField(default=False)
    score_percent = models.PositiveSmallIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
