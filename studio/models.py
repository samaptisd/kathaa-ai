from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from accounts.models import User
from chapters.models import Chapter
from marketplace.models import Purchase


class WordStruggleStat(models.Model):
    class Colour(models.TextChoices):
        GREEN = "green", "smooth · under 40%"
        AMBER = "amber", "shaky · 40-70%"
        RED = "red", "struggling · over 70%"

    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="struggle_stats")
    word = models.CharField(max_length=120, db_index=True)
    enrolled_count = models.PositiveIntegerField(default=0)
    slip_count = models.PositiveIntegerField(default=0)
    slip_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    colour = models.CharField(max_length=8, choices=Colour.choices, default=Colour.GREEN)
    intervention_assigned = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-slip_rate", "word"]
        constraints = [models.UniqueConstraint(fields=["chapter", "word"], name="unique_word_stat")]

    def __str__(self):
        return f"{self.word} {self.slip_rate}%"


class PayoutMethod(models.Model):
    tutor = models.OneToOneField(User, on_delete=models.CASCADE, related_name="payout_method")
    upi_id = models.CharField(max_length=120, blank=True)
    bank_name = models.CharField(max_length=120, blank=True)
    account_last4 = models.CharField(max_length=4, blank=True)
    is_default = models.BooleanField(default=True)

    def __str__(self):
        return self.upi_id or self.bank_name or "Payout method"


class Payout(models.Model):
    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"

    tutor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="payouts")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.REQUESTED)
    method = models.CharField(max_length=120, blank=True)
    reference = models.CharField(max_length=120, blank=True)
    requested_at = models.DateTimeField(default=timezone.now)
    paid_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.tutor.username}: {self.amount}"


class TutorNotification(models.Model):
    tutor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tutor_notifications")
    title = models.CharField(max_length=180)
    message = models.TextField()
    language = models.CharField(max_length=2, choices=User.Language.choices, default=User.Language.BN)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


def earnings_for_tutor(tutor):
    paid = Purchase.objects.filter(course__tutor=tutor, status="paid")
    gross = sum((purchase.amount for purchase in paid), Decimal("0.00"))
    tutor_share = sum((purchase.tutor_share for purchase in paid), Decimal("0.00"))
    platform_share = sum((purchase.platform_share for purchase in paid), Decimal("0.00"))
    payout_total = sum((payout.amount for payout in Payout.objects.filter(tutor=tutor, status="paid")), Decimal("0.00"))
    return {
        "sales_count": paid.count(),
        "gross": gross,
        "tutor_share": tutor_share,
        "platform_share": platform_share,
        "paid_out": payout_total,
        "recent_sales": paid.order_by("-created_at")[:20],
        "royalty_rate": Decimal(settings.TUTOR_ROYALTY_RATE) * 100,
    }
