import random
from datetime import date
from core.models import User, ClassRoom, Student, Teacher, Subject  # adjust "myapp" to your app name

# Clean DB (optional)
User.objects.all().delete()
ClassRoom.objects.all().delete()
Student.objects.all().delete()
Teacher.objects.all().delete()
Subject.objects.all().delete()

# Subject pool
SUBJECT_NAMES = ["Mathematics", "Physics", "Chemistry", "Biology", "English",
                 "History", "Geography", "Computer Science", "Economics", "Physical Education"]

# 1. Create 10 ClassRooms
classrooms = []
for i in range(1, 11):
    c = ClassRoom.objects.create(classname=f"Class-{i}")
    classrooms.append(c)

# 2. Create 600 Students (60 per class)
students = []
for class_idx, classroom in enumerate(classrooms, start=1):
    for j in range(1, 61):  # 60 per class
        roll = f"{class_idx:02d}{j:03d}"
        user = User.objects.create(
            username=f"student{class_idx}_{j}",
            first_name="Student",
            last_name=str(j),
            email=f"student{class_idx}_{j}@school.com"
        )
        s = Student.objects.create(
            user=user,
            roll_number=roll,
            classroom=classroom
        )
        students.append(s)

# 3. Create 50 Teachers
teachers = []
for i in range(1, 51):
    user = User.objects.create(
        username=f"teacher{i}",
        first_name="Teacher",
        last_name=str(i),
        email=f"teacher{i}@school.com"
    )
    t = Teacher.objects.create(
        user=user,
        degree=random.choice(["B.Ed", "M.Ed", "PhD"]),
        date_joined_college=date(2020, 1, 1)
    )
    teachers.append(t)

# 4. Assign 5 Subjects per Class
for classroom in classrooms:
    chosen_teachers = random.sample(teachers, 5)
    chosen_subjects = random.sample(SUBJECT_NAMES, 5)
    for subject_name, teacher in zip(chosen_subjects, chosen_teachers):
        Subject.objects.create(
            name=subject_name,
            classroom=classroom,
            teacher=teacher
        )

print("Database populated successfully ✅")
