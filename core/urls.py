from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    api_login, api_logout,
    forgot_password, verify_otp_and_reset,
    MarkViewSet, AssignmentViewSet,
    AttendanceViewSet, FeesViewSet,
)

from ml.views import GetAllStudents, GetStudentsCount

# Create a router for all ViewSets
router = DefaultRouter()
router.register(r'marks', MarkViewSet, basename="marks")
router.register(r'assignments', AssignmentViewSet, basename="assignments")
router.register(r'attendance', AttendanceViewSet, basename="attendance")
router.register(r'fees', FeesViewSet, basename="fees")

urlpatterns = [
    # Auth & Dashboard
    path('login/', api_login, name='api_login'),
    path("logout/", api_logout, name="api_logout"),
    path("forgot-password/", forgot_password, name="forgot-password"),
    path("verify-otp/", verify_otp_and_reset, name="verify-otp"),

    # Student APIs
    path("students/<int:pk>/", GetAllStudents.as_view(), name="students"),
    path("classroom/<int:pk>/students/count/", GetStudentsCount.as_view(), name="get_students_count"),

    # All router-generated APIs
    path("", include(router.urls)),
]
