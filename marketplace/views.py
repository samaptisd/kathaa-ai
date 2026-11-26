import json

from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from core.services.payments import get_payment_service

from .models import Course, CourseChapter, Purchase, Sponsorship
from .services import catalogue_courses, create_purchase_intent, mark_purchase_paid


class MarketplaceView(View):
    template_name = "marketplace/list.html"

    def get(self, request):
        filters = {
            "q": request.GET.get("q", ""),
            "class_level": request.GET.get("class_level", ""),
            "subject": request.GET.get("subject", ""),
            "language": request.GET.get("language", ""),
        }
        courses = catalogue_courses(filters)
        return render(
            request,
            self.template_name,
            {"courses": courses, "filters": filters, "subjects": ["Science", "Maths", "Geography", "English"]},
        )


class CourseDetailView(LoginRequiredMixin, View):
    template_name = "marketplace/detail.html"

    def get(self, request, course_id):
        course = get_object_or_404(Course, id=course_id, status=Course.Status.PUBLISHED)
        return render(request, self.template_name, {"course": course, "chapters": course.chapters.all()})

    def post(self, request, course_id):
        course = get_object_or_404(Course, id=course_id, status=Course.Status.PUBLISHED)
        action = request.POST.get("action")
        if action == "sponsor":
            Sponsorship.objects.create(
                sponsor=request.user,
                course=course,
                amount=course.price_per_chapter,
                seats=max(1, int(request.POST.get("seats") or 1)),
                status=Sponsorship.Status.ACTIVE,
            )
            return redirect("market-course", course_id=course.id)

        course_chapter = None
        if request.POST.get("scope") == "chapter":
            course_chapter = get_object_or_404(CourseChapter, id=request.POST.get("chapter_id"), course=course)
        try:
            purchase, order = create_purchase_intent(request.user, course=None if course_chapter else course, course_chapter=course_chapter)
        except ValueError as error:
            return render(request, self.template_name, {"course": course, "chapters": course.chapters.all(), "error": str(error)})
        return render(
            request,
            self.template_name,
            {
                "course": course,
                "chapters": course.chapters.all(),
                "purchase": purchase,
                "order": order,
                "razorpay_key": settings.RAZORPAY_KEY_ID,
            },
        )


class PurchaseSuccessView(LoginRequiredMixin, View):
    def post(self, request, purchase_id):
        purchase = get_object_or_404(Purchase, id=purchase_id, user=request.user)
        try:
            mark_purchase_paid(
                purchase,
                request.POST.get("razorpay_payment_id", "mock_payment"),
                request.POST.get("razorpay_signature", ""),
            )
        except ValueError as error:
            return JsonResponse({"error": str(error)}, status=400)
        return redirect("home")


@csrf_exempt
def razorpay_webhook(request):
    if request.method != "POST":
        return JsonResponse({"error": "method not allowed"}, status=405)
    signature = request.headers.get("X-Razorpay-Signature", "")
    if not get_payment_service().verify_webhook(request.body, signature):
        return JsonResponse({"error": "invalid signature"}, status=400)
    try:
        payload = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid payload"}, status=400)
    event = payload.get("event", "")
    if event not in {"payment.captured", "order.paid", "payment.authorized"}:
        return JsonResponse({"received": True, "ignored": True})
    entity = payload.get("payload", {}).get("payment", {}).get("entity", {})
    order_id = entity.get("order_id") or payload.get("payload", {}).get("order", {}).get("entity", {}).get("id")
    purchase = Purchase.objects.filter(razorpay_order_id=order_id).first()
    if not purchase:
        return JsonResponse({"received": True, "ignored": True})
    try:
        mark_purchase_paid(purchase, entity.get("id", ""), entity.get("signature", ""))
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)
    return JsonResponse({"received": True, "unlocked": True})
