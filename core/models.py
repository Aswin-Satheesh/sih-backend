from django.db import models
from django.contrib.auth.models import User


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
    classroom = models.ForeignKey(ClassRoom,on_delete=models.CASCADE,null=True,blank=True)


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
