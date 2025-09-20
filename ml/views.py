# # ml/views.py
# from rest_framework.views import APIView
# from rest_framework.permissions import IsAuthenticated
# from rest_framework.response import Response
# from .utils import predict_risk
# import pandas as pd
# import numpy as np
# import tempfile
# import os
# import zipfile  # Import zipfile for specific exception handling

# class UploadExcelAndPredict(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         temp_files = []
#         try:
#             files = request.FILES
#             dataframes = {}
            
#             for key in ["attendance", "marks", "assignments", "fees"]:
#                 if key in files:
#                     # Create a temporary file to save the uploaded data
#                     with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
#                         for chunk in files[key].chunks():
#                             tmp.write(chunk)
#                         tmp_path = tmp.name
                    
#                     temp_files.append(tmp_path)
                    
#                     try:
#                         # Attempt 1: Read the file as a modern XLSX file using openpyxl
#                         df = pd.read_excel(tmp_path, engine='openpyxl')
#                     except zipfile.BadZipFile:
#                         # Attempt 2: If the file is not a zip file, it might be an older XLS format.
#                         # Try again with the 'xlrd' engine.
#                         try:
#                             df = pd.read_excel(tmp_path, engine='xlrd')
#                         except Exception as e:
#                             # If that also fails, the file is likely corrupted or not a valid Excel file.
#                             return Response({"error": f"Error reading {key} file. It appears to be an invalid Excel file format: {str(e)}"}, status=400)
#                     except Exception as e:
#                         # Catch any other general pandas-related reading errors
#                         return Response({"error": f"Error reading {key} file: {str(e)}"}, status=400)
                    
#                     if "student_id" not in df.columns:
#                         return Response({"error": f"'{key}' file must have a 'student_id' column."}, status=400)
                    
#                     # Ensure 'student_id' column is treated as strings for consistent merging
#                     df['student_id'] = df['student_id'].astype(str)
#                     dataframes[key] = df

#             if not dataframes:
#                 return Response({"error": "No valid Excel files uploaded. Please upload at least one of: attendance, marks, assignments, fees."}, status=400)

#             # Get the first dataframe to start the merge
#             first_key = next(iter(dataframes))
#             merged_df = dataframes[first_key].copy()
            
#             # Perform outer merge on all dataframes
#             for key, df in dataframes.items():
#                 if key != first_key:
#                     merged_df = pd.merge(merged_df, df, on="student_id", how="outer", suffixes=(None, f'_{key}'))

#             # Handle potential duplicate columns after merge
#             merged_df = merged_df.loc[:,~merged_df.columns.duplicated()]

#             results = []
#             if merged_df.empty:
#                 return Response({"error": "Data could not be merged successfully. Please check your student_id columns."}, status=400)

#             for _, row in merged_df.iterrows():
#                 input_dict = {
#                     "attendance": row.get("attendance", np.nan),
#                     "marks": row.get("test_score", np.nan),
#                     "assignments": row.get("assignments", np.nan),
#                     "fees": row.get("fees", np.nan)
#                 }
                
#                 # Skip the row if all values are missing to prevent model errors
#                 if all(pd.isna(list(input_dict.values()))):
#                     continue

#                 risk = predict_risk(input_dict)
#                 if isinstance(risk, dict) and "error" in risk:
#                     return Response(risk, status=500)
                    
#                 results.append({"student_id": row["student_id"], "risk": risk})

#             return Response({"predictions": results})

#         except Exception as e:
#             # Catch any unexpected errors and provide a 500 status code
#             return Response({"error": f"An internal error occurred: {str(e)}"}, status=500)
#         finally:
#             # Always clean up temporary files
#             for f in temp_files:
#                 if os.path.exists(f):
#                     os.unlink(f)


# ml/views.py
from rest_framework.views import APIView
from core.authentication import IsAuthenticated
from rest_framework.response import Response
from .utils import predict_risk
import pandas as pd
import numpy as np
from .serializers import *
import tempfile
import os
import zipfile  # Import zipfile for specific exception handling







class UploadExcelAndPredict(APIView):
    authentication_classes = [IsAuthenticated]

    def post(self, request):
        temp_files = []
        try:
            files = request.FILES
            dataframes = {}
            
            # This mapping connects the upload key to the model's expected column name
            column_mapping = {
                "attendance": "attendance_percentage",
                "marks": "test_score",
                "assignments": "assignments_submitted",
                "fees": "fees_pending_status"
            }

            for key in column_mapping.keys():
                if key in files:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
                        for chunk in files[key].chunks():
                            tmp.write(chunk)
                        tmp_path = tmp.name
                    
                    temp_files.append(tmp_path)
                    
                    try:
                        # Attempt 1: Read as a modern XLSX file
                        df = pd.read_excel(tmp_path, engine='openpyxl')
                    except zipfile.BadZipFile:
                        # Attempt 2: If the file is not a zip file, it might be an older XLS format.
                        try:
                            df = pd.read_excel(tmp_path, engine='xlrd')
                        except Exception as e:
                            return Response({"error": f"Error reading {key} file. It appears to be an invalid Excel file format: {str(e)}"}, status=400)
                    except Exception as e:
                        return Response({"error": f"Error reading {key} file: {str(e)}"}, status=400)
                    
                    # Ensure 'student_id' column exists
                    if "student_id" not in df.columns:
                        return Response({"error": f"'{key}' file must have a 'student_id' column."}, status=400)
                    
                    # Ensure 'student_id' column is treated as strings for consistent merging
                    df['student_id'] = df['student_id'].astype(str)
                    
                    # Identify the data columns besides 'student_id'
                    uploaded_columns = list(df.columns)
                    uploaded_columns.remove("student_id")
                    
                    if len(uploaded_columns) > 1:
                        return Response({"error": f"'{key}' file contains more than one data column besides 'student_id'. Please upload a file with only one relevant data column."}, status=400)
                    elif len(uploaded_columns) == 1:
                        # Get the name of the single data column, whatever it may be.
                        uploaded_data_column = uploaded_columns[0]
                        
                        # Rename this column to the one the model expects.
                        # This is the key to handling flexible column names.
                        df.rename(columns={uploaded_data_column: column_mapping[key]}, inplace=True)
                        dataframes[key] = df
                    else:
                        return Response({"error": f"'{key}' file must contain at least one data column besides 'student_id'."}, status=400)

            if not dataframes:
                return Response({"error": "No valid Excel files uploaded. Please upload at least one of: attendance, marks, assignments, fees."}, status=400)

            # Get the first dataframe to start the merge
            first_key = next(iter(dataframes))
            merged_df = dataframes[first_key].copy()
            
            # Perform outer merge on all dataframes
            for key, df in dataframes.items():
                if key != first_key:
                    merged_df = pd.merge(merged_df, df, on="student_id", how="outer", suffixes=(None, f'_{key}'))

            # Handle potential duplicate columns after merge
            merged_df = merged_df.loc[:, ~merged_df.columns.duplicated()]

            results = []
            if merged_df.empty:
                return Response({"error": "Data could not be merged successfully. Please check your student_id columns."}, status=400)

            # Get a list of the model's expected features
            model_features = list(column_mapping.values())
            
            for _, row in merged_df.iterrows():
                # Build the input dictionary with the model's feature names
                input_dict = {feature: row.get(feature, np.nan) for feature in model_features}
                
                # Skip the row if all values are missing to prevent model errors
                if all(pd.isna(list(input_dict.values()))):
                    continue

                risk = predict_risk(input_dict)
                if isinstance(risk, dict) and "error" in risk:
                    return Response(risk, status=500)
                    
                results.append({"student_id": row["student_id"], "risk": risk})

            return Response({"predictions": results})

        except Exception as e:
            return Response({"error": f"An internal error occurred: {str(e)}"}, status=500)
        finally:
            for f in temp_files:
                if os.path.exists(f):
                    os.unlink(f)


# ml/views.py



# ... (keep your existing UploadExcelAndPredict class above) ...

class PredictStudentRisk(APIView):
    authentication_classes = [IsAuthenticated]

    def post(self, request):
        try:
            # Get data from the request body
            data = request.data
            
            # This mapping connects the JSON keys to the model's expected column name
            column_mapping = {
                "attendance": "attendance_percentage",
                "marks": "test_score",
                "assignments": "assignments_submitted",
                "fees": "fees_pending_status"
            }
            
            # Check for required 'student_id'
            student_id = data.get("student_id")
            if not student_id:
                return Response({"error": "Missing 'student_id' in request body."}, status=400)

            # Build the input dictionary with the model's feature names
            input_dict = {
                column_mapping["attendance"]: data.get("attendance", np.nan),
                column_mapping["marks"]: data.get("marks", np.nan),
                column_mapping["assignments"]: data.get("assignments", np.nan),
                column_mapping["fees"]: data.get("fees", np.nan)
            }
            
            # Check if all values are missing
            if all(pd.isna(list(input_dict.values()))):
                return Response({"error": "No valid data provided for prediction."}, status=400)

            risk = predict_risk(input_dict)
            if isinstance(risk, dict) and "error" in risk:
                return Response(risk, status=500)

            return Response({
                "student_id": str(student_id),
                "risk": risk
            })
        except Exception as e:
            return Response({"error": f"An internal error occurred: {str(e)}"}, status=500)
        


# ml/views.py



class UploadExcelAndPredict(APIView):
    authentication_classes = [IsAuthenticated]

    # The 'risk_level' parameter is now passed directly from the URL.
    # We give it a default value of None so the URL without a risk level also works.
    def post(self, request, risk_level=None):
        temp_files = []
        try:
            # The risk_level is now available as a function parameter, so we don't need to get it from query_params.
            # We can use it directly in our filtering logic.
            
            files = request.FILES
            dataframes = {}
            
            column_mapping = {
                "attendance": "attendance_percentage",
                "marks": "test_score",
                "assignments": "assignments_submitted",
                "fees": "fees_pending_status"
            }

            for key in column_mapping.keys():
                if key in files:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
                        for chunk in files[key].chunks():
                            tmp.write(chunk)
                        tmp_path = tmp.name
                    
                    temp_files.append(tmp_path)
                    
                    try:
                        df = pd.read_excel(tmp_path, engine='openpyxl')
                    except zipfile.BadZipFile:
                        try:
                            df = pd.read_excel(tmp_path, engine='xlrd')
                        except Exception as e:
                            return Response({"error": f"Error reading {key} file. It appears to be an invalid Excel file format: {str(e)}"}, status=400)
                    except Exception as e:
                        return Response({"error": f"Error reading {key} file: {str(e)}"}, status=400)
                    
                    if "student_id" not in df.columns:
                        return Response({"error": f"'{key}' file must have a 'student_id' column."}, status=400)
                    
                    df['student_id'] = df['student_id'].astype(str)
                    
                    uploaded_columns = list(df.columns)
                    uploaded_columns.remove("student_id")
                    
                    if len(uploaded_columns) > 1:
                        return Response({"error": f"'{key}' file contains more than one data column besides 'student_id'. Please upload a file with only one relevant data column."}, status=400)
                    elif len(uploaded_columns) == 1:
                        uploaded_data_column = uploaded_columns[0]
                        df.rename(columns={uploaded_data_column: column_mapping[key]}, inplace=True)
                        dataframes[key] = df
                    else:
                        return Response({"error": f"'{key}' file must contain at least one data column besides 'student_id'."}, status=400)

            if not dataframes:
                return Response({"error": "No valid Excel files uploaded. Please upload at least one of: attendance, marks, assignments, fees."}, status=400)

            # Normalize student_id (trim whitespace) and prepare each dataframe to have a single
            # column with the model's expected feature name. Then concat on student_id index so
            # we keep columns aligned without accidental suffixing/duplication issues.
            for k in list(dataframes.keys()):
                df = dataframes[k]
                # ensure student_id is a stripped string
                df['student_id'] = df['student_id'].astype(str).str.strip()
                dataframes[k] = df

            # Build list of Series/DataFrames indexed by student_id with only the feature column
            concat_parts = []
            for key, df in dataframes.items():
                feature_col = column_mapping[key]
                # ensure the feature column exists (it should after rename step above)
                if feature_col not in df.columns:
                    # defensive: try to find any non-student_id column and rename
                    others = [c for c in df.columns if c != 'student_id']
                    if others:
                        df = df.rename(columns={others[0]: feature_col})
                part = df.set_index('student_id')[[feature_col]]
                concat_parts.append(part)

            if concat_parts:
                merged_df = pd.concat(concat_parts, axis=1, sort=False)
                merged_df.reset_index(inplace=True)
            else:
                merged_df = pd.DataFrame(columns=['student_id'] + list(column_mapping.values()))

            # Debug: show merged dataframe head to catch NaN issues early
            print("Merged dataframe for prediction:")
            try:
                print(merged_df.head().to_dict(orient='records'))
            except Exception:
                print(merged_df.head())

            results = []
            if merged_df.empty:
                return Response({"error": "Data could not be merged successfully. Please check your student_id columns."}, status=400)

            model_features = list(column_mapping.values())
            
            for _, row in merged_df.iterrows():
                input_dict = {feature: row.get(feature, np.nan) for feature in model_features}
                
                if all(pd.isna(list(input_dict.values()))):
                    continue

                risk = predict_risk(input_dict)
                if isinstance(risk, dict) and "error" in risk:
                    return Response(risk, status=500)
                    
                results.append({"student_id": row["student_id"], "risk": risk})

            # The filtering logic remains the same, but now it uses the function parameter
            final_results = []
            if risk_level is not None:
                for prediction in results:
                    if prediction['risk'] == risk_level:
                        final_results.append(prediction)
            else:
                final_results = results
            
            return Response({"predictions": final_results})

        except Exception as e:
            return Response({"error": f"An internal error occurred: {str(e)}"}, status=500)
        finally:
            for f in temp_files:
                if os.path.exists(f):
                    os.unlink(f)

class GetAllStudents(APIView):
    authentication_classes = [IsAuthenticated]

    def get(self,request,pk):
        return Response(StudentSerializer(Student.objects.filter(classroom__id=pk),many=True).data)



# your_app_name/api_views.py
from rest_framework.views import APIView
from core.authentication import IsAuthenticated
from rest_framework.response import Response
from core.models import ClassRoom, Student
from django.db.models import Count

# ... (all your other views, including your existing GetAllStudents) ...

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
    

# ml/views.py


# ... (keep your existing UploadExcelAndPredict class as it was before) ...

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


# ml/views.py

# ... (all your existing imports) ...
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import pandas as pd
import numpy as np
import tempfile
import os
import zipfile

# ... (keep your existing UploadExcelAndPredict and GetAverageAttendance classes) ...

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