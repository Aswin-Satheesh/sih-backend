from rest_framework import serializers
from .models import *


class MarkSerializer(serializers.ModelSerializer):
    # ForeignKeys handled as IDs
    student = serializers.PrimaryKeyRelatedField(queryset=Student.objects.all())
    subject = serializers.PrimaryKeyRelatedField(queryset=Subject.objects.all())
    
    subject_name = serializers.CharField(source="subject.name", read_only=True)

    class Meta:
        model = Mark
        fields = ["id", "subject", "student", "exam_name", "mark_obtained", "max_mark","subject_name"]

class AssignmentSerializer(serializers.ModelSerializer):
    subject = serializers.PrimaryKeyRelatedField(queryset=Subject.objects.all())

    # Read-only fields for responses
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    teacher_name = serializers.CharField(source="teacher.user.username", read_only=True)

    class Meta:
        model = Assignment
        fields = [
            "id", "title", "description", "due_date",
            "subject",
            "subject_name", "teacher_name",
            "created_at", "updated_at"
        ]


class AssignmentSubmissionSerializer(serializers.ModelSerializer):
    assignment = serializers.PrimaryKeyRelatedField(queryset=Assignment.objects.all())

    # Read-only for response
    assignment_title = serializers.CharField(source="assignment.title", read_only=True)
    student_name = serializers.CharField(source="student.user.username", read_only=True)

    class Meta:
        model = AssignmentSubmission
        fields = [
            "id", "assignment",
            "assignment_title", "student_name",
            "submitted_file", "submitted_text",
            "submitted_at", "graded", "grade"
        ]


class AttendanceSerializer(serializers.ModelSerializer):
    student = serializers.PrimaryKeyRelatedField(queryset=Student.objects.all())
    student_name = serializers.CharField(source="student.user.username", read_only=True)

    # Writable field for POST/PUT
    subject = serializers.PrimaryKeyRelatedField(queryset=Subject.objects.all(), write_only=True)
    # Read-only name for GET
    subject_name = serializers.CharField(source="subject.name", read_only=True)

    class Meta:
        model = Attendance
        fields = [
            "id",
            "student",
            "student_name",
            "date",
            "status",
            "subject",       # writable for input
            "subject_name",  # read-only for output
            "created_at"
        ]



class FeesSerializer(serializers.ModelSerializer):
    student = serializers.PrimaryKeyRelatedField(queryset=Student.objects.all())

    class Meta:
        model = Fee
        fields = ["id", "student", "amount", "due_date", "paid_date", "status", "payment_method"]
