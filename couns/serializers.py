# couns/serializers.py
from rest_framework import serializers
from .models import CounselingSession, SessionRequest, SessionNote, StudentRiskProfile
from core.models import Student, User, ClassRoom, Counselor, Subject # Import from core app
from django.utils import timezone
from datetime import datetime, timedelta


class StudentDetailSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    avatar = serializers.SerializerMethodField()
    phone = serializers.CharField(source='phone', read_only=True)
    department = serializers.CharField(source='classroom.classname', read_only=True)
    risk_level = serializers.SerializerMethodField()
    id = serializers.CharField(source='roll_number', read_only=True)
    
    class Meta:
        model = Student
        fields = ['id', 'name', 'email', 'roll_number', 'phone', 'department', 'risk_level', 'avatar']
    
    def get_avatar(self, obj):
        if obj.user and obj.user.first_name and obj.user.last_name:
            return f"{obj.user.first_name[0]}{obj.user.last_name[0]}".upper()
        return "ST"

    def get_risk_level(self, obj):
        try:
            return obj.risk_profile.get_current_risk_level_display().lower()
        except StudentRiskProfile.DoesNotExist:
            return 'low'

class CounselingSessionSerializer(serializers.ModelSerializer):
    student = StudentDetailSerializer(read_only=True)
    student_id = serializers.PrimaryKeyRelatedField(
        queryset=Student.objects.all(),
        source='student',
        write_only=True
    )
    
    counselor_name = serializers.CharField(source='counselor.user.get_full_name', read_only=True)
    
    date = serializers.CharField(source='scheduled_date', read_only=True)
    time = serializers.CharField(source='scheduled_time', read_only=True)
    type = serializers.CharField(source='session_type', read_only=True)
    
    class Meta:
        model = CounselingSession
        fields = [
            'id', 'student', 'student_id', 'counselor_name',
            'date', 'time', 'duration', 'type', 'status', 'priority', 'reason', 'notes',
            'student_feedback_rating', 'student_feedback_comment',
            'meeting_link', 'meeting_password',
            'created_at', 'updated_at', 'started_at', 'ended_at'
        ]

    def create(self, validated_data):
        validated_data['counselor'] = self.context['request'].user.counselor
        return super().create(validated_data)


class SessionRequestSerializer(serializers.ModelSerializer):
    student = StudentDetailSerializer(read_only=True)
    student_id = serializers.PrimaryKeyRelatedField(
        queryset=Student.objects.all(),
        source='student',
        write_only=True
    )
    
    counselor_name = serializers.CharField(source='counselor.user.get_full_name', read_only=True)
    
    requestedDate = serializers.CharField(source='requested_date', read_only=True)
    preferredTime = serializers.CharField(source='preferred_time', read_only=True)
    urgency = serializers.CharField(source='urgency', read_only=True)

    class Meta:
        model = SessionRequest
        fields = [
            'id', 'student', 'student_id', 'counselor_name',
            'requestedDate', 'preferredTime', 'urgency', 'reason', 'additional_notes',
            'status', 'rejection_reason',
            'created_at', 'updated_at', 'responded_at'
        ]
    
    def create(self, validated_data):
        validated_data['counselor'] = self.context['request'].user.counselor
        return super().create(validated_data)


class SessionNoteSerializer(serializers.ModelSerializer):
    counselor_name = serializers.CharField(source='counselor.user.get_full_name', read_only=True)
    
    class Meta:
        model = SessionNote
        fields = [
            'id', 'session', 'counselor_name', 'title', 'content', 'tags',
            'is_confidential', 'created_at', 'updated_at'
        ]
    
    def create(self, validated_data):
        validated_data['counselor'] = self.context['request'].user.counselor
        return super().create(validated_data)


class StudentRiskProfileSerializer(serializers.ModelSerializer):
    student = StudentDetailSerializer(read_only=True)
    risk_level_display = serializers.CharField(source='get_current_risk_level_display', read_only=True)
    
    class Meta:
        model = StudentRiskProfile
        fields = [
            'id', 'student', 'current_risk_level', 'risk_level_display', 'risk_percentage',
            'low_risk_probability', 'medium_risk_probability', 'high_risk_probability',
            'attendance_percentage', 'test_score', 'assignments_submitted', 'fees_pending_status',
            'last_assessed', 'assessment_notes', 'needs_immediate_attention', 'has_active_intervention'
        ]