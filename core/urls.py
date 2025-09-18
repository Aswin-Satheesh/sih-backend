
# studentrisk/urls.py
from django.contrib import admin
from django.urls import path
from .views import api_login,api_dashboard,api_logout,forgot_password,verify_otp_and_reset
from ml.views import *

urlpatterns = [

    path('login/', api_login, name='api_login'),
    path("logout/", api_logout, name="api_logout"),
    path('dashboard/',api_dashboard, name='api_dashboard'),
    path("forgot-password/", forgot_password, name="forgot-password"),
    path("verify-otp/",verify_otp_and_reset, name="verify-otp"),
    path("students/<int:pk>/",GetAllStudents.as_view(),name="students"),
    path("classroom/<int:pk>/students/count/", GetStudentsCount.as_view(), name="get_students_count"),
]

