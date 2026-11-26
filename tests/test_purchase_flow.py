from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from accounts.models import User
from marketplace.models import Course, CourseChapter, Purchase
from marketplace.services import is_unlocked


@pytest.mark.django_db
def test_purchase_intent_verify_and_unlock():
    tutor = User.objects.create_user(username="seller", password="pass1234", role=User.Role.TUTOR)
    buyer = User.objects.create_user(username="buyer", password="pass1234", role=User.Role.STUDENT)
    course = Course.objects.create(
        tutor=tutor,
        title="Class 5 Science",
        status=Course.Status.PUBLISHED,
        price_per_chapter=Decimal("149.00"),
        full_course_price=Decimal("999.00"),
    )
    course_chapter = CourseChapter.objects.create(course=course, index=1, title="Plants", price=Decimal("149.00"))

    client = APIClient()
    client.force_authenticate(user=buyer)
    response = client.post("/api/v1/marketplace/purchase/intent/", {"chapter_id": course_chapter.id}, format="json")
    assert response.status_code == 201
    purchase = Purchase.objects.get(id=response.data["purchase"]["id"])
    assert purchase.amount == Decimal("149.00")
    assert purchase.tutor_share == Decimal("119.20")
    assert purchase.platform_share == Decimal("29.80")
    assert purchase.razorpay_order_id.startswith("order_mock_")

    verify = client.post(
        f"/api/v1/marketplace/purchase/{purchase.id}/verify/",
        {"razorpay_payment_id": "pay_test", "razorpay_signature": ""},
        format="json",
    )
    assert verify.status_code == 200
    purchase.refresh_from_db()
    assert purchase.status == Purchase.Status.PAID
    course_chapter.refresh_from_db()
    assert is_unlocked(buyer, course_chapter.chapter)
