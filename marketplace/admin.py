from django.contrib import admin

from .models import Course, CourseChapter, Purchase, Sponsorship

admin.site.register(Course)
admin.site.register(CourseChapter)
admin.site.register(Purchase)
admin.site.register(Sponsorship)
