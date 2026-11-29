import pytest
from django.test import Client

from accounts.models import User
from chapters.models import Chapter
from classroom.fsm import advance, start_session
from classroom.models import ReadingAttempt, RecallProgress, State
from core.services import get_service


@pytest.mark.django_db
def test_three_two_one_lock_cannot_skip():
    llm = get_service("llm")
    first = llm.check_recall("hi", key_ideas=["sunlight is the energy"], key_terms=["photosynthesis"])
    assert first["passed"] is False
    assert first["feedback"] == "Try once more and include sunlight and sugar."
    second = llm.check_recall(
        "Sunlight is the energy and leaves make sugar using photosynthesis and chlorophyll",
        key_ideas=["sunlight is the energy", "leaves make sugar"],
        key_terms=["photosynthesis", "chlorophyll"],
    )
    assert second["passed"] is True

    assert RecallProgress.Phase.READ == "read"
    assert RecallProgress.Phase.SUMMARY == "summary"


@pytest.mark.parametrize(
    "transcript",
    [
        "Plants use sunlight to make sugar with water and air",
        "পাতা সূর্যালোক ব্যবহার করে চিনি বানায়। জল ও বাতাসও লাগে।",
        "पत्ते धूप से चीनी बनाते हैं और पानी व हवा भी लगती है",
    ],
)
def test_check_recall_accepts_natural_answers(transcript):
    assert get_service("llm").check_recall(transcript)["passed"] is True


@pytest.mark.django_db
def test_recall_flow_unlocks_explain():
    user = User.objects.create_user(username="recall-flow", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(
        owner=user,
        title="Plants",
        extracted_text="Plants use sunlight to make sugar.",
        est_minutes=18,
        structure_json={"key_terms": ["photosynthesis", "chlorophyll", "sunlight", "sugar"]},
    )
    session = start_session(chapter, user)
    advance(session, State.READ)
    ReadingAttempt.objects.create(session=session, words_read=3, aligned_first_try=2)
    advance(session, State.CORRECT)

    client = Client()
    client.force_login(user)
    url = f"/class/{session.id}/recall/"
    transcript = "Sunlight is the energy and leaves make sugar using photosynthesis and chlorophyll"

    for _ in range(3):
        assert client.post(url, {"action": "read_done"}).status_code == 200
    assert client.post(url, {"action": "ack_blur"}).status_code == 200
    for _ in range(2):
        assert client.post(url, {"action": "explain_done", "transcript": transcript}).status_code == 200
    response = client.post(url, {"action": "summary_done", "transcript": transcript})

    assert response.status_code == 302
    assert response.url == f"/class/{session.id}/explain/"
    session.refresh_from_db()
    assert session.state == State.EXPLAIN


@pytest.mark.django_db
def test_completed_recall_recovers_to_explain():
    user = User.objects.create_user(username="recall-recover", password="pass1234", role=User.Role.STUDENT)
    chapter = Chapter.objects.create(
        owner=user,
        title="Plants",
        extracted_text="Plants use sunlight to make sugar.",
        est_minutes=18,
    )
    session = start_session(chapter, user)
    advance(session, State.READ)
    ReadingAttempt.objects.create(session=session, words_read=3, aligned_first_try=2)
    advance(session, State.CORRECT)

    progress = session.recall_progress
    progress.read_count = 3
    progress.blind_count = 2
    progress.summary_passed = True
    progress.save()

    client = Client()
    client.force_login(user)
    response = client.get(f"/class/{session.id}/recall/")

    assert response.status_code == 302
    assert response.url == f"/class/{session.id}/explain/"
    session.refresh_from_db()
    assert session.state == State.EXPLAIN
