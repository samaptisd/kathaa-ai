from django.contrib import admin

from .models import SharingInvite, SponsorProfile, TutorProfile, User, UserSettings

admin.site.register(User)
admin.site.register(TutorProfile)
admin.site.register(SponsorProfile)
admin.site.register(UserSettings)
admin.site.register(SharingInvite)
