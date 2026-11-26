from django.contrib import admin

from .models import Payout, PayoutMethod, TutorNotification, WordStruggleStat

admin.site.register(WordStruggleStat)
admin.site.register(PayoutMethod)
admin.site.register(Payout)
admin.site.register(TutorNotification)
