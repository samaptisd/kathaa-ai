from decimal import Decimal

import pytest
from django.db import connection
from django.test import Client

from accounts.models import User
from chapters.models import Chapter
from chapters.services import sync_chapter_words
from classroom.fsm import advance, start_session
from classroom.models import State
from marketplace.models import Course, CourseChapter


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
