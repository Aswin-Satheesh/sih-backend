
# your_app/urls.py
from django.urls import path
from .views import UploadExcelAndPredict,PredictStudentRisk,GetAverageAttendance,GetAverageMarks

urlpatterns = [
    path("upload-predict/", UploadExcelAndPredict.as_view(), name="upload_predict"),
    path("predict-student/", PredictStudentRisk.as_view(), name="predict_student"),
    path("upload-predict/risk/<int:risk_level>/", UploadExcelAndPredict.as_view(), name="upload_predict_filtered"),
    path("get-avg-attendance/", GetAverageAttendance.as_view(), name="get_avg_attendance"),
    path("get-avg-marks/", GetAverageMarks.as_view(), name="get_avg_marks"),
]
