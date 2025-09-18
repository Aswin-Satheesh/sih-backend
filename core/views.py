
# core/api_views.py

import random, string
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken,TokenError
from django.contrib.auth.models import User
from django.core.mail import send_mail
from rest_framework.decorators import api_view



@api_view(['POST'])
def api_login(request):
    email = request.data.get("email")
    password = request.data.get("password")
    user = authenticate(username=email, password=password)
    if user:
        refresh = RefreshToken.for_user(user)
        role = "Student" if hasattr(user, "student") else "Teacher" if hasattr(user, "teacher") else "Admin"
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "role": role,
            "email": user.email
        })
    return Response({"error": "Invalid credentials"}, status=401)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_logout(request):
    try:
        refresh_token = request.data.get("refresh")
        token = RefreshToken(refresh_token)
        token.blacklist()   # mark refresh token as invalid
        return Response({"message": "Logged out successfully."})
    except TokenError:
        return Response({"error": "Invalid or expired token."}, status=400)
    except Exception as e:
        return Response({"error": str(e)}, status=400)

# core/api_views.py

# Temporary in-memory store (better: use cache/redis)
OTP_STORE = {}

def generate_otp():
    return str(random.randint(100000, 999999))

def generate_password(length=8):
    chars = string.ascii_letters + string.digits + "@#$%&*"
    return ''.join(random.choice(chars) for _ in range(length))

# Step 1: Request OTP
@api_view(["POST"])
def forgot_password(request):
    email = request.data.get("email")
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "User with this email does not exist."}, status=404)

    otp = generate_otp()
    OTP_STORE[email] = otp   # save temporarily

    send_mail(
        subject="Your OTP for Password Reset",
        message=f"Your OTP is: {otp}\nIt will expire soon.",
        from_email="your-email@gmail.com",
        recipient_list=[email],
        fail_silently=False,
    )

    return Response({"message": "OTP sent to your email."})


# Step 2: Verify OTP & Reset Password
@api_view(["POST"])
def verify_otp_and_reset(request):
    email = request.data.get("email")
    otp = request.data.get("otp")

    if OTP_STORE.get(email) != otp:
        return Response({"error": "Invalid or expired OTP"}, status=400)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "User not found."}, status=404)

    # Generate new password
    new_password = generate_password()
    user.set_password(new_password)
    user.save()

    # Remove OTP after use
    OTP_STORE.pop(email, None)

    # Send new password via email
    send_mail(
        subject="Your New Auto-Generated Password",
        message=f"Hello,\n\nYour new password is: {new_password}\nPlease change it after login.",
        from_email="your-email@gmail.com",
        recipient_list=[email],
        fail_silently=False,
    )

    return Response({"message": "Password reset successful. New password sent to your email."})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_dashboard(request):
    user = request.user
    role = "Student" if hasattr(user, "student") else "Teacher" if hasattr(user, "teacher") else "Admin"
    return Response({
        "email": user.email,
        "role": role
    })
    