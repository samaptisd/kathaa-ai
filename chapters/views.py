from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.views import View

from classroom.fsm import advance, start_session
from classroom.models import Session, State, step_prompt
from core.services import get_service

from .models import Chapter
from .services import (
    UploadValidationError,
    create_chapter_from_upload,
    sync_chapter_words,
)


class UploadView(LoginRequiredMixin, View):
    template_name = "chapters/upload.html"

    def upload_context(self, request, **extra):
        context = {
            "step": "upload",
            "voice_prompt": step_prompt(1, request.user.language),
            "voice_language": request.user.language,
        }
        context.update(extra)
        return context

    def get(self, request):
        return render(request, self.template_name, self.upload_context(request))

    def post(self, request):
        if request.POST.get("start_session"):
            session = Session.objects.filter(chapter_id=request.POST.get("chapter_id"), user=request.user).first()
            if session:
                advance(session, State.READ, actor=request.user)
                return redirect("classroom-read", session_id=session.id)
            return redirect("home")

        if request.POST.get("save_text"):
            chapter = Chapter.objects.filter(id=request.POST.get("chapter_id"), owner=request.user).first()
            if chapter:
                sync_chapter_words(chapter, request.POST.get("extracted_text", ""))
                return self.render_setup(request, chapter)
            return redirect("upload")

        upload = request.FILES.get("chapter_file")
        try:
            chapter = create_chapter_from_upload(
                request.user,
                upload,
                title=request.POST.get("title") or None,
                language=request.POST.get("language") or None,
                subject=request.POST.get("subject") or None,
                class_level=request.POST.get("class_level") or None,
            )
        except UploadValidationError as error:
            return render(request, self.template_name, self.upload_context(request, error=str(error)))
        start_session(chapter, request.user)
        return self.render_setup(request, chapter)

    def render_setup(self, request, chapter):
        session = Session.objects.filter(chapter=chapter, user=request.user).order_by("-id").first()
        greeting = get_service("tts").greeting(chapter.title, chapter.est_minutes, chapter.language)
        from core.utils import estimate_study_minutes

        structure = chapter.structure_json or {}
        study = estimate_study_minutes(chapter.word_count, chapter.class_level, max(1, len(structure.get("key_terms", [])) // 2))
        return render(
            request,
            self.template_name,
            {
                "step": "setup",
                "chapter": chapter,
                "session": session,
                "voice_language": chapter.language,
                "analysis_prompt": step_prompt(2, chapter.language),
                "study": study,
                "greeting": greeting,
                "structure": structure,
            },
        )
