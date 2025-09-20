# from rest_framework import permissions
# from .models import Subject, Student, Teacher, Assignment, Mark


# class IsAuthenticatedCustom(permissions.BasePermission):
#     """Allow only logged-in users."""
#     def has_permission(self, request, view):
#         if request.user:
#             return True
#         return False

# class IsTeacher(permissions.BasePermission):
#     """Allow only Teachers."""
#     def has_permission(self, request, view):
#         if request.method in permissions.SAFE_METHODS:
#             return True        
#         try:
#             return Teacher.objects.filter(user=request.user).exists()
#         except Teacher.DoesNotExist:
#             return False


# class IsStudent(permissions.BasePermission):
#     """Allow only Students."""
#     def has_permission(self, request, view):
#         if request.method in permissions.SAFE_METHODS:
#             return True        
#         try:
#             return Student.objects.filter(user=request.user).exists()
#         except Student.DoesNotExist:
#             return False


# class CanTeacherAddMark(permissions.BasePermission):
#     """
#     Teacher can only add/update marks for students 
#     belonging to classes/subjects taught by that teacher.
#     """
#     def has_object_permission(self, request, view, obj):
#         if not Teacher.objects.filter(user=request.user).exists():
#             return False
#         teacher = Teacher.objects.filter(user=request.user).exists()
#         # Student’s class
#         student_class = obj.student.classroom
#         # Subjects taught by this teacher
#         teacher_classes = Subject.objects.filter(teacher=teacher).values_list("classroom", flat=True)
#         return student_class.id in teacher_classes


# class CanStudentAccessAssignment(permissions.BasePermission):
#     """
#     Students can only view or submit their own assignments.
#     """
#     def has_object_permission(self, request, view, obj):
#         if not Student.objects.filter(user=request.user).exists():
#             return False
#         return obj.student.user == request.user

# from rest_framework import permissions
# from .models import Subject, Student, Teacher


# class IsAuthenticatedCustom(permissions.BasePermission):
#     """
#     Allow only authenticated users.
#     This is a direct equivalent of DRF's built-in IsAuthenticated.
#     """
#     def has_permission(self, request, view):
#         # request.user is an AnonymousUser if not logged in
#         return request.user and request.user.is_authenticated


# class IsTeacher(permissions.BasePermission):
#     """
#     Allow only users who are marked as teachers.
#     """
#     def has_permission(self, request, view):
#         # Ensure user is authenticated first
#         if not request.user or not request.user.is_authenticated:
#             return False
#         # Then, check the is_teacher flag on the user object
#         return request.user.is_teacher


# class IsStudent(permissions.BasePermission):
#     """
#     Allow only users who are marked as students.
#     """
#     def has_permission(self, request, view):
#         # Ensure user is authenticated first
#         if not request.user or not request.user.is_authenticated:
#             return False
#         # Then, check the is_student flag on the user object
#         return request.user.is_student


# class CanTeacherAddMark(permissions.BasePermission):
#     """
#     Teacher can only add marks for students in their own subjects.
#     """
#     def has_permission(self, request, view):
#         # Teachers can always perform unsafe methods (POST, PUT, DELETE) on marks,
#         # but the object-level permission check will handle the rest.
#         if request.method in permissions.SAFE_METHODS:
#             return True # Any authenticated user can view marks
#         return request.user.is_teacher # Only teachers can create/update marks

#     def has_object_permission(self, request, view, obj):
#         # Get the teacher profile from the user object
#         try:
#             teacher_profile = Teacher.objects.get(user=request.user)
#         except Teacher.DoesNotExist:
#             return False
        
#         # Check if the mark's subject is taught by this teacher
#         return obj.subject.teacher == teacher_profile


# class CanStudentAccessAssignment(permissions.BasePermission):
#     """
#     Students can only access their own assignments.
#     """
#     def has_permission(self, request, view):
#         # A student can view a list of all assignments
#         if request.method in permissions.SAFE_METHODS:
#             return request.user.is_student
        
#         # A student can create submissions
#         if view.action == 'create':
#             return request.user.is_student

#     def has_object_permission(self, request, view, obj):
#         # A student can only view/update their own submissions
#         return obj.student.user == request.user
# core/permissions.py
# core/permissions.py# core/permissions.py
from rest_framework import permissions
from .models import Subject, Student, Teacher


class IsAuthenticatedCustom(permissions.BasePermission):
    def has_permission(self, request, view):
        # This now works because your User model has the is_authenticated property
        return request.user and request.user.is_authenticated


class IsTeacher(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        # Check if the user has a linked Teacher profile
        return hasattr(request.user, 'teacher')


class IsStudent(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        # Check if the user has a linked Student profile
        return hasattr(request.user, 'student')


class CanTeacherAddMark(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and hasattr(request.user, 'teacher')

    def has_object_permission(self, request, view, obj):
        try:
            teacher_profile = Teacher.objects.get(user=request.user)
        except Teacher.DoesNotExist:
            return False
        
        return obj.subject.teacher == teacher_profile


class CanStudentAccessAssignment(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user and request.user.is_authenticated and hasattr(request.user, 'student'):
            return True
        return False

    def has_object_permission(self, request, view, obj):
        return obj.student.user == request.user