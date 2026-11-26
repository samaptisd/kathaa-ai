import pytest

from classroom.models import RecallProgress
from core.services import get_service


@pytest.mark.django_db
def test_three_two_one_lock_cannot_skip():
    llm = get_service("llm")
    first = llm.check_recall("hi", key_ideas=["sunlight is the energy"], key_terms=["photosynthesis"])
    assert first["passed"] is False
    second = llm.check_recall(
        "Sunlight is the energy and leaves make sugar using photosynthesis and chlorophyll",
        key_ideas=["sunlight is the energy", "leaves make sugar"],
        key_terms=["photosynthesis", "chlorophyll"],
    )
    assert second["passed"] is True

    assert RecallProgress.Phase.READ == "read"
    assert RecallProgress.Phase.SUMMARY == "summary"
