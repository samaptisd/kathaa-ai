from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import SponsorProfile, TutorProfile, User, UserSettings
from chapters.models import Chapter
from chapters.services import sync_chapter_words
from classroom.fsm import start_session
from classroom.models import ChapterTest, Session, State, WordEvent
from core.services.ocr import SAMPLE_TEXT
from core.utils import split_money
from marketplace.models import Course, CourseChapter, Purchase
from memory.models import MistakeLedger, RevisionTask
from studio.models import PayoutMethod, TutorNotification, WordStruggleStat

PASSWORD = "demo1234"


class Command(BaseCommand):
    help = "Seed the Kathaa AI demo with students, tutor, chapters, purchases and heatmap data."

    @transaction.atomic
    def handle(self, *args, **options):
        riya = self.user("riya", "Riya Das", User.Role.STUDENT, "bn", 5, "+919000000001")
        tutor = self.user("mrs.sen", "Mrs. Sen", User.Role.TUTOR, "bn", 5, "+919000000002")
        self.user("admin", "Admin", User.Role.ADMIN, "en", 5, "+919000000003", staff=True)
        sponsor = self.user("ngo", "Kathaa Foundation", User.Role.SPONSOR, "en", 5, "+919000000004")
        SponsorProfile.objects.get_or_create(user=sponsor, defaults={"organization": "Kathaa Foundation", "sponsor_type": "ngo"})
        TutorProfile.objects.get_or_create(user=tutor, defaults={"bio": "Local tutor, Kolkata", "subjects": ["Science", "Maths"], "languages": ["bn", "en"], "location": "Kolkata", "upi_id": "mrs.sen@upi", "verified": True})
        PayoutMethod.objects.get_or_create(tutor=tutor, defaults={"upi_id": "mrs.sen@upi", "is_default": True})

        chapter1 = self.chapter(tutor, "How Plants Make Food", "Science", "bn", SAMPLE_TEXT)
        maths_text = "Fractions in the Bazaar\nA quarter means one out of four equal parts.\nHalf means one out of two equal parts.\nKey: fraction, quarter, half, percentage"
        chapter2 = self.chapter(tutor, "Fractions in the Bazaar", "Maths", "hi", maths_text)
        chapter3 = self.chapter(tutor, "Our Monsoon", "Geography", "bn", "Our Monsoon\nThe monsoon brings rain to fields and rivers.\nKey: monsoon, rain, fields")
        chapter4 = self.chapter(tutor, "Weather and Seasons", "Science", "en", "Weather and Seasons\nSummer, monsoon and winter are seasons.\nKey: weather, seasons, monsoon")

        course = Course.objects.update_or_create(
            tutor=tutor,
            title="Class 5 Science, with Mrs. Sen",
            defaults={
                "description": "Tutor-written notes and structured chapters in Bengali and English. Every chapter opens in the same 12-state classroom.",
                "class_level": 5,
                "subject": "Science",
                "languages": ["bn", "en"],
                "price_per_chapter": Decimal("149.00"),
                "full_course_price": Decimal("999.00"),
                "status": Course.Status.PUBLISHED,
            },
        )[0]
        for index, chapter in enumerate([chapter1, chapter2, chapter3, chapter4], start=1):
            CourseChapter.objects.update_or_create(
                course=course,
                index=index,
                defaults={"title": chapter.title, "chapter": chapter, "price": Decimal("149.00"), "is_preview": index == 1, "text": chapter.extracted_text},
            )
        self.other_courses()

        pilot_users = []
        for number in range(1, 31):
            pilot = self.user(f"pilot{number:02d}", f"Pilot Student {number:02d}", User.Role.STUDENT, "en", 5, f"+9191000{number:04d}")
            pilot_users.append(pilot)
            pilot_session, _ = Session.objects.get_or_create(user=pilot, chapter=chapter1, defaults={"state": State.CH_TEST, "ended_at": timezone.now()})
            self.word_events(pilot_session, chapter1, number)

        riya_session = Session.objects.filter(user=riya, chapter=chapter1).order_by("-id").first()
        if not riya_session:
            riya_session = start_session(chapter1, riya)
        if riya_session.state != State.READ:
            riya_session.state = State.READ
            riya_session.save(update_fields=["state"])
        self.word_events(riya_session, chapter1, 99)

        for word, slips in [("photosynthesis", 4), ("chlorophyll", 3), ("stomata", 1)]:
            MistakeLedger.objects.update_or_create(
                user=riya,
                word=word,
                chapter=chapter1,
                defaults={"slip_count": slips, "status": MistakeLedger.Status.PRACTICING, "extra_drill_assigned": word in {"photosynthesis", "chlorophyll"}},
            )
        RevisionTask.objects.get_or_create(
            user=riya,
            chapter=chapter1,
            session_id=riya_session.id,
            kind=RevisionTask.Kind.DAY2,
            defaults={
                "bucket": RevisionTask.Bucket.D2,
                "due_offset": 2,
                "due_day_index": 0,
                "due_on": timezone.now().date(),
                "items": ["photosynthesis", "chlorophyll", "stomata"],
                "reason": "Yesterday's mistake words",
            },
        )

        for chapter, score in [(chapter2, 76), (chapter3, 91), (chapter4, 84)]:
            session, _ = Session.objects.get_or_create(user=riya, chapter=chapter, defaults={"state": State.CH_TEST, "ended_at": timezone.now()})
            ChapterTest.objects.get_or_create(
                session=session,
                chapter=chapter,
                user=riya,
                defaults={"score_percent": score, "passed": score >= 70, "ended_at": timezone.now()},
            )

        self.purchases(course, pilot_users)
        self.heatmap(chapter1, tutor, pilot_users)

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write("Student: riya / demo1234 · Tutor: mrs.sen / demo1234 · Admin: admin / demo1234")

    def user(self, username, name, role, language, class_level, phone, staff=False):
        user, _ = User.objects.get_or_create(
            username=username,
            defaults={"role": role, "language": language, "class_level": class_level, "phone": phone, "is_staff": staff, "is_superuser": staff},
        )
        user.set_password(PASSWORD)
        user.save()
        UserSettings.objects.get_or_create(user=user, defaults={"voice_language": language, "ui_language": language})
        return user

    def chapter(self, owner, title, subject, language, text):
        chapter = Chapter.objects.filter(owner=owner, title=title).first()
        if chapter:
            return chapter
        chapter = Chapter.objects.create(
            owner=owner,
            title=title,
            subject=subject,
            language=language,
            class_level=5,
            structure_json={"headings": [title], "paragraphs": text.split("\n")[1:], "key_terms": ["photosynthesis", "chlorophyll", "stomata", "sunlight"], "diagram_captions": []},
        )
        return sync_chapter_words(chapter, text)

    def word_events(self, session, chapter, seed_number):
        targets = {}
        if seed_number <= 24:
            targets[0] = "photosynthesis"
        if seed_number <= 19:
            targets[1] = "chlorophyll"
        if seed_number <= 5:
            targets[2] = "stomata"
        if seed_number == 99:
            targets = {3: "photosynthesis", 7: "chlorophyll", 11: "stomata"}
        words = list(chapter.words.all()[:40])
        for index, word in enumerate(words):
            expected = word.text
            mispronounced = index in targets
            WordEvent.objects.get_or_create(
                session=session,
                expected=expected,
                attempt_no=1,
                defaults={
                    "word": word,
                    "heard": "photo-synthesis" if expected.lower().startswith("photosynthesis") and mispronounced else expected,
                    "aligned": not mispronounced,
                    "source": "mock",
                    "timestamp": timezone.now() - timedelta(days=1),
                },
            )

    def purchases(self, course, users):
        for index, user in enumerate(users):
            course_chapter = course.chapters.all()[index % course.chapters.count()]
            tutor_share, platform_share = split_money(Decimal("149.00"))
            Purchase.objects.get_or_create(
                user=user,
                course_chapter=course_chapter,
                status=Purchase.Status.PAID,
                defaults={
                    "course": course,
                    "amount": Decimal("149.00"),
                    "tutor_share": tutor_share,
                    "platform_share": platform_share,
                    "razorpay_order_id": f"order_seed_{index:03d}",
                    "razorpay_payment_id": f"pay_seed_{index:03d}",
                    "unlocked_at": timezone.now() - timedelta(days=index % 10),
                },
            )

    def heatmap(self, chapter, tutor, users):
        rates = {"photosynthesis": Decimal("78.00"), "chlorophyll": Decimal("64.00"), "stomata": Decimal("16.00"), "sunlight": Decimal("12.00")}
        for word, rate in rates.items():
            colour = WordStruggleStat.Colour.RED if rate > 70 else WordStruggleStat.Colour.AMBER if rate >= 40 else WordStruggleStat.Colour.GREEN
            WordStruggleStat.objects.update_or_create(
                chapter=chapter,
                word=word,
                defaults={
                    "enrolled_count": 30,
                    "slip_count": round(rate / Decimal("100") * 30),
                    "slip_rate": rate,
                    "colour": colour,
                    "intervention_assigned": rate > 70,
                },
            )
        for user in users[:23]:
            for word in ["photosynthesis", "chlorophyll"]:
                RevisionTask.objects.get_or_create(
                    user=user,
                    chapter=chapter,
                    session_id=None,
                    kind=RevisionTask.Kind.DAY2,
                    defaults={
                        "bucket": RevisionTask.Bucket.D2,
                        "due_offset": 2,
                        "due_day_index": 0,
                        "items": [word],
                        "reason": "AI action: extra 3-2-1 syllable drill + Day-2 flashcards",
                    },
                )
            MistakeLedger.objects.filter(user=user, chapter=chapter, word__in=["photosynthesis", "chlorophyll"]).update(extra_drill_assigned=True)
        TutorNotification.objects.get_or_create(
            tutor=tutor,
            title="AI action taken",
            message='Auto-assigned extra 3-2-1 syllable drills and Day-2 flashcards for "photosynthesis" and "chlorophyll" to 23 students. Tutor notified in Bengali.',
            language="bn",
            defaults={"created_at": timezone.now()},
        )

    def other_courses(self):
        tutors = [
            ("mr.rahman", "Mr. Rahman", "Fractions in the Bazaar", "Maths", "hi", "149", "8 chapters", "Class 5 Maths with everyday shops"),
            ("ms.bose", "Ms. Bose", "Our Monsoon", "Geography", "bn", "99", "6 chapters", "Geography of the rainy season"),
            ("mr.ali", "Mr. Ali", "Reading Fluency Starter", "English", "en", "79", "10 chapters", "Syllable practice for dyslexic readers"),
            ("mrs.devi", "Mrs. Devi", "Cricket Maths", "Maths", "hi", "149", "5 chapters", "Averages and percentages through cricket"),
        ]
        for username, name, title, subject, language, price, label, description in tutors:
            tutor = self.user(username, name, User.Role.TUTOR, language, 5, f"+9192000{abs(hash(username)) % 10000:04d}")
            course, _ = Course.objects.get_or_create(
                tutor=tutor,
                title=title,
                defaults={
                    "description": f"{description} · {label}",
                    "class_level": 5,
                    "subject": subject,
                    "languages": [language],
                    "price_per_chapter": Decimal(price),
                    "full_course_price": Decimal(price) * 6,
                    "status": Course.Status.PUBLISHED,
                },
            )
            if not course.chapters.exists():
                CourseChapter.objects.create(course=course, index=1, title=f"{title} · Chapter 1", price=Decimal(price), is_preview=True, text=description)
