# couns/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CounselorDashboardViewSet, CounselingSessionViewSet,
    SessionRequestViewSet
)

router = DefaultRouter()
router.register(r'counselor-dashboard', CounselorDashboardViewSet, basename='counselor-dashboard')
router.register(r'counseling-sessions', CounselingSessionViewSet, basename='counseling-sessions')
router.register(r'session-requests', SessionRequestViewSet, basename='session-requests')

urlpatterns = [
    path("", include(router.urls)),
]