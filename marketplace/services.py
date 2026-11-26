from decimal import Decimal

from django.conf import settings
from django.utils import timezone

from chapters.models import Chapter
from core.services.payments import get_payment_service
from core.utils import split_money

from .models import Course, CourseChapter, Purchase


def ensure_chapter_for_course_chapter(course_chapter):
    if course_chapter.chapter_id:
        return course_chapter.chapter
    text = course_chapter.text or f"{course_chapter.title}\n\n{course_chapter.course.description}\nKey: photosynthesis, chlorophyll, stomata"
    chapter = Chapter.objects.create(
        owner=course_chapter.course.tutor,
        source=Chapter.Source.COURSE,
        source_reference=str(course_chapter.id),
        title=course_chapter.title,
        language=(course_chapter.course.languages or ["en"])[0],
        subject=course_chapter.course.subject,
        class_level=course_chapter.course.class_level,
        structure_json={"headings": [course_chapter.title], "paragraphs": [course_chapter.course.description], "key_terms": ["photosynthesis", "chlorophyll", "stomata"]},
        status=Chapter.Status.READY,
    )
    from chapters.services import sync_chapter_words

    sync_chapter_words(chapter, text)
    course_chapter.chapter = chapter
    course_chapter.save(update_fields=["chapter"])
    return chapter


def create_purchase_intent(user, course=None, course_chapter=None):
    if course_chapter:
        amount = course_chapter.price
    elif course:
        amount = course.full_course_price
    else:
        raise ValueError("Choose a chapter or a full course.")
    tutor_share, platform_share = split_money(amount)
    purchase = Purchase.objects.create(
        user=user,
        course=course,
        course_chapter=course_chapter,
        amount=amount,
        tutor_share=tutor_share,
        platform_share=platform_share,
    )
    order = get_payment_service().create_order(amount, f"kathaa_purchase_{purchase.id}")
    purchase.razorpay_order_id = order["id"]
    purchase.save(update_fields=["razorpay_order_id"])
    return purchase, order


def mark_purchase_paid(purchase, payment_id="", signature=""):
    service = get_payment_service()
    if not service.verify_payment_signature(purchase.razorpay_order_id, payment_id, signature):
        raise ValueError("Invalid payment signature")
    if purchase.status == Purchase.Status.PAID:
        return purchase
    purchase.status = Purchase.Status.PAID
    purchase.razorpay_payment_id = payment_id
    purchase.razorpay_signature = signature
    purchase.unlocked_at = purchase.created_at or timezone.now()
    purchase.save(update_fields=["status", "razorpay_payment_id", "razorpay_signature", "unlocked_at"])
    if purchase.course_chapter_id:
        ensure_chapter_for_course_chapter(purchase.course_chapter)
    if purchase.course_id:
        for course_chapter in purchase.course.chapters.all():
            ensure_chapter_for_course_chapter(course_chapter)
    return purchase


def is_unlocked(user, chapter):
    if not user.is_authenticated:
        return False
    if chapter.source == Chapter.Source.OWN_UPLOAD:
        return chapter.owner_id == user.id
    reference = chapter.source_reference
    if not reference or not reference.isdigit():
        return False
    chapter_purchase = Purchase.objects.filter(
        user=user,
        status=Purchase.Status.PAID,
        course_chapter__id=int(reference),
    ).exists()
    course_purchase = Purchase.objects.filter(
        user=user,
        status=Purchase.Status.PAID,
        course__chapters__id=int(reference),
    ).exists()
    return chapter_purchase or course_purchase


def catalogue_courses(filters=None):
    queryset = Course.objects.filter(status=Course.Status.PUBLISHED)
    filters = filters or {}
    if filters.get("q"):
        queryset = queryset.filter(title__icontains=filters["q"])
    if filters.get("class_level"):
        queryset = queryset.filter(class_level=filters["class_level"])
    if filters.get("subject"):
        queryset = queryset.filter(subject__icontains=filters["subject"])
    if filters.get("language"):
        queryset = queryset.filter(languages__contains=[filters["language"]])
    return queryset.distinct()
