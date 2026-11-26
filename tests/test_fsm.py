import pytest

from accounts.models import User
from chapters.models import Chapter
from chapters.services import sync_chapter_words
from classroom.fsm import InvalidTransition, advance, available_transitions, start_session
from classroom.models import ReadingAttempt, State


@pytest.mark.django_db
def test_fsm_guards_and_resume():
    user = User.objects.create_user(username="fsm-student", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(owner=user, title="Plants", extracted_text="Plants make food")
    sync_chapter_words(chapter, "Plants make food")
    session = start_session(chapter, user)

    assert session.state == State.GREET
    assert session.progress_percent >= 20
    assert session.resume_url.endswith("/upload/")

    advance(session, State.READ)
    assert available_transitions(session) == []
    with pytest.raises(InvalidTransition):
        advance(session, State.CORRECT)

    ReadingAttempt.objects.create(session=session, words_read=3, aligned_first_try=2)
    assert available_transitions(session) == [State.CORRECT]
    advance(session, State.CORRECT)
    with pytest.raises(InvalidTransition) as error:
        advance(session, State.EXPLAIN)
    assert "Guard failed" in str(error.value)

    progress = session.recall_progress
    progress.read_count = 3
    progress.blind_count = 2
    progress.summary_passed = True
    progress.save()
    assert progress.is_complete
    advance(session, State.EXPLAIN)
    assert session.state == State.EXPLAIN
