from decimal import Decimal

import pytest

from accounts.models import User
from chapters.models import Chapter
from chapters.services import sync_chapter_words
from classroom.fsm import start_session
from classroom.models import WordEvent
from studio.models import TutorNotification, WordStruggleStat
from studio.services import assign_interventions, colour_for_rate, recompute_heatmap


@pytest.mark.django_db
def test_heatmap_thresholds_and_interventions():
    tutor = User.objects.create_user(username="heat-tutor", password="pass1234", role=User.Role.TUTOR)
    chapter = Chapter.objects.create(owner=tutor, title="Plants", extracted_text="plants photosynthesis chlorophyll")
    sync_chapter_words(chapter, "plants photosynthesis chlorophyll")

    users = []
    for number in range(10):
        user = User.objects.create_user(username=f"heat-{number}", password="pass1234")
        users.append(user)
        session = start_session(chapter, user)
        for word in chapter.words.all():
            slips = word.text == "photosynthesis" and number < 8 or word.text == "chlorophyll" and number < 4
            WordEvent.objects.create(
                session=session,
                word=word,
                expected=word.text,
                heard="wrong" if slips else word.text,
                aligned=not slips,
                source="mock",
            )

    stats = recompute_heatmap(chapter)
    by_word = {stat.word: stat for stat in stats}
    assert by_word["photosynthesis"].slip_rate == Decimal("80.00")
    assert by_word["photosynthesis"].colour == WordStruggleStat.Colour.RED
    assert by_word["chlorophyll"].slip_rate == Decimal("40.00")
    assert by_word["chlorophyll"].colour == WordStruggleStat.Colour.AMBER
    assert colour_for_rate(Decimal("39.99")) == WordStruggleStat.Colour.GREEN

    created = assign_interventions(chapter)
    assert created >= 8
    assert TutorNotification.objects.filter(tutor=tutor, title="AI action taken").exists()
    assert WordStruggleStat.objects.get(chapter=chapter, word="photosynthesis").intervention_assigned
