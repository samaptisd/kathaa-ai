from django.conf import settings
from django.db import models
from django.utils import timezone

from accounts.models import User
from chapters.models import Chapter


class MistakeLedger(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "To practise"
        PRACTICING = "practicing", "Practising"
        IMPROVING = "improving", "Improving"
        FIXED = "fixed", "Fixed"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="mistakes")
    word = models.CharField(max_length=120, db_index=True)
    chapter = models.ForeignKey(Chapter, null=True, blank=True, on_delete=models.SET_NULL, related_name="mistakes")
    slip_count = models.PositiveIntegerField(default=0)
    first_seen = models.DateTimeField(default=timezone.now)
    last_seen = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN, db_index=True)
    extra_drill_assigned = models.BooleanField(default=False)

    class Meta:
        ordering = ["-slip_count", "-last_seen"]
        constraints = [models.UniqueConstraint(fields=["user", "word", "chapter"], name="unique_ledger_word")]

    def __str__(self):
        return f"{self.word}: {self.slip_count} slips"


class RevisionTask(models.Model):
    class Kind(models.TextChoices):
        DAY2 = "day2", "Day 2 · micro-quiz"
        DAY7 = "day7", "Day 7 · syllable drill"
        DAY30 = "day30", "Day 30 · mastery test"
        EXAM1 = "exam1", "Exam · Day 1"
        EXAM4 = "exam4", "Exam · Day 4"
        EXAM7 = "exam7", "Exam · Day 7"

    class Bucket(models.TextChoices):
        D2 = "2", "2"
        D7 = "7", "7"
        D30 = "30", "30"
        EXAM = "exam", "exam"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="revision_tasks")
    chapter = models.ForeignKey(Chapter, null=True, blank=True, on_delete=models.SET_NULL, related_name="revision_tasks")
    session_id = models.PositiveBigIntegerField(null=True, blank=True, db_index=True)
    kind = models.CharField(max_length=8, choices=Kind.choices, db_index=True)
    bucket = models.CharField(max_length=4, choices=Bucket.choices, default=Bucket.D2)
    due_offset = models.PositiveSmallIntegerField(default=2)
    due_day_index = models.PositiveIntegerField(default=2, db_index=True)
    due_on = models.DateField(default=timezone.now)
    items = models.JSONField(default=list, blank=True)
    reason = models.CharField(max_length=180, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["due_day_index", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "chapter", "session_id", "kind"],
                name="unique_revision_task_per_session",
            )
        ]

    def __str__(self):
        return f"{self.get_kind_display()} for {self.chapter}"

    @property
    def is_due(self):
        if getattr(settings, "DEMO_MODE", True):
            return not self.completed_at and self.due_day_index <= 0
        return not self.completed_at and self.due_on <= timezone.now().date()
