import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


def generate_invite_token():
    return uuid.uuid4().hex


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        TUTOR = "tutor", "Tutor"
        SPONSOR = "sponsor", "School / NGO"
        ADMIN = "admin", "Admin"

    class Language(models.TextChoices):
        EN = "en", "English"
        BN = "bn", "বাংলা"
        HI = "hi", "हिन्दी"

    role = models.CharField(max_length=16, choices=Role.choices, default=Role.STUDENT, db_index=True)
    language = models.CharField(max_length=2, choices=Language.choices, default=Language.EN)
    class_level = models.PositiveSmallIntegerField(null=True, blank=True)
    phone = models.CharField(max_length=32, unique=True, null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["role", "created_at"])]

    @property
    def display_name(self):
        return self.get_full_name() or self.first_name or self.username

    def is_student(self):
        return self.role == self.Role.STUDENT or self.is_staff

    def is_tutor(self):
        return self.role == self.Role.TUTOR or self.is_staff


class TutorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="tutor_profile")
    bio = models.TextField(blank=True)
    subjects = models.JSONField(default=list, blank=True)
    languages = models.JSONField(default=list, blank=True)
    location = models.CharField(max_length=120, blank=True)
    upi_id = models.CharField(max_length=120, blank=True)
    verified = models.BooleanField(default=False)

    def __str__(self):
        return f"Tutor {self.user.get_full_name() or self.user.username}"


class SponsorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="sponsor_profile")
    organization = models.CharField(max_length=180)
    sponsor_type = models.CharField(max_length=40, default="school")
    contact_email = models.EmailField(blank=True)

    def __str__(self):
        return self.organization


class UserSettings(models.Model):
    class Theme(models.TextChoices):
        BLACK = "black", "Black"
        LIGHT = "light", "Light"

    class TextSize(models.IntegerChoices):
        SMALL = 24, "Small"
        MEDIUM = 30, "Medium"
        LARGE = 36, "Large"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="kathaa_settings")
    theme = models.CharField(max_length=8, choices=Theme.choices, default=Theme.BLACK)
    voice_language = models.CharField(max_length=2, choices=User.Language.choices, default=User.Language.EN)
    ui_language = models.CharField(max_length=2, choices=User.Language.choices, default=User.Language.EN)
    dyslexia_font = models.BooleanField(default=False)
    cream_tint = models.BooleanField(default=True)
    syllables = models.BooleanField(default=True)
    karaoke = models.BooleanField(default=True)
    text_size = models.PositiveSmallIntegerField(choices=TextSize.choices, default=TextSize.MEDIUM)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Settings for {self.user.username}"


class SharingInvite(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sharing_invites")
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    token = models.CharField(max_length=64, unique=True, default=generate_invite_token)
    accepted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.email and not self.phone:
            raise ValueError("An email or phone number is required")
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"Invite from {self.owner.username}"
