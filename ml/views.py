from core.models import ClassRoom, Student
from rest_framework.views import APIView
from core.authentication import IsAuthenticated
from rest_framework.response import Response
from .utils import predict_risk
import pandas as pd
import numpy as np
from .serializers import *
import tempfile
import os
import zipfile 
from rest_framework import status 
# --------------------------------
# Column Mapping
# --------------------------------
COLUMN_MAPPING = {
    "attendance": "attendance_percentage",
    "marks": "test_score",
    "assignments": "assignments_submitted",
    "fees": "fees_pending_status"
}

# --------------------------------
# Helper: build response dictionary
# --------------------------------
def build_prediction_response(student_id, row, risk):
    # Convert pandas Series to dict to use .get() method safely
    row_dict = row.to_dict()
    
    return {
        "student_id": str(student_id),
        "risk": risk,
        "attendance_percentage": row_dict.get("attendance_percentage") if pd.notna(row_dict.get("attendance_percentage")) else None,
        "test_score": row_dict.get("test_score") if pd.notna(row_dict.get("test_score")) else None,
        "assignments_submitted": row_dict.get("assignments_submitted") if pd.notna(row_dict.get("assignments_submitted")) else None,
        "fees_pending_status": row_dict.get("fees_pending_status") if pd.notna(row_dict.get("fees_pending_status")) else None
    }

# --------------------------------
# Upload Excel Files & Predict
# --------------------------------
class UploadExcelAndPredict(APIView):
    authentication_classes = [IsAuthenticated]

    def post(self, request, risk_level=None):
        temp_files = []
        try:
            files = request.FILES
            dataframes = {}

            for key in COLUMN_MAPPING.keys():
                if key in files:
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
                        tmp.write(files[key].read())
                        tmp_path = tmp.name

                    temp_files.append(tmp_path)

                    # Try reading Excel file with different engines
                    try:
                        df = pd.read_excel(tmp_path, engine="openpyxl")
                    except zipfile.BadZipFile:
                        try:
                            df = pd.read_excel(tmp_path, engine="xlrd")
                        except Exception as e:
                            return Response({"error": f"Error reading {key} file: {str(e)}"}, status=400)
                    except Exception as e:
                        return Response({"error": f"Error reading {key} file: {str(e)}"}, status=500)

                    if "student_id" not in df.columns:
                        return Response({"error": f"'{key}' file must have a 'student_id' column."}, status=400)

                    df["student_id"] = df["student_id"].astype(str)

                    uploaded_columns = [c for c in df.columns if c != "student_id"]

                    if len(uploaded_columns) != 1:
                        return Response({"error": f"'{key}' file must have exactly one data column besides 'student_id'."}, status=400)

                    uploaded_data_column = uploaded_columns[0]
                    df.rename(columns={uploaded_data_column: COLUMN_MAPPING[key]}, inplace=True)
                    dataframes[key] = df

            if not dataframes:
                return Response({"error": "No valid Excel files uploaded."}, status=400)

            # Merge all uploaded files by student_id
            first_key = next(iter(dataframes))
            merged_df = dataframes[first_key].copy()

            for key, df in dataframes.items():
                if key != first_key:
                    merged_df = pd.merge(
                        merged_df, df, on="student_id", how="outer", suffixes=(None, f"_{key}")
                    )

            merged_df = merged_df.loc[:, ~merged_df.columns.duplicated()]

            if merged_df.empty:
                return Response({"error": "Merged data is empty. Check student_id values."}, status=400)

            results = []
            for _, row in merged_df.iterrows():
                input_dict = {feature: row[feature] if pd.notna(row[feature]) else np.nan 
                             for feature in COLUMN_MAPPING.values()}
                
                if all(pd.isna(list(input_dict.values()))):
                    continue

                risk = predict_risk(input_dict)
                if isinstance(risk, dict) and "error" in risk:
                    return Response(risk, status=500)

                results.append(build_prediction_response(row["student_id"], row, risk))

            # Optional filtering by risk_level
            if risk_level is not None:
                results = [r for r in results if r["risk"] == risk_level]

            return Response({"predictions": results})

        except Exception as e:
            return Response({"error": f"Internal error: {str(e)}"}, status=500)
        finally:
            # Clean up temp files
            for f in temp_files:
                if os.path.exists(f):
                    os.unlink(f)

class GetAllStudents(APIView):
    authentication_classes = [IsAuthenticated]

    def get(self,request,pk):
        return Response(StudentSerializer(Student.objects.filter(classroom__id=pk),many=True).data)


class GetStudentsCount(APIView):
    authentication_classes = [IsAuthenticated]

    def get(self, request, pk):
        """
        Returns the count of students in a specific classroom.
        """
        try:
            # Check if the classroom exists to return a 404 if not found
            classroom = ClassRoom.objects.get(pk=pk)
            
            # Count the students related to this classroom
            total_students = Student.objects.filter(classroom=classroom).count()
            
            return Response({
                "classroom_id": pk,
                "total_students": total_students
            })
        except ClassRoom.DoesNotExist:
            return Response({"error": "Classroom not found."}, status=404)
        except Exception as e:
            return Response({"error": str(e)}, status=500)
    
class GetAverageAttendance(APIView):
    authentication_classes = [IsAuthenticated]

    def post(self, request):
        temp_files = []
        try:
            if 'attendance' not in request.FILES:
                return Response({"error": "No 'attendance' file was uploaded."}, status=400)
            
            uploaded_file = request.FILES['attendance']
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
                tmp.write(uploaded_file.read())
                temp_files.append(tmp.name)
                tmp_path = tmp.name

            try:
                # Attempt 1: Read as a modern XLSX file
                df = pd.read_excel(tmp_path, engine='openpyxl')
            except zipfile.BadZipFile:
                # Attempt 2: If the file is an older XLS format.
                try:
                    df = pd.read_excel(tmp_path, engine='xlrd')
                except Exception as e:
                    return Response({"error": f"Error reading attendance file. It appears to be an invalid Excel file format: {str(e)}"}, status=400)
            except Exception as e:
                return Response({"error": f"Error reading attendance file: {str(e)}"}, status=400)

            # Ensure the required column is in the file
            if "attendance_percentage" not in df.columns:
                # Assuming the ML model expects this specific column name
                return Response({"error": "The attendance file must contain a column named 'attendance_percentage'."}, status=400)
                
            # Calculate the average attendance, ignoring any NaN values
            avg_attendance = df['attendance_percentage'].mean()
            
            # Format the output
            if not pd.isna(avg_attendance):
                avg_attendance = round(avg_attendance, 2)

            return Response({
                "avg_attendance": avg_attendance
            })

        except Exception as e:
            return Response({"error": f"An internal error occurred: {str(e)}"}, status=500)
        finally:
            for f in temp_files:
                if os.path.exists(f):
                    os.unlink(f)

# ... (keep your other views below, like PredictStudentRisk) ...



class GetAverageMarks(APIView):
    authentication_classes = [IsAuthenticated]

    def post(self, request):
        temp_files = []
        try:
            if 'marks' not in request.FILES:
                return Response({"error": "No 'marks' file was uploaded."}, status=400)
            
            uploaded_file = request.FILES['marks']
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
                tmp.write(uploaded_file.read())
                temp_files.append(tmp.name)
                tmp_path = tmp.name

            try:
                # Attempt 1: Read as a modern XLSX file
                df = pd.read_excel(tmp_path, engine='openpyxl')
            except zipfile.BadZipFile:
                # Attempt 2: If the file is an older XLS format.
                try:
                    df = pd.read_excel(tmp_path, engine='xlrd')
                except Exception as e:
                    return Response({"error": f"Error reading marks file. It appears to be an invalid Excel file format: {str(e)}"}, status=400)
            except Exception as e:
                return Response({"error": f"Error reading marks file: {str(e)}"}, status=400)

            # Ensure the required column is in the file. Our model expects 'test_score'.
            if "test_score" not in df.columns:
                return Response({"error": "The marks file must contain a column named 'test_score'."}, status=400)
                
            # Calculate the average marks, ignoring any NaN values
            avg_marks = df['test_score'].mean()
            
            # Format the output
            if not pd.isna(avg_marks):
                avg_marks = round(avg_marks, 2)

            return Response({
                "avg_marks": avg_marks
            })

        except Exception as e:
            return Response({"error": f"An internal error occurred: {str(e)}"}, status=500)
        finally:
            for f in temp_files:
                if os.path.exists(f):
                    os.unlink(f)



