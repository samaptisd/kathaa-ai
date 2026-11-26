import pytest

from accounts.models import User
from chapters.models import Chapter
from chapters.services import sync_chapter_words
from classroom.fsm import start_session
from memory.models import MistakeLedger, RevisionTask
from memory.services import advance_demo_day, create_revision_tasks


@pytest.mark.django_db
def test_two_seven_thirty_schedule_and_exam_mode():
    user = User.objects.create_user(username="schedule-student", password="pass1234")
    chapter = Chapter.objects.create(owner=user, title="Plants", extracted_text="Plants make food")
    sync_chapter_words(chapter, "Plants make food")
    session = start_session(chapter, user)
    MistakeLedger.objects.create(user=user, word="photosynthesis", chapter=chapter, slip_count=2)

    tasks = create_revision_tasks(session)
    assert {task.kind for task in tasks} == {
        RevisionTask.Kind.DAY2,
        RevisionTask.Kind.DAY7,
        RevisionTask.Kind.DAY30,
    }
    assert sorted(task.due_offset for task in tasks) == [2, 7, 30]

    exam_tasks = create_revision_tasks(session, exam_mode=True)
    assert {task.due_offset for task in exam_tasks if task.bucket == RevisionTask.Bucket.EXAM} == {1, 4, 7}

    advance_demo_day(2)
    revision = RevisionTask.objects.get(user=user, kind=RevisionTask.Kind.DAY2, session_id=session.id)
    assert revision.due_day_index == 0
    assert revision.is_due
