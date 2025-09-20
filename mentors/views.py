# Create your views here.
from rest_framework.decorators import api_view, permission_classes,authentication_classes
from core.authentication import IsAuthenticated
from rest_framework.response import Response

from core.models import Teacher, ClassRoom


@api_view(['GET'])
@authentication_classes([IsAuthenticated])
def teacher_classrooms(request):
    """Return classrooms for the logged-in teacher"""
    user = request.user
    if not hasattr(user, "teacher"):
        return Response({"error": "Only teachers can access this"}, status=403)

    teacher = user.teacher
    classrooms = ClassRoom.objects.filter(subjects__teacher=teacher).distinct()

    data = []
    for classroom in classrooms:
        subjects = classroom.subjects.filter(teacher=teacher)
        # Return subject objects so frontend can use subject.id when posting attendance
        subjects_data = [{"id": s.id, "name": s.name} for s in subjects]
        data.append({
            "id": classroom.id,
            "name": classroom.classname,
            "subjects": subjects_data
        })

    return Response({"classrooms": data})


@api_view(['GET'])
@authentication_classes([IsAuthenticated])
def classroom_students(request, classroom_id):
    """Return students for a specific classroom taught by logged-in teacher"""
    user = request.user
    if not hasattr(user, "teacher"):
        return Response({"error": "Only teachers can access this"}, status=403)

    teacher = user.teacher
    try:
        classroom = ClassRoom.objects.get(id=classroom_id, subjects__teacher=teacher)
    except ClassRoom.DoesNotExist:
        return Response({"error": "Classroom not found or not assigned to you"}, status=404)

    # Student model doesn't define related_name on classroom FK, so use the default reverse accessor
    students = classroom.student_set.all()
    student_list = [
        {
            "id": s.id,
            "name": f"{s.user.first_name} {s.user.last_name}",
            "email": s.user.email,
            "roll_number": s.roll_number
        }
        for s in students
    ]

    return Response({
        "classroom": classroom.classname,
        "students": student_list
    })
