import pandas as pd
import random
import string
from django.core.management.base import BaseCommand
from core.models import Student
from django.contrib.auth.hashers import make_password
from openpyxl import Workbook
from django.core.mail import send_mail


def generate_password(length=8):
    chars = string.ascii_letters + string.digits + "@#$%&*"
    return ''.join(random.choice(chars) for _ in range(length))


class Command(BaseCommand):
    help = "Reload students from Excel, reset password, send email, and export passwords"

    def handle(self, *args, **kwargs):
        df = pd.read_excel("data/student_record.xlsx")
        df.columns = df.columns.str.strip().str.lower()

        exported_passwords = []

        for _, row in df.iterrows():
            first_name = row.get("first name", "")
            last_name = row.get("last name", "")
            full_name = f"{first_name} {last_name}".strip()
            email = row.get("email")

            if pd.isna(email):
                self.stdout.write(self.style.WARNING("Skipped row with no email"))
                continue

            Student.objects.filter(email=email).delete()
            raw_password = generate_password()

            student = Student.objects.create(
                email=email,
                name=full_name or row.get("name", ""),
                password=make_password(raw_password),
            )

            self.stdout.write(self.style.SUCCESS(f"Created/Reset {student.email} | Password: {raw_password}"))
            exported_passwords.append([student.email, raw_password])

            try:
                send_mail(
                    subject="Your Student Account Credentials",
                    message=(
                        f"Hello {full_name or email},\n\n"
                        f"Your login email is: {email}\n"
                        f"Your password is: {raw_password}\n\n"
                        f"Please change your password after first login."
                    ),
                    from_email="your-email@gmail.com",
                    recipient_list=[email],
                    fail_silently=False,
                )
                self.stdout.write(self.style.SUCCESS(f"Email sent to {email}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Failed to send email to {email}: {e}"))

        if exported_passwords:
            wb = Workbook()
            ws = wb.active
            ws.title = "Student Passwords"
            ws.append(["Email", "Password"])
            for email, pwd in exported_passwords:
                ws.append([email, pwd])
            wb.save("data/student_passwords.xlsx")
            self.stdout.write(self.style.SUCCESS("Passwords saved to data/student_passwords.xlsx"))
