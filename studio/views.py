from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.views import View

from accounts.models import User
from marketplace.models import Course, CourseChapter

from .models import Payout, PayoutMethod, TutorNotification, earnings_for_tutor
from .services import assign_interventions, recompute_heatmap, studio_dashboard_data


class TutorRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not (request.user.is_tutor() or request.user.is_staff):
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)


class StudioDashboardView(TutorRequiredMixin, View):
    template_name = "studio/dashboard.html"

    def get(self, request):
        data = studio_dashboard_data(request.user)
        if data["chapter"]:
            data["heatmap"] = list(data["chapter"].struggle_stats.order_by("-slip_rate", "word"))
        return render(request, self.template_name, {"studio": True, **data})

    def post(self, request):
        if request.POST.get("action") == "run_ai_action":
            chapter_id = request.POST.get("chapter_id")
            from chapters.models import Chapter

            chapter = Chapter.objects.filter(id=chapter_id, owner=request.user).first()
            if chapter:
                recompute_heatmap(chapter)
                assign_interventions(chapter)
        return redirect("studio-dashboard")


class StudioCoursesView(TutorRequiredMixin, View):
    template_name = "studio/courses.html"

    def get(self, request):
        return render(request, self.template_name, {"studio": True, "courses": request.user.courses.all()})


class CourseWizardView(TutorRequiredMixin, View):
    template_name = "studio/course_new.html"

    def get(self, request):
        return render(request, self.template_name, {"studio": True})

    def post(self, request):
        uploaded = [upload for upload in request.FILES.getlist("notes") if upload]
        course = Course.objects.create(
            tutor=request.user,
            title=request.POST.get("title", "New course"),
            description=request.POST.get("description", ""),
            class_level=int(request.POST.get("class_level") or 5),
            subject=request.POST.get("subject", "Science"),
            languages=[request.POST.get("language", "en")],
            price_per_chapter=Decimal(request.POST.get("price_per_chapter") or "149"),
            full_course_price=Decimal(request.POST.get("full_course_price") or "999"),
            status=Course.Status.PUBLISHED if request.POST.get("publish") else Course.Status.DRAFT,
        )
        titles = [f"Chapter {index + 1}" for index in range(max(len(uploaded), 1))]
        if uploaded:
            titles = [
                upload.name.rsplit(".", 1)[0].replace("-", " ").title() for upload in uploaded
            ]
        for index, title in enumerate(titles, start=1):
            CourseChapter.objects.create(
                course=course,
                index=index,
                title=title,
                price=course.price_per_chapter,
                is_preview=index == 1,
                text=f"{title}\n\n{course.description}\nKey: photosynthesis, chlorophyll, stomata",
            )
        return redirect("studio-courses")


class EarningsView(TutorRequiredMixin, View):
    template_name = "studio/earnings.html"

    def get(self, request):
        method = PayoutMethod.objects.filter(tutor=request.user).first()
        return render(
            request,
            self.template_name,
            {
                "studio": True,
                "earnings": earnings_for_tutor(request.user),
                "method": method,
                "payouts": request.user.payouts.order_by("-requested_at"),
            },
        )

    def post(self, request):
        action = request.POST.get("action")
        if action == "save_method":
            PayoutMethod.objects.update_or_create(
                tutor=request.user,
                defaults={
                    "upi_id": request.POST.get("upi_id", ""),
                    "bank_name": request.POST.get("bank_name", ""),
                    "account_last4": request.POST.get("account_last4", "")[-4:],
                    "is_default": True,
                },
            )
        elif action == "withdraw":
            earnings = earnings_for_tutor(request.user)
            available = earnings["tutor_share"] - earnings["paid_out"]
            amount = min(available, Decimal(request.POST.get("amount") or str(available)))
            if amount > 0:
                method = PayoutMethod.objects.filter(tutor=request.user).first()
                Payout.objects.create(
                    tutor=request.user,
                    amount=amount,
                    method=method.upi_id if method else "UPI",
                    reference=f"PAYOUT{request.user.id}{Payout.objects.count() + 1}",
                )
        return redirect("studio-earnings")
