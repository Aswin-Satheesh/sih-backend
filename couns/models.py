# couns/models.py
from django.db import models
from django.utils import timezone
from datetime import datetime
from core.models import User, Student, ClassRoom # Import from core app


class Counselor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    specialization = models.CharField(max_length=100, blank=True, null=True)
    classes = models.ManyToManyField(ClassRoom, related_name="counselors")
    def __str__(self):
        return f"Counselor: {self.user.get_full_name()}"

class CounselingSession(models.Model):
    SESSION_TYPES = [
        ('video', 'Video Call'),
        ('phone', 'Phone Call'),
        ('in-person', 'In Person'),
    ]
    
    SESSION_STATUS = [
        ('scheduled', 'Scheduled'),
        ('in-progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no-show', 'No Show'),
    ]
    
    PRIORITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    student = models.ForeignKey('core.Student', on_delete=models.CASCADE, related_name='counseling_sessions')
    # Corrected: Referencing the Counselor model in the same file
    counselor = models.ForeignKey(Counselor, on_delete=models.CASCADE, related_name='sessions')
    
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    duration = models.IntegerField(default=60, help_text="Duration in minutes")
    
    session_type = models.CharField(max_length=20, choices=SESSION_TYPES, default='video')
    status = models.CharField(max_length=20, choices=SESSION_STATUS, default='scheduled')
    priority = models.CharField(max_length=20, choices=PRIORITY_LEVELS, default='medium')
    
    reason = models.TextField(help_text="Reason for the session")
    notes = models.TextField(blank=True, null=True, help_text="Session notes")
    outcome = models.TextField(blank=True, null=True, help_text="Session outcome")
    
    student_feedback_rating = models.FloatField(null=True, blank=True, help_text="Student rating (1-5)")
    student_feedback_comment = models.TextField(null=True, blank=True)
    
    meeting_link = models.URLField(blank=True, null=True, help_text="Video call link")
    meeting_password = models.CharField(max_length=50, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-scheduled_date', '-scheduled_time']
    
    def __str__(self):
        return f"Session: {self.student.user.get_full_name()} - {self.scheduled_date}"
    
    @property
    def is_today(self):
        return self.scheduled_date == timezone.now().date()
    
    @property
    def is_upcoming(self):
        session_datetime = datetime.combine(self.scheduled_date, self.scheduled_time)
        return session_datetime > timezone.now()


class SessionRequest(models.Model):
    URGENCY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    REQUEST_STATUS = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('scheduled', 'Scheduled'),
    ]
    
    PREFERRED_TIMES = [
        ('morning', 'Morning (9 AM - 12 PM)'),
        ('afternoon', 'Afternoon (12 PM - 5 PM)'),
        ('evening', 'Evening (5 PM - 8 PM)'),
        ('flexible', 'Flexible'),
    ]
    
    student = models.ForeignKey('core.Student', on_delete=models.CASCADE, related_name='session_requests')
    # Corrected: Referencing the Counselor model in the same file
    counselor = models.ForeignKey(Counselor, on_delete=models.CASCADE, related_name='session_requests')
    
    requested_date = models.DateField()
    preferred_time = models.CharField(max_length=20, choices=PREFERRED_TIMES, default='flexible')
    urgency = models.CharField(max_length=20, choices=URGENCY_LEVELS, default='medium')
    reason = models.TextField(help_text="Reason for requesting counseling session")
    additional_notes = models.TextField(blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=REQUEST_STATUS, default='pending')
    rejection_reason = models.TextField(blank=True, null=True)
    
    scheduled_session = models.OneToOneField(
        CounselingSession,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='original_request'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.requested_date} ({self.status})"


class SessionNote(models.Model):
    session = models.ForeignKey(CounselingSession, on_delete=models.CASCADE, related_name='detailed_notes')
    # Corrected: Referencing the Counselor model in the same file
    counselor = models.ForeignKey(Counselor, on_delete=models.CASCADE)
    
    title = models.CharField(max_length=200)
    content = models.TextField()
    tags = models.CharField(max_length=500, blank=True, help_text="Comma-separated tags")
    
    is_confidential = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Note for {self.session.student} by {self.counselor}"


class StudentRiskProfile(models.Model):
    RISK_LEVELS = [
        (0, 'Low Risk'),
        (1, 'Medium Risk'),
        (2, 'High Risk'),
    ]
    
    student = models.OneToOneField('core.Student', on_delete=models.CASCADE, related_name='risk_profile')
    
    current_risk_level = models.IntegerField(choices=RISK_LEVELS, default=0)
    risk_percentage = models.FloatField(null=True, blank=True)
    
    low_risk_probability = models.FloatField(null=True, blank=True)
    medium_risk_probability = models.FloatField(null=True, blank=True)
    high_risk_probability = models.FloatField(null=True, blank=True)
    
    attendance_percentage = models.FloatField(null=True, blank=True)
    test_score = models.FloatField(null=True, blank=True)
    assignments_submitted = models.IntegerField(null=True, blank=True)
    fees_pending_status = models.IntegerField(null=True, blank=True)
    
    last_assessed = models.DateTimeField(auto_now=True)
    assessment_notes = models.TextField(blank=True, null=True)
    
    needs_immediate_attention = models.BooleanField(default=False)
    has_active_intervention = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-current_risk_level', '-risk_percentage']
    
    def __str__(self):
        return f"{self.student.user.get_full_name()} - Risk Level {self.current_risk_level}"