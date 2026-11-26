import pytest

from accounts.models import User
from chapters.models import Chapter
from chapters.services import sync_chapter_words
from classroom.fsm import advance, start_session
from classroom.models import State


@pytest.mark.django_db
def test_student_and_tutor_pages_render():
    student = User.objects.create_user(username="web-student", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(owner=student, title="Plants", extracted_text="Plants make food", est_minutes=18)
    sync_chapter_words(chapter, "Plants make food")
    session = start_session(chapter, student)
    advance(session, State.READ)

    client = pytest.importorskip("django.test").Client()
    client.force_login(student)
    for url in ["/", "/home/", "/upload/", f"/class/{session.id}/read/", "/revise/", "/market/", "/settings/"]:
        response = client.get(url)
        assert response.status_code == 200, url

    tutor = User.objects.create_user(username="web-tutor", password="pass1234", role=User.Role.TUTOR)
    client.force_login(tutor)
    for url in ["/studio/", "/studio/courses/", "/studio/courses/new/", "/studio/earnings/"]:
        response = client.get(url)
        assert response.status_code == 200, url
