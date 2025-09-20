# couns/views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.db.models import Q
from django.utils import timezone
from datetime import datetime, timedelta
from core.authentication import IsAuthenticated # Your custom auth class
from .permissions import IsCounselor
from core.models import Student, ClassRoom
from .models import Counselor
from .models import (
    CounselingSession, SessionRequest, SessionNote, StudentRiskProfile,
)
from .serializers import (
    CounselingSessionSerializer, SessionRequestSerializer, SessionNoteSerializer,
    StudentDetailSerializer, StudentRiskProfileSerializer
)


class CounselorDashboardViewSet(viewsets.ViewSet):
    authentication_classes = [IsAuthenticated]
    permission_classes = [IsCounselor | IsAdminUser]
    
    def get_counselor_profile(self):
        try:
            return self.request.user.counselor
        except Counselor.DoesNotExist:
            return None
            
    @action(detail=False, methods=['get'])
    def overview(self, request):
        counselor = self.get_counselor_profile()
        if not counselor:
            return Response({"error": "Counselor profile not found"}, status=status.HTTP_404_NOT_FOUND)
        
        today = timezone.now().date()
        sessions = CounselingSession.objects.filter(counselor=counselor)
        
        today_sessions_count = sessions.filter(scheduled_date=today).count()
        upcoming_sessions_count = sessions.filter(
            scheduled_date__gt=today, status='scheduled'
        ).count()
        completed_sessions_count = sessions.filter(status='completed').count()
        
        pending_requests_count = SessionRequest.objects.filter(
            counselor=counselor, status='pending'
        ).count()
        
        return Response({
            'counselor': {
                'name': counselor.user.get_full_name(),
                'title': 'Senior Counselor',
                'email': counselor.user.email,
            },
            'statistics': {
                'today_sessions': today_sessions_count,
                'upcoming_sessions': upcoming_sessions_count,
                'completed_sessions': completed_sessions_count,
                'pending_requests': pending_requests_count,
            },
        })

class CounselingSessionViewSet(viewsets.ModelViewSet):
    authentication_classes = [IsAuthenticated]
    permission_classes = [IsCounselor | IsAdminUser]
    serializer_class = CounselingSessionSerializer
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return CounselingSession.objects.all()
        try:
            counselor = self.request.user.counselor
            return CounselingSession.objects.filter(counselor=counselor)
        except Counselor.DoesNotExist:
            return CounselingSession.objects.none()

    def perform_create(self, serializer):
        counselor_profile = self.request.user.counselor
        serializer.save(counselor=counselor_profile)


class SessionRequestViewSet(viewsets.ModelViewSet):
    authentication_classes = [IsAuthenticated]
    permission_classes = [IsCounselor | IsAdminUser]
    serializer_class = SessionRequestSerializer
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return SessionRequest.objects.all()
        try:
            counselor = self.request.user.counselor
            return SessionRequest.objects.filter(counselor=counselor)
        except Counselor.DoesNotExist:
            return SessionRequest.objects.none()

    def perform_create(self, serializer):
        counselor_profile = self.request.user.counselor
        serializer.save(counselor=counselor_profile)