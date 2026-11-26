from decimal import Decimal

from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from chapters.models import Chapter
from chapters.services import UploadValidationError, create_chapter_from_upload
from classroom import fsm
from classroom.models import HomeworkSubmission, QuizAnswer, Score, Session, State, WordEvent
from core.permissions import IsStudent, IsTutor
from core.services import get_service
from marketplace.models import Course, CourseChapter, Purchase
from marketplace.services import create_purchase_intent, is_unlocked, mark_purchase_paid
from memory.models import MistakeLedger, RevisionTask
from memory.services import complete_task, due_tasks_for, ledger_words, record_word_event
from studio.models import earnings_for_tutor
from studio.services import assign_interventions, recompute_heatmap

from . import serializers as s


class AuthMeView(APIView):
    def get(self, request):
        return Response({"user": s.UserSerializer(request.user).data, "settings": s.UserSettingsSerializer(request.user.kathaa_settings).data if hasattr(request.user, "kathaa_settings") else None})


class DeleteDataView(APIView):
    def post(self, request):
        user = request.user
        Session.objects.filter(user=user).delete()
        MistakeLedger.objects.filter(user=user).delete()
        user.revision_tasks.all().delete()
        user.purchases.all().delete()
        if hasattr(user, "kathaa_settings"):
            user.kathaa_settings.delete()
        user.delete()
        return Response({"deleted": True}, status=status.HTTP_204_NO_CONTENT)


class ChapterListCreateView(generics.ListCreateAPIView):
    serializer_class = s.ChapterSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return Chapter.objects.filter(owner=self.request.user).order_by("-created_at")

    @extend_schema(request=s.ChapterUploadSerializer)
    def create(self, request, *args, **kwargs):
        upload_serializer = s.ChapterUploadSerializer(data=request.data)
        upload_serializer.is_valid(raise_exception=True)
        data = upload_serializer.validated_data
        try:
            chapter = create_chapter_from_upload(
                request.user,
                data["file"],
                title=data.get("title") or None,
                language=data.get("language") or None,
                subject=data.get("subject") or None,
                class_level=data.get("class_level") or None,
            )
        except UploadValidationError as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        session = fsm.start_session(chapter, request.user)
        payload = s.ChapterSerializer(chapter).data
        payload["session_id"] = session.id
        return Response(payload, status=status.HTTP_201_CREATED)


class ChapterDetailView(generics.RetrieveAPIView):
    serializer_class = s.ChapterSerializer

    def get_queryset(self):
        return Chapter.objects.filter(Q(owner=self.request.user) | Q(sessions__user=self.request.user)).distinct()


class SessionListCreateView(generics.ListCreateAPIView):
    serializer_class = s.SessionSerializer

    def get_queryset(self):
        return Session.objects.filter(user=self.request.user).select_related("chapter")

    @extend_schema(request=s.SessionCreateSerializer)
    def create(self, request, *args, **kwargs):
        serializer = s.SessionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        chapter = Chapter.objects.filter(id=serializer.validated_data["chapter_id"]).first()
        if not chapter:
            return Response({"detail": "Chapter not found"}, status=status.HTTP_404_NOT_FOUND)
        if chapter.owner_id != request.user.id and not is_unlocked(request.user, chapter):
            return Response({"detail": "Chapter is locked"}, status=status.HTTP_403_FORBIDDEN)
        session = fsm.start_session(chapter, request.user)
        return Response(s.SessionSerializer(session).data, status=status.HTTP_201_CREATED)


class SessionDetailView(generics.RetrieveAPIView):
    serializer_class = s.SessionSerializer

    def get_queryset(self):
        return Session.objects.filter(user=self.request.user)


class AdvanceSessionView(APIView):
    @extend_schema(request=s.AdvanceSerializer)
    def post(self, request, session_id):
        session = get_object_or_404(Session, id=session_id, user=request.user)
        serializer = s.AdvanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            fsm.advance(session, serializer.validated_data["target"], actor=request.user)
        except fsm.InvalidTransition as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(s.SessionSerializer(session).data)


class AlignmentIngestView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=s.AlignmentSerializer)
    def post(self, request, session_id):
        session = get_object_or_404(Session, id=session_id, user=request.user)
        serializer = s.AlignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        aligned = get_service("stt").align(data["words"], data.get("language", "en"), data.get("attempt_no", 1))
        events = []
        for item in aligned:
            word = session.chapter.words.filter(index=item["index"]).first()
            event = record_word_event(
                session,
                word,
                item["expected"],
                item["heard"],
                item["aligned"],
                attempt_no=data.get("attempt_no", 1),
            )
            events.append(event)
        return Response(s.WordEventSerializer(events, many=True).data)


class QuizView(APIView):
    def get(self, request, session_id):
        session = get_object_or_404(Session, id=session_id, user=request.user)
        from classroom.views import ensure_quiz

        return Response(s.QuizQuestionSerializer(ensure_quiz(session), many=True).data)

    @extend_schema(request=s.QuizAnswerSerializer(many=True))
    def post(self, request, session_id):
        session = get_object_or_404(Session, id=session_id, user=request.user)
        from classroom.views import ensure_quiz

        questions = ensure_quiz(session)
        payload = request.data if isinstance(request.data, list) else [request.data]
        serializer = s.QuizAnswerSerializer(data=payload, many=True)
        serializer.is_valid(raise_exception=True)
        for item in serializer.validated_data:
            question = questions.filter(id=item["question_id"]).first()
            if not question:
                continue
            QuizAnswer.objects.create(
                question=question,
                answer_index=item.get("answer_index", -1),
                answer_text=item.get("answer_text", ""),
                is_correct=item.get("answer_index", -1) == question.correct_index,
                spoken=item.get("spoken", False),
            )
        if request.data.get("finish") if isinstance(request.data, dict) else False:
            answers = [
                {"is_correct": answer.is_correct, "answer_text": answer.answer_text}
                for question in questions
                for answer in question.answers.all()
            ]
            graded = get_service("llm").score_quiz(
                answers,
                [{"concept": question.concept} for question in questions],
                request.data.get("explanation", ""),
                session.chapter.structure_json.get("key_terms", []),
            )
            Score.objects.update_or_create(
                session=session,
                defaults={key: graded[key] for key in ("concept", "vocabulary", "own_words", "total", "missed_concepts", "explanation")},
            )
            fsm.advance(session, State.SCORE, actor=request.user, force=len(answers) < 3)
        return Response({"questions": s.QuizQuestionSerializer(questions, many=True).data})


class ScoreView(APIView):
    def get(self, request, session_id):
        session = get_object_or_404(Session, id=session_id, user=request.user)
        score = getattr(session, "score", None)
        return Response(s.ScoreSerializer(score).data if score else {})


class HomeworkView(APIView):
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request, session_id):
        session = get_object_or_404(Session, id=session_id, user=request.user)
        from classroom.views import ensure_homework

        return Response(s.HomeworkSerializer(ensure_homework(session)).data)

    def post(self, request, session_id):
        session = get_object_or_404(Session, id=session_id, user=request.user)
        from classroom.views import ensure_homework

        homework = ensure_homework(session)
        graded = get_service("vision").grade(request.FILES.get("image"), homework.questions, session.chapter.language)
        submission = HomeworkSubmission.objects.create(
            homework=homework,
            image=request.FILES.get("image"),
            graded_json=graded,
            spoken_feedback=graded["spoken_feedback"],
        )
        fsm.advance(session, State.CH_TEST, actor=request.user, force=True)
        return Response(s.HomeworkSubmissionSerializer(submission).data)


class LedgerView(generics.ListAPIView):
    serializer_class = s.MistakeLedgerSerializer

    def get_queryset(self):
        queryset = MistakeLedger.objects.filter(user=self.request.user)
        if self.request.query_params.get("chapter_id"):
            queryset = queryset.filter(chapter_id=self.request.query_params["chapter_id"])
        return queryset


class RevisionTaskView(generics.ListAPIView):
    serializer_class = s.RevisionTaskSerializer

    def get_queryset(self):
        if self.request.query_params.get("due") == "1":
            return due_tasks_for(self.request.user)
        return RevisionTask.objects.filter(user=self.request.user).order_by("due_day_index", "id")

    def post(self, request):
        task = get_object_or_404(RevisionTask, id=request.data.get("task_id"), user=request.user)
        complete_task(task, request.data.get("transcript", ""))
        return Response(s.RevisionTaskSerializer(task).data)


class CourseListView(generics.ListAPIView):
    serializer_class = s.CourseSerializer

    def get_queryset(self):
        from marketplace.services import catalogue_courses

        return catalogue_courses(dict(self.request.query_params))


class CourseDetailView(generics.RetrieveAPIView):
    serializer_class = s.CourseSerializer
    queryset = Course.objects.filter(status="published")


class PurchaseIntentView(APIView):
    @extend_schema(request=s.PurchaseIntentSerializer)
    def post(self, request):
        serializer = s.PurchaseIntentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        course = Course.objects.filter(id=data.get("course_id"), status=Course.Status.PUBLISHED).first()
        chapter = CourseChapter.objects.filter(id=data.get("chapter_id")).first()
        try:
            purchase, order = create_purchase_intent(request.user, course=course, course_chapter=chapter)
        except ValueError as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"purchase": s.PurchaseSerializer(purchase).data, "order": order}, status=status.HTTP_201_CREATED)


class PurchaseVerifyView(APIView):
    def post(self, request, purchase_id):
        purchase = get_object_or_404(Purchase, id=purchase_id, user=request.user)
        try:
            mark_purchase_paid(
                purchase,
                request.data.get("razorpay_payment_id", "mock_payment"),
                request.data.get("razorpay_signature", ""),
            )
        except ValueError as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(s.PurchaseSerializer(purchase).data)


class StudioHeatmapView(APIView):
    permission_classes = [IsAuthenticated, IsTutor]

    def get(self, request, chapter_id):
        chapter = get_object_or_404(Chapter, id=chapter_id, owner=request.user)
        recompute_heatmap(chapter)
        return Response(
            s.HeatmapSerializer(chapter.struggle_stats.order_by("-slip_rate", "word"), many=True).data
        )

    def post(self, request, chapter_id):
        chapter = get_object_or_404(Chapter, id=chapter_id, owner=request.user)
        recompute_heatmap(chapter)
        created = assign_interventions(chapter)
        return Response({"interventions_created": created})


class StudioEarningsView(APIView):
    permission_classes = [IsAuthenticated, IsTutor]

    def get(self, request):
        earnings = earnings_for_tutor(request.user)
        earnings["recent_sales"] = [
            {
                "id": purchase.id,
                "amount": str(purchase.amount),
                "tutor_share": str(purchase.tutor_share),
                "created_at": purchase.created_at,
            }
            for purchase in earnings["recent_sales"]
        ]
        return Response(earnings)
