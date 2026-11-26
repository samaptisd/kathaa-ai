from django.conf import settings
from django.db import models

from accounts.models import User


class Chapter(models.Model):
    class Source(models.TextChoices):
        OWN_UPLOAD = "own_upload", "My upload"
        COURSE = "course", "Tutor course"

    class Status(models.TextChoices):
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        PUBLISHED = "published", "Published"

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="chapters")
    source = models.CharField(max_length=16, choices=Source.choices, default=Source.OWN_UPLOAD, db_index=True)
    source_reference = models.CharField(max_length=64, blank=True, db_index=True)
    title = models.CharField(max_length=220)
    language = models.CharField(max_length=2, choices=User.Language.choices, default=User.Language.EN)
    subject = models.CharField(max_length=80, default="Science")
    class_level = models.PositiveSmallIntegerField(default=5)
    page_files = models.JSONField(default=list, blank=True)
    extracted_text = models.TextField(blank=True)
    structure_json = models.JSONField(default=dict, blank=True)
    word_count = models.PositiveIntegerField(default=0)
    est_minutes = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.READY, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["owner", "source"])]

    def __str__(self):
        return self.title


class ChapterWord(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="words")
    index = models.PositiveIntegerField()
    text = models.CharField(max_length=120)
    syllables = models.CharField(max_length=180, blank=True)
    start_char = models.PositiveIntegerField(default=0)
    end_char = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["chapter_id", "index"]
        constraints = [models.UniqueConstraint(fields=["chapter", "index"], name="unique_word_index_per_chapter")]

    def __str__(self):
        return f"{self.chapter.title}: {self.text}"

    @property
    def display(self):
        return self.syllables if settings.DEMO_MODE and self.syllables else self.text
