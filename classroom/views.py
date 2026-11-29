from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views import View

from core.services import get_service
from memory.models import RevisionTask
from memory.services import (
    advance_demo_day,
    complete_task,
    create_revision_tasks,
    due_tasks_for,
    ledger_words,
    record_word_event,
)

from . import fsm
from .fsm import advance, all_chapters_passed
from .models import (
    ChapterTest,
    FinalExam,
    Homework,
    HomeworkSubmission,
    QuizAnswer,
    QuizQuestion,
    ReadingAttempt,
    RecallProgress,
    Score,
    Session,
    State,
    step_prompt,
)


def get_session(request, session_id, states=None):
    session = get_object_or_404(Session, id=session_id, user=request.user)
    if states and session.state not in states:
        return None, redirect(session.resume_url)
    return session, None


def ensure_quiz(session):
    if session.quiz_questions.exists():
        return list(session.quiz_questions.all())
    questions = get_service("llm").generate_quiz(
        session.chapter.extracted_text,
        key_terms=session.chapter.structure_json.get("key_terms", []),
        language=session.chapter.language,
    )
    created = []
    for index, question in enumerate(questions, start=1):
        created.append(
            QuizQuestion.objects.create(
                session=session,
                order=index,
                prompt=question["prompt"],
                options=question["options"],
                correct_index=question["correct_index"],
                concept=question["concept"],
            )
        )
    return created


def ensure_homework(session):
    if hasattr(session, "homework"):
        return session.homework
    score = getattr(session, "score", None)
    missed_words = ledger_words(session.user, session.chapter)
    missed_concepts = score.missed_concepts if score else ["chlorophyll"]
    questions = get_service("llm").generate_homework(missed_words, missed_concepts, session.chapter.language)
    return Homework.objects.create(session=session, questions=questions)


def ensure_test(session):
    test = session.chapter_tests.order_by("-id").first()
    if test:
        return test
    questions = get_service("llm").generate_quiz(
        session.chapter.extracted_text,
        key_terms=session.chapter.structure_json.get("key_terms", []),
        language=session.chapter.language,
        count=4,
    )
    expanded = []
    for round_no in range(3):
        for index, question in enumerate(questions, start=1):
            expanded.append({**question, "order": round_no * 4 + index})
    return ChapterTest.objects.create(
        session=session,
        chapter=session.chapter,
        user=session.user,
        questions=expanded[:10],
    )


class ReadView(LoginRequiredMixin, View):
    template_name = "classroom/read.html"

    def get(self, request, session_id):
        session, response = get_session(request, session_id, (State.READ, State.CORRECT))
        if response:
            return response
        words = list(session.chapter.words.all()[:120])
        events = list(session.word_events.select_related("word").order_by("-timestamp")[:50])
        mistakes = [event for event in events if not event.aligned]
        attempt = session.reading_attempts.order_by("-id").first()
        return render(
            request,
            self.template_name,
            {
                "session": session,
                "words": words,
                "word_texts": [word.text for word in words],
                "events": events,
                "mistakes": mistakes,
                "attempt": attempt,
                "socket_enabled": True,
            },
        )

    def post(self, request, session_id):
        session, response = get_session(request, session_id, (State.READ, State.CORRECT))
        if response:
            return response
        action = request.POST.get("action")
        if action == "finish_reading":
            events = session.word_events.all()
            aligned = events.filter(aligned=True).count()
            ReadingAttempt.objects.create(
                session=session,
                words_read=max(events.count(), 1),
                aligned_first_try=aligned,
            )
            advance(session, State.CORRECT, actor=request.user, note="Finished first oral reading")
        elif action == "repeat_word" and request.POST.get("word"):
            word = session.chapter.words.filter(text__iexact=request.POST["word"].strip(".,!?")).first()
            record_word_event(
                session,
                word,
                request.POST["word"],
                request.POST["word"],
                True,
                attempt_no=2,
                source="form",
            )
        elif action == "start_recall":
            return redirect("classroom-recall", session_id=session.id)
        return redirect("classroom-read", session_id=session.id)


class ExplainView(LoginRequiredMixin, View):
    template_name = "classroom/explain.html"

    def get(self, request, session_id):
        session, response = get_session(request, session_id, (State.EXPLAIN,))
        if response:
            return response
        data = dict(session.state_data or {})
        if not data.get("explanation"):
            data["explanation"] = get_service("llm").explain(
                session.chapter.extracted_text,
                language=session.chapter.language,
                analogy=request.GET.get("analogy", "kitchen"),
            )
            session.state_data = data
            session.save(update_fields=["state_data"])
        mistakes = ledger_words(request.user, session.chapter)
        return render(request, self.template_name, {"session": session, "explanation": data["explanation"], "mistakes": mistakes})

    def post(self, request, session_id):
        session, response = get_session(request, session_id, (State.EXPLAIN,))
        if response:
            return response
        action = request.POST.get("action")
        data = dict(session.state_data or {})
        if action == "ask":
            followups = list(data.get("followups", []))
            question = request.POST.get("question", "").strip()
            if question:
                followups.append({"question": question, "answer": get_service("llm").explain(question, session.chapter.language, "bazaar")["body"]})
                data["followups"] = followups
        elif action == "continue":
            data["explanation_viewed"] = True
            session.state_data = data
            session.save(update_fields=["state_data"])
            ensure_quiz(session)
            advance(session, State.QUIZ, actor=request.user, note="Explanation acknowledged", context=data)
            return redirect("classroom-quiz", session_id=session.id)
        session.state_data = data
        session.save(update_fields=["state_data"])
        return redirect("classroom-explain", session_id=session.id)


class QuizView(LoginRequiredMixin, View):
    template_name = "classroom/quiz.html"

    def get(self, request, session_id):
        session, response = get_session(request, session_id, (State.QUIZ, State.SCORE))
        if response:
            return response
        questions = ensure_quiz(session)
        if session.state == State.SCORE:
            return render(request, self.template_name, {"session": session, "score": session.score, "finished": True})
        current = int((session.state_data or {}).get("quiz_index", 0))
        current = min(current, len(questions) - 1)
        return render(
            request,
            self.template_name,
            {"session": session, "questions": questions, "current": current, "question": questions[current], "finished": False},
        )

    def post(self, request, session_id):
        session, response = get_session(request, session_id, (State.QUIZ, State.SCORE))
        if response:
            return response
        questions = ensure_quiz(session)
        if session.state == State.SCORE and request.POST.get("action") == "homework":
            ensure_homework(session)
            advance(session, State.HW_ASSIGN, actor=request.user, note="Homework prepared")
            return redirect("classroom-homework", session_id=session.id)

        action = request.POST.get("action")
        if action == "answer":
            current = int((session.state_data or {}).get("quiz_index", 0))
            if current < len(questions):
                question = questions[current]
                answer_index = int(request.POST.get("answer", -1))
                QuizAnswer.objects.create(
                    question=question,
                    answer_index=answer_index,
                    answer_text=request.POST.get("answer_text", ""),
                    is_correct=answer_index == question.correct_index,
                    spoken=request.POST.get("spoken") == "1",
                )
                data = dict(session.state_data or {})
                data["quiz_index"] = current + 1
                session.state_data = data
                session.save(update_fields=["state_data"])
        elif action == "finish":
            answers = [
                {
                    "is_correct": answer.is_correct,
                    "answer_text": answer.answer_text,
                }
                for question in questions
                for answer in question.answers.all()
            ]
            graded = get_service("llm").score_quiz(
                answers,
                [{"concept": question.concept} for question in questions],
                request.POST.get("explanation", ""),
                session.chapter.structure_json.get("key_terms", []),
            )
            Score.objects.update_or_create(
                session=session,
                defaults={
                    **{key: graded[key] for key in ("concept", "vocabulary", "own_words", "total")},
                    "missed_concepts": graded["missed_concepts"],
                    "explanation": graded["explanation"],
                },
            )
            advance(session, State.SCORE, actor=request.user, note="Quiz scored", force=len(answers) < 3)
            return redirect("classroom-quiz", session_id=session.id)
        return redirect("classroom-quiz", session_id=session.id)


class RecallView(LoginRequiredMixin, View):
    template_name = "classroom/recall.html"

    def unlock(self, request, session, progress):
        if session.state == State.CORRECT:
            progress.phase = RecallProgress.Phase.DONE
            progress.unlocked_at = timezone.now()
            progress.save(update_fields=["phase", "unlocked_at"])
            advance(session, State.EXPLAIN, actor=request.user, note="3-2-1 recall lock completed")

    def get(self, request, session_id):
        session, response = get_session(request, session_id, (State.CORRECT, State.EXPLAIN))
        if response:
            return response
        progress = session.recall_progress
        if progress.is_complete:
            self.unlock(request, session, progress)
            return redirect("classroom-explain", session_id=session.id)
        ideas = ["Sunlight is the energy", "Leaves make sugar", "Water and air are the ingredients"]
        return render(request, self.template_name, {"session": session, "progress": progress, "ideas": ideas, "feedback": None})

    def post(self, request, session_id):
        session, response = get_session(request, session_id, (State.CORRECT, State.EXPLAIN))
        if response:
            return response
        progress = session.recall_progress
        if progress.is_complete:
            self.unlock(request, session, progress)
            return redirect("classroom-explain", session_id=session.id)
        action = request.POST.get("action")
        feedback = None
        if action == "read_done":
            progress.read_count = min(3, progress.read_count + 1)
            progress.phase = RecallProgress.Phase.BLUR if progress.read_count >= 3 else RecallProgress.Phase.READ
            progress.record("read", {"round": progress.read_count})
            progress.save(update_fields=["read_count", "phase"])
        elif action == "ack_blur":
            progress.phase = RecallProgress.Phase.EXPLAIN
            progress.save(update_fields=["phase"])
        elif action in {"explain_done", "summary_done"}:
            transcript = request.POST.get("transcript", "")
            result = get_service("llm").check_recall(
                transcript,
                key_ideas=["sunlight is the energy", "leaves make sugar", "water and air are the ingredients"],
                key_terms=session.chapter.structure_json.get("key_terms", []),
                language=session.chapter.language,
            )
            feedback = result["feedback"]
            if result["passed"]:
                if action == "explain_done":
                    progress.blind_count = min(2, progress.blind_count + 1)
                    progress.phase = RecallProgress.Phase.SUMMARY if progress.blind_count >= 2 else RecallProgress.Phase.EXPLAIN
                else:
                    progress.summary_passed = True
                progress.record(action, result)
                progress.save(update_fields=["blind_count", "phase", "summary_passed"])
            if progress.is_complete:
                self.unlock(request, session, progress)
                return redirect("classroom-explain", session_id=session.id)
        ideas = ["Sunlight is the energy", "Leaves make sugar", "Water and air are the ingredients"]
        return render(request, self.template_name, {"session": session, "progress": progress, "ideas": ideas, "feedback": feedback})


class HomeworkView(LoginRequiredMixin, View):
    template_name = "classroom/homework.html"

    def get(self, request, session_id):
        session, response = get_session(request, session_id, (State.HW_ASSIGN, State.HW_CHECK))
        if response:
            return response
        homework = ensure_homework(session) if session.state == State.HW_ASSIGN else session.homework
        submission = homework.submissions.order_by("-id").first()
        if session.state == State.HW_ASSIGN and submission:
            create_revision_tasks(session)
            advance(session, State.NEXT_REV, actor=request.user, note="2-7-30 plan created")
            return redirect("revise")
        return render(request, self.template_name, {"session": session, "homework": homework, "submission": submission})

    def post(self, request, session_id):
        session, response = get_session(request, session_id, (State.HW_ASSIGN, State.HW_CHECK))
        if response:
            return response
        action = request.POST.get("action")
        if action in {"to_revision", "submit_hw"}:
            if action == "submit_hw":
                homework = session.homework
                image = request.FILES.get("homework_image")
                graded = get_service("vision").grade(image, homework.questions, session.chapter.language)
                HomeworkSubmission.objects.create(
                    homework=homework,
                    image=image,
                    graded_json=graded,
                    spoken_feedback=graded["spoken_feedback"],
                )
                for error in graded["errors"]:
                    word = error.get("word")
                    if word:
                        record_word_event(session, None, word, error.get("heard", word), False, attempt_no=1, source="mock")
            create_revision_tasks(session)
            advance(session, State.NEXT_REV, actor=request.user, note="2-7-30 plan created")
            return redirect("revise")
        if action == "to_test" and session.state == State.HW_CHECK:
            advance(session, State.CH_TEST, actor=request.user, note="Homework checked")
            return redirect("classroom-test", session_id=session.id)
        return redirect("classroom-homework", session_id=session.id)


class ReviseView(LoginRequiredMixin, View):
    template_name = "classroom/revise.html"

    def get(self, request):
        tasks = due_tasks_for(request.user)
        all_tasks = RevisionTask.objects.filter(user=request.user).order_by("due_day_index", "id")
        session = Session.objects.filter(user=request.user, state__in=[State.NEXT_REV, State.HW_CHECK]).order_by("-id").first()
        exam_mode = bool((session.state_data or {}).get("exam_mode")) if session else False
        voice_language = session.chapter.language if session else request.user.language
        return render(
            request,
            self.template_name,
            {
                "tasks": tasks,
                "all_tasks": all_tasks,
                "demo_mode": settings.DEMO_MODE,
                "session": session,
                "exam_mode": exam_mode,
                "voice_prompt": session.voice_prompt if session else step_prompt(10, request.user.language),
                "voice_language": voice_language,
            },
        )

    def post(self, request):
        action = request.POST.get("action")
        if action == "next_day" and settings.DEMO_MODE:
            advance_demo_day(1)
            return redirect("revise")
        if action == "complete_task":
            task = get_object_or_404(RevisionTask, id=request.POST.get("task_id"), user=request.user)
            complete_task(task, request.POST.get("transcript", ""))
            return redirect("revise")
        if action == "exam_mode":
            session = Session.objects.filter(user=request.user, state__in=[State.HW_ASSIGN, State.NEXT_REV]).order_by("-id").first()
            if session:
                data = dict(session.state_data or {})
                data["exam_mode"] = not data.get("exam_mode", False)
                session.state_data = data
                session.save(update_fields=["state_data"])
                if data["exam_mode"]:
                    create_revision_tasks(session, exam_mode=True, reason="Exam mode: 1-4-7 crunch revision")
            return redirect("revise")
        if action == "next_session":
            session = Session.objects.filter(user=request.user, state=State.NEXT_REV).order_by("-id").first()
            if session:
                advance(session, State.HW_CHECK, actor=request.user, note="Started next session")
                return redirect("classroom-homework", session_id=session.id)
        return redirect("revise")


class TestView(LoginRequiredMixin, View):
    template_name = "classroom/test.html"

    def get(self, request, session_id):
        session, response = get_session(request, session_id, (State.CH_TEST, State.FINAL_EXAM))
        if response:
            return response
        test = ensure_test(session) if session.state == State.CH_TEST else None
        current = int((session.state_data or {}).get("test_index", 0))
        current = min(current, len(test.questions) - 1) if test else 0
        passed_count = fsm.all_chapters_passed(request.user)
        total_count = Session.objects.filter(user=request.user).values("chapter_id").distinct().count()
        final_exam = FinalExam.objects.filter(user=request.user).order_by("-id").first()
        return render(
            request,
            self.template_name,
            {
                "session": session,
                "test": test,
                "current": current,
                "question": test.questions[current] if test and test.questions else None,
                "result": test if test and test.ended_at else None,
                "passed_count": sum(1 for row in ChapterTest.objects.filter(user=request.user, passed=True).values("chapter_id").distinct()),
                "total_count": total_count,
                "all_passed": passed_count,
                "final_exam": final_exam,
                "chapter_results": ChapterTest.objects.filter(user=request.user).order_by("chapter_id", "-id"),
            },
        )

    def post(self, request, session_id):
        session, response = get_session(request, session_id, (State.CH_TEST,))
        if response:
            return response
        test = ensure_test(session)
        action = request.POST.get("action")
        if action == "answer":
            answers = list(test.answers or [])
            index = int(request.POST.get("index", 0))
            question = test.questions[index] if index < len(test.questions) else None
            if question:
                while len(answers) <= index:
                    answers.append(None)
                answers[index] = int(request.POST.get("answer", -1))
                test.answers = answers
                test.save(update_fields=["answers"])
                data = dict(session.state_data or {})
                data["test_index"] = min(index + 1, len(test.questions) - 1)
                session.state_data = data
                session.save(update_fields=["state_data"])
        elif action == "finish":
            correct = 0
            for index, question in enumerate(test.questions):
                answer = (test.answers or [])[index] if index < len(test.answers or []) else -1
                if answer == question.get("correct_index"):
                    correct += 1
            test.score_percent = round(correct / max(1, len(test.questions)) * 100)
            test.passed = test.score_percent >= test.pass_mark
            test.ended_at = timezone.now()
            test.save(update_fields=["score_percent", "passed", "ended_at"])
            if test.passed and all_chapters_passed(request.user):
                passed_total = ChapterTest.objects.filter(user=request.user, passed=True).values("chapter_id").distinct().count()
                FinalExam.objects.update_or_create(
                    user=request.user,
                    defaults={"chapters_passed": passed_total, "unlocked": True},
                )
                advance(session, State.FINAL_EXAM, actor=request.user, note="Chapter passed and final exam unlocked")
            elif test.passed:
                revision = session.state_data or {}
                revision["exam_mode"] = True
                session.state_data = revision
                session.save(update_fields=["state_data"])
                create_revision_tasks(session, exam_mode=True, reason="Chapter passed; exam crunch revision added")
        return redirect("classroom-test", session_id=session.id)
