from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from accounts.models import User
from chapters.models import Chapter


class Course(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    tutor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="courses")
    title = models.CharField(max_length=220)
    description = models.TextField(blank=True)
    class_level = models.PositiveSmallIntegerField(default=5)
    subject = models.CharField(max_length=80, default="Science")
    languages = models.JSONField(default=list, blank=True)
    price_per_chapter = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("149.00"))
    full_course_price = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("999.00"))
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT, db_index=True)
    cover_image = models.ImageField(upload_to="course-covers/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class CourseChapter(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="chapters")
    index = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=220)
    chapter = models.ForeignKey(Chapter, null=True, blank=True, on_delete=models.SET_NULL, related_name="course_chapters")
    price = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("149.00"))
    is_preview = models.BooleanField(default=False)
    text = models.TextField(blank=True)

    class Meta:
        ordering = ["course_id", "index"]
        constraints = [models.UniqueConstraint(fields=["course", "index"], name="unique_course_chapter_index")]

    def __str__(self):
        return f"{self.course.title} · {self.index}. {self.title}"


class Purchase(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="purchases")
    course = models.ForeignKey(Course, null=True, blank=True, on_delete=models.SET_NULL, related_name="purchases")
    course_chapter = models.ForeignKey(
        CourseChapter, null=True, blank=True, on_delete=models.SET_NULL, related_name="purchases"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    tutor_share = models.DecimalField(max_digits=10, decimal_places=2)
    platform_share = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True)
    razorpay_order_id = models.CharField(max_length=120, blank=True, db_index=True)
    razorpay_payment_id = models.CharField(max_length=120, blank=True)
    razorpay_signature = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    unlocked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username}: {self.amount}"


class Sponsorship(models.Model):
    class Status(models.TextChoices):
        PLEDGED = "pledged", "Pledged"
        ACTIVE = "active", "Active"

    sponsor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sponsorships")
    course = models.ForeignKey(Course, null=True, blank=True, on_delete=models.SET_NULL, related_name="sponsorships")
    course_chapter = models.ForeignKey(
        CourseChapter, null=True, blank=True, on_delete=models.SET_NULL, related_name="sponsorships"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("149.00"))
    seats = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PLEDGED)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Sponsorship by {self.sponsor.username}"
