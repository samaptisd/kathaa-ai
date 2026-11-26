from decimal import Decimal

import pytest

from accounts.models import User
from core.utils import split_money
from marketplace.models import Course, CourseChapter, Purchase
from studio.models import earnings_for_tutor


@pytest.mark.django_db
def test_eighty_twenty_split_and_seed_maths():
    tutor_share, platform_share = split_money(Decimal("149.00"))
    assert tutor_share == Decimal("119.20")
    assert platform_share == Decimal("29.80")

    tutor = User.objects.create_user(username="money-tutor", password="pass1234", role=User.Role.TUTOR)
    course = Course.objects.create(tutor=tutor, title="Science", price_per_chapter=Decimal("149.00"))
    chapter = CourseChapter.objects.create(course=course, index=1, title="Chapter 1", price=Decimal("149.00"))
    for number in range(30):
        buyer = User.objects.create_user(username=f"buyer-{number}", password="pass1234")
        Purchase.objects.create(
            user=buyer,
            course=course,
            course_chapter=chapter,
            amount=Decimal("149.00"),
            tutor_share=tutor_share,
            platform_share=platform_share,
            status=Purchase.Status.PAID,
        )

    earnings = earnings_for_tutor(tutor)
    assert earnings["sales_count"] == 30
    assert earnings["gross"] == Decimal("4470.00")
    assert earnings["tutor_share"] == Decimal("3576.00")
    assert earnings["platform_share"] == Decimal("894.00")
