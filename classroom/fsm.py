from django.utils import timezone

from memory.models import RevisionTask

from .models import ChapterTest, RecallProgress, Session, State, StateTransition

TRANSITIONS = {
    State.UPLOAD: (State.ANALYZE,),
    State.ANALYZE: (State.GREET,),
    State.GREET: (State.READ,),
    State.READ: (State.CORRECT,),
    State.CORRECT: (State.EXPLAIN,),
    State.EXPLAIN: (State.QUIZ,),
    State.QUIZ: (State.SCORE,),
    State.SCORE: (State.HW_ASSIGN,),
    State.HW_ASSIGN: (State.NEXT_REV,),
    State.NEXT_REV: (State.HW_CHECK,),
    State.HW_CHECK: (State.CH_TEST,),
    State.CH_TEST: (State.FINAL_EXAM,),
}


class InvalidTransition(ValueError):
    pass


def all_chapters_passed(user):
    total = Session.objects.filter(user=user).values("chapter_id").distinct().count()
    if not total:
        return False
    passed = ChapterTest.objects.filter(user=user, passed=True).values("chapter_id").distinct().count()
    return passed >= total


def guard_for(target):
    def has_text(session):
        return bool(session.chapter.extracted_text)

    def has_estimate(session):
        return session.chapter.est_minutes > 0

    def has_reading_attempt(session):
        return session.reading_attempts.exists()

    def recall_unlocked(session):
        progress = getattr(session, "recall_progress", None)
        return bool(progress and progress.is_complete)

    def explanation_viewed(session):
        return bool((session.state_data or {}).get("explanation_viewed"))

    def quiz_complete(session):
        answered = session.quiz_questions.filter(answers__isnull=False).count()
        return session.quiz_questions.count() >= 3 and answered >= 3

    def has_score(session):
        return hasattr(session, "score")

    def has_homework(session):
        return hasattr(session, "homework")

    def has_revision(session):
        return RevisionTask.objects.filter(session_id=session.id).exists()

    def has_submission(session):
        return hasattr(session, "homework") and session.homework.submissions.exists()

    def final_exam_unlocked(session):
        return all_chapters_passed(session.user)

    return {
        State.ANALYZE: has_text,
        State.GREET: has_estimate,
        State.READ: lambda session: True,
        State.CORRECT: has_reading_attempt,
        State.EXPLAIN: recall_unlocked,
        State.QUIZ: explanation_viewed,
        State.SCORE: quiz_complete,
        State.HW_ASSIGN: has_score,
        State.NEXT_REV: has_homework,
        State.HW_CHECK: has_revision,
        State.CH_TEST: has_submission,
        State.FINAL_EXAM: final_exam_unlocked,
    }.get(target, lambda session: True)


def available_transitions(session):
    return [target for target in TRANSITIONS.get(session.state, ()) if guard_for(target)(session)]


def advance(session, target, actor=None, note="", context=None, force=False):
    target = State(target)
    current = State(session.state)
    if target not in TRANSITIONS.get(current, ()):
        raise InvalidTransition(f"Cannot move from {current.label} to {target.label}")
    if not force and not guard_for(target)(session):
        raise InvalidTransition(f"Guard failed for {target.label}")
    StateTransition.objects.create(
        session=session,
        from_state=current,
        to_state=target,
        actor=actor,
        note=note[:220],
    )
    session.state = target
    data = dict(session.state_data or {})
    if context:
        data.update(context)
    session.state_data = data
    if target == State.FINAL_EXAM:
        session.ended_at = timezone.now()
    session.save(update_fields=["state", "state_data", "ended_at", "updated_at"])
    return session


def start_session(chapter, user):
    session = Session.objects.create(
        user=user,
        chapter=chapter,
        state=State.UPLOAD,
        state_data={"demo_day_offset": 0},
        demo_day_offset=0,
    )
    RecallProgress.objects.create(session=session)
    advance(session, State.ANALYZE, actor=user, note="OCR text ready")
    advance(session, State.GREET, actor=user, note="Study time estimated")
    return session


def resume(session):
    return session.resume_url
