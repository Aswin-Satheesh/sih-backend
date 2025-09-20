from rest_framework import permissions
from .models import Subject, Student, Teacher, Assignment, Mark


# class IsAuthenticatedCustom(permissions.BasePermission):
#     """Allow only logged-in users."""
#     def has_permission(self, request, view):
#         if request.user:
#             return True
#         return False

class IsAuthenticatedCustom(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


class IsTeacher(permissions.BasePermission):
    """Allow only Teachers."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True        
        try:
            return Teacher.objects.filter(user=request.user).exists()
        except Teacher.DoesNotExist:
            return False


class IsStudent(permissions.BasePermission):
    """Allow only Students."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True        
        try:
            return Student.objects.filter(user=request.user).exists()
        except Student.DoesNotExist:
            return False


class CanTeacherAddMark(permissions.BasePermission):
    """
    Teacher can only add/update marks for students 
    belonging to classes/subjects taught by that teacher.
    """
    def has_object_permission(self, request, view, obj):
        if not Teacher.objects.filter(user=request.user).exists():
            return False
        teacher = Teacher.objects.filter(user=request.user).exists()
        # Student’s class
        student_class = obj.student.classroom
        # Subjects taught by this teacher
        teacher_classes = Subject.objects.filter(teacher=teacher).values_list("classroom", flat=True)
        return student_class.id in teacher_classes


class CanStudentAccessAssignment(permissions.BasePermission):
    """
    Students can only view or submit their own assignments.
    """
    def has_object_permission(self, request, view, obj):
        if not Student.objects.filter(user=request.user).exists():
            return False
        return obj.student.user == request.user
