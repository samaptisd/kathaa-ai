from decimal import Decimal

import pytest
from django.db import connection
from django.test import Client

from accounts.models import User
from chapters.models import Chapter
from chapters.services import sync_chapter_words
from classroom.fsm import advance, start_session
from classroom.models import State, step_prompt
from marketplace.models import Course, CourseChapter
from memory.models import RevisionTask


@pytest.mark.django_db
def test_student_and_tutor_pages_render():
    student = User.objects.create_user(username="web-student", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(owner=student, title="Plants", extracted_text="Plants make food", est_minutes=18)
    sync_chapter_words(chapter, "Plants make food")
    session = start_session(chapter, student)
    advance(session, State.READ)

    client = Client()
    client.force_login(student)
    for url in ["/", "/home/", "/upload/", f"/class/{session.id}/read/", "/revise/", "/market/", "/settings/"]:
        response = client.get(url)
        assert response.status_code == 200, url

    tutor = User.objects.create_user(username="web-tutor", password="pass1234", role=User.Role.TUTOR)
    client.force_login(tutor)
    for url in ["/studio/", "/studio/courses/", "/studio/courses/new/", "/studio/earnings/"]:
        response = client.get(url)
        assert response.status_code == 200, url


@pytest.mark.django_db
def test_start_class_moves_session_to_read():
    student = User.objects.create_user(username="start-class", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(owner=student, title="Plants", extracted_text="Plants make food", est_minutes=18)
    session = start_session(chapter, student)

    client = Client()
    client.force_login(student)
    response = client.post("/upload/", {"start_session": "1", "chapter_id": chapter.id})

    assert response.status_code == 302
    assert response.url == f"/class/{session.id}/read/"
    session.refresh_from_db()
    assert session.state == State.READ


@pytest.mark.django_db
def test_upload_setup_greeting_is_wired_for_speech():
    student = User.objects.create_user(username="greeting-check", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(
        owner=student,
        title="Plants",
        extracted_text="Plants make food",
        est_minutes=18,
        language="bn",
    )

    client = Client()
    client.force_login(student)
    response = client.post(
        "/upload/",
        {"save_text": "1", "chapter_id": chapter.id, "extracted_text": "Plants make food"},
    )

    assert response.status_code == 200
    html = response.content.decode()
    assert "js/audio.js" in html
    assert "data-speak=" in html
    assert "sunlight and sugar" in html
    assert 'data-language="bn"' in html


def test_all_steps_have_voice_prompts():
    for number in range(1, 13):
        for language in ("en", "bn", "hi"):
            assert step_prompt(number, language)


@pytest.mark.django_db
def test_voice_buttons_are_rendered_on_upload_and_read():
    student = User.objects.create_user(username="voice-check", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(
        owner=student,
        title="Plants",
        extracted_text="Plants use sunlight to make sugar.",
        est_minutes=18,
        language="bn",
    )
    session = start_session(chapter, student)
    advance(session, State.READ)

    client = Client()
    client.force_login(student)
    upload_html = client.get("/upload/").content.decode()
    assert "Listen to step 1" in upload_html
    assert "data-language=\"en\"" in upload_html

    read_html = client.get(f"/class/{session.id}/read/").content.decode()
    assert "Listen to this step" in read_html
    assert "data-language=\"bn\"" in read_html


@pytest.mark.django_db
def test_explain_continue_unlocks_quiz():
    student = User.objects.create_user(username="explain-check", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(
        owner=student,
        title="Plants",
        extracted_text="Plants make food",
        est_minutes=18,
    )
    session = start_session(chapter, student)
    session.state = State.EXPLAIN
    session.save(update_fields=["state"])

    client = Client()
    client.force_login(student)
    response = client.post(f"/class/{session.id}/explain/", {"action": "continue"})

    assert response.status_code == 302
    assert response.url == f"/class/{session.id}/quiz/"
    session.refresh_from_db()
    assert session.state == State.QUIZ
    assert session.state_data["explanation_viewed"] is True


@pytest.mark.django_db
def test_homework_follows_fsm_to_test():
    student = User.objects.create_user(username="homework-check", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(
        owner=student,
        title="Plants",
        extracted_text="Plants make food",
        est_minutes=18,
    )
    session = start_session(chapter, student)
    session.state = State.HW_ASSIGN
    session.save(update_fields=["state"])

    client = Client()
    client.force_login(student)
    url = f"/class/{session.id}/homework/"
    assert client.get(url).status_code == 200

    response = client.post(url, {"action": "submit_hw"})
    assert response.status_code == 302
    assert response.url == "/revise/"
    session.refresh_from_db()
    assert session.state == State.NEXT_REV

    session.state = State.HW_CHECK
    session.save(update_fields=["state"])
    response = client.post(url, {"action": "to_test"})

    assert response.status_code == 302
    assert response.url == f"/class/{session.id}/test/"
    session.refresh_from_db()
    assert session.state == State.CH_TEST


@pytest.mark.django_db
def test_exam_mode_toggles_and_survives_reload():
    student = User.objects.create_user(username="exam-mode-check", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(owner=student, title="Plants", extracted_text="Plants make food", est_minutes=18)
    session = start_session(chapter, student)
    session.state = State.NEXT_REV
    session.save(update_fields=["state"])

    client = Client()
    client.force_login(student)
    assert "Turn on before exams" in client.get("/revise/").content.decode()

    response = client.post("/revise/", {"action": "exam_mode"})
    assert response.status_code == 302
    assert response.url == "/revise/"
    session.refresh_from_db()
    assert session.state_data["exam_mode"] is True
    assert RevisionTask.objects.filter(
        session_id=session.id,
        kind__in=[RevisionTask.Kind.EXAM1, RevisionTask.Kind.EXAM4, RevisionTask.Kind.EXAM7],
    ).count() == 3

    html = client.get("/revise/").content.decode()
    assert "Turn off exam mode" in html
    assert "Day 1, 4 and 7 revision tasks are scheduled" in html

    client.post("/revise/", {"action": "exam_mode"})
    session.refresh_from_db()
    assert session.state_data["exam_mode"] is False


@pytest.mark.django_db
def test_sqlite_uses_wal_and_busy_timeout():
    if connection.vendor != "sqlite":
        return
    with connection.cursor() as cursor:
        if "memory" not in str(connection.settings_dict["NAME"]):
            cursor.execute("PRAGMA journal_mode")
            assert cursor.fetchone()[0].lower() == "wal"
        cursor.execute("PRAGMA busy_timeout")
        assert cursor.fetchone()[0] >= 30000


@pytest.mark.django_db
def test_signup_creates_user_and_logs_in():
    client = Client()
    assert b'name="identifier"' in client.get("/auth/?mode=signup").content
    response = client.post(
        "/auth/",
        {
            "mode": "signup",
            "role": "student",
            "identifier": "signup-check@example.com",
            "password": "secret123",
            "class_level": "5",
            "voice_language": "bn",
        },
    )
    assert response.status_code == 302
    assert response.url == "/home/"

    user = User.objects.get(username="signup-check@example.com")
    assert user.language == "bn"
    assert user.kathaa_settings.ui_language == "bn"
    assert client.get("/home/").status_code == 200


@pytest.mark.django_db
def test_logout_uses_post_and_ends_session():
    user = User.objects.create_user(username="logout-check", password="pass1234")
    client = Client()
    client.force_login(user)
    assert client.get("/home/").status_code == 200

    response = client.post("/auth/logout/")
    assert response.status_code == 302
    assert response.url == "/"
    assert client.get("/home/").status_code == 302


@pytest.mark.django_db
def test_marketplace_detail_has_designed_payment_buttons():
    tutor = User.objects.create_user(username="design-tutor", password="pass1234", role=User.Role.TUTOR)
    student = User.objects.create_user(username="design-student", password="pass1234", role=User.Role.STUDENT)
    course = Course.objects.create(
        tutor=tutor,
        title="Designed course",
        status=Course.Status.PUBLISHED,
        price_per_chapter=Decimal("149.00"),
        full_course_price=Decimal("999.00"),
    )
    CourseChapter.objects.create(course=course, index=1, title="Plants", price=Decimal("149.00"))

    client = Client()
    client.force_login(student)
    assert "View course" in client.get("/market/").content.decode()
    html = client.get(f"/market/{course.id}/").content.decode()
    assert "data-unlock-form" in html
    assert "Pay with UPI" in html
    assert ">Card<" in html
    assert 'data-pay-amount>₹149.00' in html
    assert "and unlock" in html
