from collections import Counter
from datetime import timedelta

from django.conf import settings
from django.db.models import F, Value
from django.db.models.functions import Greatest
from django.utils import timezone

from classroom.models import Session, WordEvent

from .models import MistakeLedger, RevisionTask

BUCKET_FOR_KIND = {
    RevisionTask.Kind.DAY2: RevisionTask.Bucket.D2,
    RevisionTask.Kind.DAY7: RevisionTask.Bucket.D7,
    RevisionTask.Kind.DAY30: RevisionTask.Bucket.D30,
    RevisionTask.Kind.EXAM1: RevisionTask.Bucket.EXAM,
    RevisionTask.Kind.EXAM4: RevisionTask.Bucket.EXAM,
    RevisionTask.Kind.EXAM7: RevisionTask.Bucket.EXAM,
}
OFFSET_FOR_KIND = {
    RevisionTask.Kind.DAY2: 2,
    RevisionTask.Kind.DAY7: 7,
    RevisionTask.Kind.DAY30: 30,
    RevisionTask.Kind.EXAM1: 1,
    RevisionTask.Kind.EXAM4: 4,
    RevisionTask.Kind.EXAM7: 7,
}


def record_word_event(session, word, expected, heard, aligned, attempt_no=1, source="ws"):
    event = WordEvent.objects.create(
        session=session,
        word=word,
        expected=expected,
        heard=heard,
        aligned=aligned,
        attempt_no=attempt_no,
        source=source,
    )
    bare = str(expected).strip(".,!?")
    if aligned:
        ledger = MistakeLedger.objects.filter(user=session.user, word__iexact=bare, chapter=session.chapter).first()
        if ledger:
            ledger.status = MistakeLedger.Status.IMPROVING if ledger.slip_count > 1 else MistakeLedger.Status.FIXED
            ledger.last_seen = timezone.now()
            ledger.save(update_fields=["status", "last_seen"])
    else:
        ledger, _ = MistakeLedger.objects.get_or_create(
            user=session.user,
            word=bare,
            chapter=session.chapter,
            defaults={"status": MistakeLedger.Status.OPEN},
        )
        ledger.slip_count = F("slip_count") + 1
        ledger.last_seen = timezone.now()
        ledger.status = MistakeLedger.Status.PRACTICING
        ledger.save(update_fields=["slip_count", "last_seen", "status"])
        ledger.refresh_from_db()
    return event


def ledger_words(user, chapter=None, limit=8):
    queryset = MistakeLedger.objects.filter(user=user)
    if chapter:
        queryset = queryset.filter(chapter=chapter)
    return list(queryset.order_by("-slip_count", "-last_seen").values_list("word", flat=True)[:limit])


def create_revision_tasks(session, exam_mode=False, reason=""):
    today = timezone.now().date()
    words = ledger_words(session.user, session.chapter)
    kinds = [
        RevisionTask.Kind.DAY2,
        RevisionTask.Kind.DAY7,
        RevisionTask.Kind.DAY30,
    ]
    if exam_mode or (session.state_data or {}).get("exam_mode"):
        kinds += [RevisionTask.Kind.EXAM1, RevisionTask.Kind.EXAM4, RevisionTask.Kind.EXAM7]
    created = []
    for kind in kinds:
        offset = OFFSET_FOR_KIND[kind]
        task, was_created = RevisionTask.objects.get_or_create(
            user=session.user,
            chapter=session.chapter,
            session_id=session.id,
            kind=kind,
            defaults={
                "bucket": BUCKET_FOR_KIND[kind],
                "due_offset": offset,
                "due_day_index": session.demo_day_offset + offset,
                "due_on": today + timedelta(days=offset),
                "items": words or ["photosynthesis", "chlorophyll"],
                "reason": reason or "2-7-30 retention plan",
            },
        )
        if was_created:
            created.append(task)
    return created


def advance_demo_day(days=1):
    sessions = Session.objects.filter(ended_at__isnull=True)
    for session in sessions:
        session.demo_day_offset += days
        session.save(update_fields=["demo_day_offset"])
        RevisionTask.objects.filter(session_id=session.id, completed_at__isnull=True).update(
            due_day_index=Greatest(F("due_day_index") - days, Value(0))
        )
    return sessions.count()


def due_tasks_for(user):
    if getattr(settings, "DEMO_MODE", True):
        return RevisionTask.objects.filter(user=user, completed_at__isnull=True, due_day_index__lte=0)
    return RevisionTask.objects.filter(user=user, completed_at__isnull=True, due_on__lte=timezone.now().date())


def complete_task(task, transcript=""):
    task.completed_at = timezone.now()
    task.save(update_fields=["completed_at"])
    for word in task.items:
        ledger = MistakeLedger.objects.filter(user=task.user, word__iexact=word, chapter=task.chapter).first()
        if ledger:
            ledger.status = MistakeLedger.Status.FIXED
            ledger.save(update_fields=["status"])
    return task


def slip_rate_by_word(user, chapter):
    events = WordEvent.objects.filter(session__user=user, session__chapter=chapter, aligned=False)
    counts = Counter(event.expected.strip(".,!?").lower() for event in events)
    return dict(counts)
