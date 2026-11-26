from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render
from django.views import View

from .forms import SignUpForm
from .models import User


class AuthView(View):
    template_name = "accounts/auth.html"

    def get(self, request):
        mode = "signup" if request.GET.get("mode") == "signup" else "signin"
        return render(
            request,
            self.template_name,
            {"mode": mode, "login_form": AuthenticationForm(), "form": SignUpForm()},
        )

    def post(self, request):
        if request.POST.get("mode") == "signup":
            form = SignUpForm(request.POST)
            if form.is_valid():
                user = form.save()
                login(request, user, backend="accounts.backends.EmailOrPhoneBackend")
                return redirect("/studio/" if user.role == User.Role.TUTOR else "/home/")
            return render(request, self.template_name, {"mode": "signup", "login_form": AuthenticationForm(), "form": form})

        login_form = AuthenticationForm(request, data=request.POST)
        if login_form.is_valid():
            user = authenticate(
                request,
                username=login_form.cleaned_data["username"],
                password=login_form.cleaned_data["password"],
            )
            if user:
                login(request, user)
                return redirect("/studio/" if user.role == User.Role.TUTOR else "/home/")
        return render(request, self.template_name, {"mode": "signin", "login_form": login_form, "form": SignUpForm()})


class SignUpView(View):
    template_name = "accounts/auth.html"

    def get(self, request):
        return render(request, self.template_name, {"form": SignUpForm(), "mode": "signup"})

    def post(self, request):
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend="accounts.backends.EmailOrPhoneBackend")
            return redirect(self.next_url(user))
        return render(request, self.template_name, {"form": form, "mode": "signup"})

    def next_url(self, user):
        if user.role == User.Role.TUTOR:
            return "/studio/"
        if user.role == User.Role.SPONSOR:
            return "/home/"
        return "/home/"


def dashboard_redirect(request):
    user = request.user
    if user.role == User.Role.TUTOR:
        return redirect("/studio/")
    return redirect("/home/")
