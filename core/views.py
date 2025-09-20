import random, string
from rest_framework.decorators import api_view, permission_classes,authentication_classes
from rest_framework.response import Response
from django.core.mail import send_mail
from .models import User
from .authentication import IsAuthenticated, generate_token
from rest_framework import generics
from .models import *
from .serializers import *
from rest_framework import viewsets
from .permission import (
    IsAuthenticatedCustom, IsTeacher, IsStudent,
    CanTeacherAddMark, CanStudentAccessAssignment
)

# Temporary in-memory store (better: use cache/redis in production)
OTP_STORE = {}

def generate_otp():
    return str(random.randint(100000, 999999))

def generate_password(length=8):
    chars = string.ascii_letters + string.digits + "@#$%&*"
    return ''.join(random.choice(chars) for _ in range(length))


# ---------------- AUTH ---------------- #

@api_view(["POST"])
def api_login(request):
    """
    Login with email + password
    """
    email = request.data.get("email")
    password = request.data.get("password")

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "Invalid credentials"}, status=401)

    if not user.check_password(password):
        return Response({"error": "Invalid credentials"}, status=401)

    token = generate_token(user)
    role = "Student" if hasattr(user, "student") else "Teacher" if hasattr(user, "teacher") else "Admin"

    return Response({
        "token": token,
        "role": role,
        "email": user.email
    })


@api_view(["POST"])
@authentication_classes([IsAuthenticated])
def api_logout(request):
    """
    Since tokens are stateless JWTs, logout = client just deletes token.
    If you want blacklisting, maintain a blacklist table and check in `IsAuthenticated`.
    """
    return Response({"message": "Logged out successfully."})


# ---------------- PASSWORD RESET ---------------- #

@api_view(["POST"])
def forgot_password(request):
    """
    Step 1: Request OTP to reset password
    """
    email = request.data.get("email")

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "User with this email does not exist."}, status=404)

    otp = generate_otp()
    OTP_STORE[email] = otp   # store temporarily

    send_mail(
        subject="Your OTP for Password Reset",
        message=f"Your OTP is: {otp}\nIt will expire soon.",
        from_email="your-email@gmail.com",
        recipient_list=[email],
        fail_silently=False,
    )

    return Response({"message": "OTP sent to your email."})


@api_view(["POST"])
def verify_otp_and_reset(request):
    """
    Step 2: Verify OTP & reset password
    """
    email = request.data.get("email")
    otp = request.data.get("otp")

    if OTP_STORE.get(email) != otp:
        return Response({"error": "Invalid or expired OTP"}, status=400)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "User not found."}, status=404)

    # Generate new random password
    new_password = generate_password()
    user.set_password(new_password)
    user.save()

    OTP_STORE.pop(email, None)  # clear OTP

    # Send password via email
    send_mail(
        subject="Your New Auto-Generated Password",
        message=f"Hello,\n\nYour new password is: {new_password}\nPlease change it after login.",
        from_email="your-email@gmail.com",
        recipient_list=[email],
        fail_silently=False,
    )

    return Response({"message": "Password reset successful. New password sent to your email."})


# ---- MARKS ----
class MarkViewSet(viewsets.ModelViewSet):
    authentication_classes = [IsAuthenticated]
    permission_classes = [IsTeacher]
    queryset = Mark.objects.all()
    serializer_class = MarkSerializer

# ---- ASSIGNMENTS ----
class AssignmentViewSet(viewsets.ModelViewSet):
    authentication_classes = [IsAuthenticated]
    permission_classes = [IsTeacher]  # only teachers can create/update/delete
    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer

    def perform_create(self, serializer):
        # Get the teacher linked to the logged-in user
        teacher = Teacher.objects.get(user=self.request.user)
        serializer.save(teacher=teacher)



class AssignmentSubmissionViewSet(viewsets.ModelViewSet):
    authentication_classes = [IsAuthenticated]
    permission_classes = [IsStudent]
    queryset = AssignmentSubmission.objects.all()
    serializer_class = AssignmentSubmissionSerializer
    
    def perform_create(self, serializer):
        student = Student.objects.get(user=self.request.user)
        serializer.save(student=student)


# ---- ATTENDANCE ----
class AttendanceViewSet(viewsets.ModelViewSet):
    authentication_classes = [IsAuthenticated]
    permission_classes = [IsTeacher]  # only teachers can add/update

    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer

    def get_queryset(self):
        user = self.request.user

        # If the user is a Student → show only their attendance
        if hasattr(user, "student"):
            return Attendance.objects.filter(student=user.student)

        # If the user is a Teacher → show only attendance for their subjects
        if hasattr(user, "teacher"):
            return Attendance.objects.filter(subject__teacher=user.teacher)

        # Default (fallback) → no records
        return Attendance.objects.none()

    def perform_create(self, serializer):
        # Creation remains unaffected
        serializer.save()


# ---- FEES ----
class FeesViewSet(viewsets.ModelViewSet):
    queryset = Fee.objects.all()
    serializer_class = FeesSerializer
    permission_classes = [IsAuthenticatedCustom, IsTeacher]