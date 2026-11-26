from rest_framework import serializers

from accounts.models import User, UserSettings
from chapters.models import Chapter
from classroom.models import Homework, HomeworkSubmission, QuizQuestion, Score, Session, WordEvent
from marketplace.models import Course, CourseChapter, Purchase
from memory.models import MistakeLedger, RevisionTask
from studio.models import WordStruggleStat


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "phone", "role", "language", "class_level", "first_name", "last_name"]


class UserSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSettings
        fields = ["theme", "voice_language", "ui_language", "dyslexia_font", "cream_tint", "syllables", "karaoke", "text_size"]


class ChapterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chapter
        fields = [
            "id",
            "title",
            "source",
            "source_reference",
            "language",
            "subject",
            "class_level",
            "extracted_text",
            "structure_json",
            "word_count",
            "est_minutes",
            "status",
            "created_at",
        ]
        read_only_fields = fields


class ChapterUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    title = serializers.CharField(required=False, allow_blank=True)
    language = serializers.ChoiceField(choices=User.Language.choices, required=False)
    subject = serializers.CharField(required=False, allow_blank=True)
    class_level = serializers.IntegerField(required=False, min_value=1, max_value=12)


class SessionSerializer(serializers.ModelSerializer):
    chapter = ChapterSerializer(read_only=True)

    class Meta:
        model = Session
        fields = ["id", "chapter", "state", "state_data", "started_at", "ended_at", "demo_day_offset", "progress_percent"]
        read_only_fields = fields


class SessionCreateSerializer(serializers.Serializer):
    chapter_id = serializers.IntegerField()


class AdvanceSerializer(serializers.Serializer):
    target = serializers.CharField()


class AlignmentSerializer(serializers.Serializer):
    words = serializers.ListField(child=serializers.CharField(), allow_empty=False)
    language = serializers.CharField(required=False, default="en")
    attempt_no = serializers.IntegerField(required=False, default=1)


class WordEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = WordEvent
        fields = ["id", "expected", "heard", "aligned", "attempt_no", "source", "timestamp"]


class QuizQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizQuestion
        fields = ["id", "order", "prompt", "options", "correct_index", "concept"]
        read_only_fields = ["correct_index"]


class QuizAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    answer_index = serializers.IntegerField(required=False)
    answer_text = serializers.CharField(required=False, allow_blank=True, default="")
    spoken = serializers.BooleanField(required=False, default=False)


class ScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Score
        fields = ["concept", "vocabulary", "own_words", "total", "missed_concepts", "explanation", "created_at"]


class HomeworkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Homework
        fields = ["id", "questions", "created_at"]


class HomeworkSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeworkSubmission
        fields = ["id", "graded_json", "spoken_feedback", "created_at"]


class MistakeLedgerSerializer(serializers.ModelSerializer):
    class Meta:
        model = MistakeLedger
        fields = ["id", "word", "slip_count", "status", "last_seen", "extra_drill_assigned"]


class RevisionTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = RevisionTask
        fields = ["id", "kind", "bucket", "due_offset", "due_day_index", "due_on", "items", "reason", "completed_at"]


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "title", "description", "class_level", "subject", "languages", "price_per_chapter", "full_course_price", "status"]


class CourseChapterSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseChapter
        fields = ["id", "index", "title", "price", "is_preview"]


class PurchaseIntentSerializer(serializers.Serializer):
    course_id = serializers.IntegerField(required=False)
    chapter_id = serializers.IntegerField(required=False)


class PurchaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Purchase
        fields = [
            "id",
            "amount",
            "tutor_share",
            "platform_share",
            "status",
            "razorpay_order_id",
            "razorpay_payment_id",
            "unlocked_at",
        ]


class HeatmapSerializer(serializers.ModelSerializer):
    class Meta:
        model = WordStruggleStat
        fields = ["word", "enrolled_count", "slip_count", "slip_rate", "colour", "intervention_assigned"]
