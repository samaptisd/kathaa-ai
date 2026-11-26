import re

from django import forms

from .models import User

PHONE_RE = re.compile(r"^[+\d][\d\s-]{6,18}$")


class SignUpForm(forms.ModelForm):
    identifier = forms.CharField(label="Phone or email", max_length=150)
    password = forms.CharField(label="Password", widget=forms.PasswordInput, min_length=6)
    role = forms.ChoiceField(choices=[("student", "Student"), ("tutor", "Tutor"), ("sponsor", "School / NGO")])
    voice_language = forms.ChoiceField(choices=User.Language.choices, initial=User.Language.EN)

    class Meta:
        model = User
        fields = ["role", "language", "class_level"]

    def clean_identifier(self):
        value = self.cleaned_data["identifier"].strip()
        if "@" in value:
            if User.objects.filter(email__iexact=value).exists():
                raise forms.ValidationError("This email is already registered.")
            self.cleaned_data["email"] = value
        else:
            if not PHONE_RE.match(value):
                raise forms.ValidationError("Enter a valid phone number or email.")
            if User.objects.filter(phone__iexact=value).exists():
                raise forms.ValidationError("This phone number is already registered.")
            self.cleaned_data["phone"] = value
            self.cleaned_data["email"] = ""
        return value

    def save(self, commit=True):
        user = super().save(commit=False)
        identifier = self.cleaned_data["identifier"]
        user.username = identifier
        user.email = self.cleaned_data.get("email", "")
        user.phone = self.cleaned_data.get("phone", "") or None
        user.set_password(self.cleaned_data["password"])
        user.language = self.cleaned_data.get("voice_language", "en")
        if commit:
            user.save()
            from .models import UserSettings

            UserSettings.objects.create(
                user=user,
                voice_language=user.language,
                ui_language=user.language,
            )
        return user
