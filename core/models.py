from django.db import models

class User(models.Model):
    username = models.CharField(max_length=150, unique=True)
    first_name = models.CharField(max_length=30, blank=True, null=True)
    last_name = models.CharField(max_length=30, blank=True, null=True)
    email = models.EmailField(unique=True, blank=True, null=True)
    password = models.CharField(max_length=128, blank=True, null=True)  # placeholder

    def get_full_name(self):
        return f"{self.first_name or ''} {self.last_name or ''}".strip()

    def __str__(self):
        return self.username
    
    def check_password(self, raw_password):
        return self.password == raw_password  # Simplified for example; use hashing in production


class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    degree = models.CharField(max_length=100, blank=True, null=True)
    date_joined_college = models.DateField(blank=True, null=True)

    def __str__(self):
        if self.user:
            return f"Teacher: {self.user.get_full_name()} ({self.user.email})"
        return "Unassigned Teacher"


class ClassRoom(models.Model):
    classname = models.CharField(max_length=50)  # Example: "CSE-A"

    def __str__(self):
        return self.classname


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    roll_number = models.CharField(max_length=20, blank=True, null=True)
    classroom = models.ForeignKey(ClassRoom, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        if self.user:
            return f"Student: {self.user.get_full_name()} ({self.roll_number})"
        return "Unassigned Student"


class Subject(models.Model):
    name = models.CharField(max_length=100)  # Example: "Mathematics"
    classroom = models.ForeignKey(ClassRoom, on_delete=models.CASCADE, related_name="subjects")
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, related_name="subjects")

    def __str__(self):
        return f"{self.name} ({self.classroom.classname})"


class Mark(models.Model):
    student = models.ForeignKey("Student", on_delete=models.CASCADE, related_name="marks")
    subject = models.ForeignKey("Subject", on_delete=models.CASCADE, related_name="marks")
    exam_name = models.CharField(max_length=100)  # Example: "Mid Term", "Final Exam"
    mark_obtained = models.DecimalField(max_digits=5, decimal_places=2)  # supports decimals (e.g., 89.50)
    max_mark = models.PositiveIntegerField(default=100)  # default full marks

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "subject", "exam_name")  # no duplicate marks for same exam
        verbose_name = "Mark"
        verbose_name_plural = "Marks"

    def __str__(self):
        return f"{self.student} - {self.subject} - {self.exam_name}: {self.mark_obtained}/{self.max_mark}"

class Attendance(models.Model):
    student = models.ForeignKey("Student", on_delete=models.CASCADE, related_name="attendance")
    subject = models.ForeignKey("Subject", on_delete=models.CASCADE, related_name="attendance")
    date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=[("Present", "Present"), ("Absent", "Absent"), ("Late", "Late")],
        default="Present"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "subject", "date")  # one record per subject/day
        verbose_name = "Attendance"
        verbose_name_plural = "Attendance Records"

    def __str__(self):
        return f"{self.student} - {self.subject} on {self.date}: {self.status}"

class Assignment(models.Model):
    subject = models.ForeignKey("Subject", on_delete=models.CASCADE, related_name="assignments",default=1)
    teacher = models.ForeignKey("Teacher", on_delete=models.CASCADE, related_name="assignments",default=1)
    title = models.CharField(max_length=200,default="Sample Assignment")
    description = models.TextField(blank=True, null=True)
    due_date = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Assignment"
        verbose_name_plural = "Assignments"

    def __str__(self):
        return f"{self.title} - {self.subject}"


class AssignmentSubmission(models.Model):
    assignment = models.ForeignKey("Assignment", on_delete=models.CASCADE, related_name="submissions")
    student = models.ForeignKey("Student", on_delete=models.CASCADE, related_name="submissions")
    submitted_file = models.FileField(upload_to="assignments/submissions/", blank=True, null=True)
    submitted_text = models.TextField(blank=True, null=True)  # optional text submission
    submitted_at = models.DateTimeField(auto_now_add=True)
    graded = models.BooleanField(default=False)
    grade = models.CharField(max_length=5, blank=True, null=True)  # optional grading

    class Meta:
        unique_together = ("assignment", "student")  # one submission per student
        ordering = ["-submitted_at"]
        verbose_name = "Assignment Submission"
        verbose_name_plural = "Assignment Submissions"

    def __str__(self):
        return f"{self.student} - {self.assignment}"


class Fee(models.Model):
    student = models.ForeignKey("Student", on_delete=models.CASCADE, related_name="fees")
    term_name = models.CharField(max_length=100)  # e.g., "Semester 1", "2025-2026"
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(
        max_length=20,
        choices=[("Pending", "Pending"), ("Partial", "Partial"), ("Paid", "Paid")],
        default="Pending"
    )
    due_date = models.DateField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "term_name")

    def __str__(self):
        return f"{self.student} - {self.term_name}: {self.status}"

    def update_status(self):
        if self.amount_paid == 0:
            self.status = "Pending"
        elif self.amount_paid < self.amount_due:
            self.status = "Partial"
        else:
            self.status = "Paid"
        self.save()


