# import pandas as pd
# import random
# import string
# from django.core.management.base import BaseCommand
# from django.contrib.auth.models import User
# from core.models import Student, Teacher
# from openpyxl import Workbook
# from django.core.mail import send_mail

# # ---------------- Password Generator ----------------
# def generate_password(length=8):
#     chars = string.ascii_letters + string.digits + "@#$%&*"
#     return ''.join(random.choice(chars) for _ in range(length))

# # ---------------- Management Command ----------------
# class Command(BaseCommand):
#     help = "Bulk load Students & Teachers from Excel, create User, send email, export credentials"

#     def handle(self, *args, **kwargs):
#         exported_passwords = []

#         # --------------- Load Students ----------------
#         try:
#             student_df = pd.read_excel("data/student_record.xlsx")
#             student_df.columns = student_df.columns.str.strip().str.lower()
#         except FileNotFoundError:
#             self.stdout.write(self.style.WARNING("student_record.xlsx not found! Skipping students."))
#             student_df = pd.DataFrame()

#         for _, row in student_df.iterrows():
#             email = row.get("email")
#             if pd.isna(email):
#                 continue

#             full_name = f"{row.get('first name','')} {row.get('last name','')}".strip() or row.get("name", "")
#             raw_password = generate_password()

#             # Create / update User
#             user, created = User.objects.get_or_create(username=email, email=email)
#             user.set_password(raw_password)
#             user.first_name = row.get("first name", "")
#             user.last_name = row.get("last name", "")
#             user.save()

#             # Create / update Student profile
#             student, _ = Student.objects.get_or_create(user=user)
#             exported_passwords.append([email, raw_password, "Student"])
#             self.stdout.write(self.style.SUCCESS(f"Student created: {email} | Password: {raw_password}"))

#             # Send Email
#             try:
#                 send_mail(
#                     subject="Your Student Account Credentials",
#                     message=(
#                         f"Hello {full_name},\n\n"
#                         f"Your login email: {email}\n"
#                         f"Password: {raw_password}\n"
#                         f"Please change it after first login."
#                     ),
#                     from_email="your-email@gmail.com",
#                     recipient_list=[email],
#                     fail_silently=False
#                 )
#                 self.stdout.write(self.style.SUCCESS(f"Email sent to {email}"))
#             except Exception as e:
#                 self.stdout.write(self.style.ERROR(f"Failed to send email to {email}: {e}"))

#         # --------------- Load Teachers ----------------
#         try:
#             teacher_df = pd.read_excel("data/teacher_record.xlsx")
#             teacher_df.columns = teacher_df.columns.str.strip().str.lower()
#         except FileNotFoundError:
#             self.stdout.write(self.style.WARNING("teacher_record.xlsx not found! Skipping teachers."))
#             teacher_df = pd.DataFrame()

#         for _, row in teacher_df.iterrows():
#             email = row.get("email")
#             if pd.isna(email):
#                 continue

#             full_name = f"{row.get('first name','')} {row.get('last name','')}".strip() or row.get("name", "")
#             raw_password = generate_password()

#             # Create / update User
#             user, created = User.objects.get_or_create(username=email, email=email)
#             user.set_password(raw_password)
#             user.first_name = row.get("first name", "")
#             user.last_name = row.get("last name", "")
#             user.save()

#             # Create / update Teacher profile
#             teacher, _ = Teacher.objects.get_or_create(user=user)
#             exported_passwords.append([email, raw_password, "Teacher"])
#             self.stdout.write(self.style.SUCCESS(f"Teacher created: {email} | Password: {raw_password}"))

#             # Send Email
#             try:
#                 send_mail(
#                     subject="Your Teacher Account Credentials",
#                     message=(
#                         f"Hello {full_name},\n\n"
#                         f"Your login email: {email}\n"
#                         f"Password: {raw_password}\n"
#                         f"Please change it after first login."
#                     ),
#                     from_email="your-email@gmail.com",
#                     recipient_list=[email],
#                     fail_silently=False
#                 )
#                 self.stdout.write(self.style.SUCCESS(f"Email sent to {email}"))
#             except Exception as e:
#                 self.stdout.write(self.style.ERROR(f"Failed to send email to {email}: {e}"))

#         # --------------- Export Passwords to Excel ----------------
#         if exported_passwords:
#             wb = Workbook()
#             ws = wb.active
#             ws.title = "User Passwords"
#             ws.append(["Email", "Password", "Role"])
#             for email, pwd, role in exported_passwords:
#                 ws.append([email, pwd, role])
#             wb.save("data/user_passwords.xlsx")
#             self.stdout.write(self.style.SUCCESS("Passwords exported to data/user_passwords.xlsx"))

import pandas as pd
import random
import string
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Student, Teacher
from django.core.mail import send_mail


# ---------------- Password Generator ----------------
def generate_password(length=10):
    chars = string.ascii_letters + string.digits + "@#$%&*"
    return ''.join(random.choice(chars) for _ in range(length))


# ---------------- Management Command ----------------
class Command(BaseCommand):
    help = "Reset or create Students & Teachers from Excel or single email with new password + email."

    def add_arguments(self, parser):
        parser.add_argument(
            "--email",
            type=str,
            help="Reset password for a single user by email"
        )

    def handle(self, *args, **kwargs):
        email_arg = kwargs.get("email")

        if email_arg:
            # Reset password for a single user
            self.reset_single_user(email_arg.strip())
        else:
            # Reset passwords for all users from Excel
            self.reset_from_excel()

    # ---------------- Reset Single User ----------------
    def reset_single_user(self, email):
        email = str(email).strip().lower()
        if not email or email in ["nan", "none"]:
            self.stdout.write(self.style.WARNING(f"Skipped invalid email: {email}"))
            return

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR(f"User with email {email} does not exist."))
            return

        # Always generate new password
        raw_password = generate_password()
        user.set_password(raw_password)
        user.save()

        role = "Teacher" if hasattr(user, "teacher") else "Student" if hasattr(user, "student") else "User"
        name = f"{user.first_name} {user.last_name}".strip() or email

        # Send email
        try:
            send_mail(
                subject=f"Your {role} Account Credentials (Password Reset)",
                message=(
                    f"Hello {name},\n\n"
                    f"Your login email: {email}\n"
                    f"New Password: {raw_password}\n\n"
                    f"Please change it after first login."
                ),
                from_email="your-email@gmail.com",  # Update with your actual sender email
                recipient_list=[email],
                fail_silently=False
            )
            self.stdout.write(self.style.SUCCESS(f"✅ Password reset & email sent to {email}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Failed to send email to {email}: {e}"))

    # ---------------- Reset From Excel ----------------
    def reset_from_excel(self):
        # ---- Students ----
        try:
            student_df = pd.read_excel("data/student_record.xlsx")
            student_df.columns = student_df.columns.str.strip().str.lower()
        except FileNotFoundError:
            self.stdout.write(self.style.WARNING("student_record.xlsx not found! Skipping students."))
            student_df = pd.DataFrame()

        for _, row in student_df.iterrows():
            email = row.get("email")
            if pd.isna(email):
                continue
            first_name = row.get("first name", "")
            last_name = row.get("last name", "")
            self.create_or_reset_user(email, first_name, last_name, role="student")

        # ---- Teachers ----
        try:
            teacher_df = pd.read_excel("data/tech_record.xlsx")
            teacher_df.columns = teacher_df.columns.str.strip().str.lower()
        except FileNotFoundError:
            self.stdout.write(self.style.WARNING("teacher_record.xlsx not found! Skipping teachers."))
            teacher_df = pd.DataFrame()

        for _, row in teacher_df.iterrows():
            email = row.get("email")
            if pd.isna(email):
                continue
            first_name = row.get("first name", "")
            last_name = row.get("last name", "")
            self.create_or_reset_user(email, first_name, last_name, role="teacher")

    # ---------------- Create or Reset User ----------------
    def create_or_reset_user(self, email, first_name, last_name, role):
        email = str(email).strip().lower()
        if not email or email in ["nan", "none"]:
            return

        raw_password = generate_password()

        # Get or create user
        user, created = User.objects.get_or_create(username=email, email=email)
        user.first_name = first_name or user.first_name
        user.last_name = last_name or user.last_name
        user.set_password(raw_password)
        user.save()

        # Create role profile if not exists
        if role == "student":
            Student.objects.get_or_create(user=user)
        elif role == "teacher":
            Teacher.objects.get_or_create(user=user)

        # Send email
        name = f"{first_name} {last_name}".strip() or email
        try:
            send_mail(
                subject=f"Your {role.capitalize()} Account Credentials",
                message=(
                    f"Hello {name},\n\n"
                    f"Your login email: {email}\n"
                    f"New Password: {raw_password}\n\n"
                    f"Please change it after first login."
                ),
                from_email="your-email@gmail.com",  # Update with your actual sender email
                recipient_list=[email],
                fail_silently=False
            )
            self.stdout.write(self.style.SUCCESS(f"✅ {role.capitalize()} account ready: {email}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Failed to send email to {email}: {e}"))
