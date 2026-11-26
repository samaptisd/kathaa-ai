from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Count

from chapters.models import Chapter
from classroom.models import Session, WordEvent
from memory.models import MistakeLedger, RevisionTask

from .models import TutorNotification, WordStruggleStat


def colour_for_rate(rate):
    if rate > Decimal("70"):
        return WordStruggleStat.Colour.RED
    if rate >= Decimal("40"):
        return WordStruggleStat.Colour.AMBER
    return WordStruggleStat.Colour.GREEN


def recompute_heatmap(chapter):
    enrolled = Session.objects.filter(chapter=chapter).values("user_id").distinct().count()
    enrolled = max(enrolled, 1)
    slip_counts = {}
    rows = (
        WordEvent.objects.filter(session__chapter=chapter, aligned=False)
        .values("expected")
        .annotate(slips=Count("id"))
    )
    for row in rows:
        word = row["expected"].strip(".,!?").lower()
        slip_counts[word] = row["slips"]
    stats = []
    for word in chapter.words.all():
        slips = slip_counts.get(word.text.strip(".,!?").lower(), 0)
        rate = (Decimal(slips) * Decimal("100") / Decimal(enrolled)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        stat, _ = WordStruggleStat.objects.update_or_create(
            chapter=chapter,
            word=word.text.strip(".,!?"),
            defaults={
                "enrolled_count": enrolled,
                "slip_count": slips,
                "slip_rate": rate,
                "colour": colour_for_rate(rate),
            },
        )
        stats.append(stat)
    return stats


def assign_interventions(chapter, threshold=70):
    stats = WordStruggleStat.objects.filter(chapter=chapter, slip_rate__gt=Decimal(str(threshold)))
    affected_users = set(
        WordEvent.objects.filter(session__chapter=chapter, aligned=False).values_list("session__user_id", flat=True)
    )
    words = list(stats.values_list("word", flat=True))
    created = 0
    for user_id in affected_users:
        for word in words:
            task, was_created = RevisionTask.objects.get_or_create(
                user_id=user_id,
                chapter=chapter,
                session_id=None,
                kind=RevisionTask.Kind.DAY2,
                defaults={
                    "bucket": RevisionTask.Bucket.D2,
                    "due_offset": 2,
                    "due_day_index": 0,
                    "items": [word],
                    "reason": "AI action: extra 3-2-1 syllable drill + Day-2 flashcards",
                },
            )
            if was_created:
                created += 1
            MistakeLedger.objects.filter(user_id=user_id, word__iexact=word, chapter=chapter).update(
                extra_drill_assigned=True
            )
    stats.update(intervention_assigned=True)
    if words:
        TutorNotification.objects.create(
            tutor=chapter.owner,
            title="AI action taken",
            message=f"Auto-assigned extra 3-2-1 syllable drills and Day-2 flashcards for {', '.join(words)} to {len(affected_users)} students. Tutor notified in Bengali.",
            language="bn",
        )
    return created


def heatmap_for_chapter(chapter, recompute=True):
    if recompute:
        recompute_heatmap(chapter)
    return WordStruggleStat.objects.filter(chapter=chapter).order_by("-slip_rate", "word")


def studio_dashboard_data(tutor):
    from accounts.models import User
    from marketplace.models import Purchase

    from .models import earnings_for_tutor

    chapters = Chapter.objects.filter(owner=tutor)
    students = User.objects.filter(role=User.Role.STUDENT).count()
    earnings = earnings_for_tutor(tutor)
    chapter = chapters.first()
    notifications = TutorNotification.objects.filter(tutor=tutor).order_by("-created_at")[:3]
    heatmap = list(chapter.struggle_stats.order_by("-slip_rate", "word")) if chapter else []
    return {
        "students": students,
        "avg_reads": 2.1,
        "earnings": earnings,
        "chapter": chapter,
        "heatmap": heatmap,
        "notifications": notifications,
        "sales_count": Purchase.objects.filter(course__tutor=tutor, status="paid").count(),
    }
