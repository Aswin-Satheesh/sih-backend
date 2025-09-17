from django.urls import path
from . import views

urlpatterns = [
    path("classrooms/", views.teacher_classrooms, name="teacher-classrooms"),
    path("classrooms/<int:classroom_id>/students/", views.classroom_students, name="classroom-students"),
]
