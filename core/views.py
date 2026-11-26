from urllib.parse import urlparse

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import redirect, render
from django.views import View

from accounts.models import SharingInvite, User, UserSettings
from chapters.models import Chapter
from classroom.models import FinalExam, Session
from marketplace.models import Course, CourseChapter
from memory.models import MistakeLedger
from memory.services import due_tasks_for


def landing(request):
    return render(request, "public/landing.html")


@login_required
def home(request):
    sessions = Session.objects.filter(user=request.user).select_related("chapter").order_by("-started_at")
    continue_session = sessions.filter(ended_at__isnull=True).order_by("-id").first()
    due = due_tasks_for(request.user)
    mistake_qs = MistakeLedger.objects.filter(user=request.user)
    mistakes = mistake_qs.order_by("-slip_count")[:8]
    word_count = mistake_qs.count()
    fixed_count = mistake_qs.filter(status=MistakeLedger.Status.FIXED).count()
    owned_chapters = Chapter.objects.filter(owner=request.user)
    purchased_references = []
    if request.user.role == User.Role.STUDENT:
        purchases = request.user.purchases.filter(status="paid")
        purchased_references = [str(item.id) for item in CourseChapter.objects.filter(course__purchases__in=purchases)]
    chapters = Chapter.objects.filter(Q(owner=request.user) | Q(source_reference__in=purchased_references)).distinct().order_by("-created_at")
    notes = Course.objects.filter(status=Course.Status.PUBLISHED).exclude(tutor=request.user).order_by("-created_at")[:3]
    final_exam = FinalExam.objects.filter(user=request.user).order_by("-id").first()
    return render(
        request,
        "student/home.html",
        {
            "sessions": sessions,
            "continue_session": continue_session,
            "due": due,
            "mistakes": mistakes,
            "word_count": word_count,
            "fixed_count": fixed_count,
            "chapters": chapters,
            "owned_chapters": owned_chapters,
            "notes": notes,
            "final_exam": final_exam,
        },
    )


class SettingsView(View):
    template_name = "settings/settings.html"

    def get(self, request):
        if not request.user.is_authenticated:
            return redirect("/auth/")
        prefs, _ = UserSettings.objects.get_or_create(user=request.user)
        return render(request, self.template_name, {"prefs": prefs, "invites": request.user.sharing_invites.all()})

    def post(self, request):
        if not request.user.is_authenticated:
            return redirect("/auth/")
        prefs, _ = UserSettings.objects.get_or_create(user=request.user)
        action = request.POST.get("action")
        if action == "invite":
            SharingInvite.objects.create(
                owner=request.user,
                email=request.POST.get("email", "").strip(),
                phone=request.POST.get("phone", "").strip(),
            )
            return redirect("settings")
        theme = request.POST.get("theme", prefs.theme)
        prefs.theme = theme if theme in UserSettings.Theme.values else UserSettings.Theme.BLACK
        prefs.voice_language = request.POST.get("voice_language", prefs.voice_language)
        prefs.ui_language = request.POST.get("ui_language", prefs.ui_language)
        prefs.dyslexia_font = "dyslexia_font" in request.POST
        prefs.cream_tint = "cream_tint" in request.POST
        prefs.syllables = "syllables" in request.POST
        prefs.karaoke = "karaoke" in request.POST
        prefs.text_size = int(request.POST.get("text_size", prefs.text_size))
        prefs.save()
        request.user.language = prefs.ui_language
        request.user.save(update_fields=["language"])
        return redirect("settings")


def set_theme(request):
    if request.method != "POST":
        return redirect("/")
    theme = request.POST.get("theme", UserSettings.Theme.BLACK)
    if theme not in UserSettings.Theme.values:
        theme = UserSettings.Theme.BLACK
    referer = request.META.get("HTTP_REFERER", "/")
    target = referer if urlparse(referer).netloc in ("", request.get_host()) else "/"
    response = redirect(target)
    response.set_cookie("kathaa_theme", theme, max_age=60 * 60 * 24 * 365, samesite="Lax")
    if request.user.is_authenticated:
        prefs, _ = UserSettings.objects.get_or_create(user=request.user)
        prefs.theme = theme
        prefs.save(update_fields=["theme", "updated_at"])
    return response


@login_required
def delete_my_data(request):
    if request.method != "POST":
        return redirect("settings")
    user = request.user
    Session.objects.filter(user=user).delete()
    MistakeLedger.objects.filter(user=user).delete()
    user.revision_tasks.all().delete()
    user.purchases.all().delete()
    user.kathaa_settings.delete()
    logout(request)
    user.delete()
    return redirect("landing")
