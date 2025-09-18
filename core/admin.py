# from django.contrib import admin

# from .models import *

# admin.site.register(ClassRoom)
# # admin.site.register(Student)
# admin.site.register(Subject)
# # admin.site.register(Teacher)

# from django.contrib import admin
# from .models import Teacher, Student, ClassRoom, Subject

# @admin.register(Student)
# class StudentAdmin(admin.ModelAdmin):
#     list_display = ("user", "roll_number")
#     search_fields = ("user__username", "user__email", "roll_number")

# @admin.register(Teacher)
# class TeacherAdmin(admin.ModelAdmin):
#     list_display = ("user", "degree", "date_joined_college")
#     search_fields = ("user__username", "user__email", "degree")

# admin.site.register(ClassRoom)
# admin.site.register(Subject)

from django.contrib import admin
from .models import *

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("user", "roll_number")
    search_fields = ("user__username", "user__email", "roll_number")

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("user", "degree", "date_joined_college")
    search_fields = ("user__username", "user__email", "degree")

admin.site.register(ClassRoom)
admin.site.register(Subject)
admin.site.register(User)
admin.site.register(Fee)
admin.site.register(Mark)