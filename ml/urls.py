
# your_app/urls.py
from django.urls import path
from .views import UploadExcelAndPredict,GetAverageAttendance,GetAverageMarks

urlpatterns = [
    path("upload-predict/", UploadExcelAndPredict.as_view(), name="upload_predict"),
    # path("predict-student/", PredictStudentRisk.as_view(), name="predict_student"),
    path("get-avg-attendance/", GetAverageAttendance.as_view(), name="get_avg_attendance"),
    path("get-avg-marks/", GetAverageMarks.as_view(), name="get_avg_marks"),
    # path('predict/direct/', PredictStudentRiskFromData.as_view(), name='predict-direct'),
]
