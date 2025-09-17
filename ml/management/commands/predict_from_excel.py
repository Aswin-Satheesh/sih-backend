import os
import pandas as pd
import numpy as np
from django.core.management.base import BaseCommand
from django.conf import settings
from ml.utils import predict_risk

class Command(BaseCommand):
    help = "Merge Excel files and run predictions for each student"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dir", type=str, default="data",
            help="Directory under project BASE_DIR containing Excel files"
        )

    def handle(self, *args, **options):
        base = os.path.join(settings.BASE_DIR, options["dir"])

        # expected files
        attendance_f = os.path.join(base, "attendance.xlsx")
        marks_f = os.path.join(base, "marks.xlsx")
        assignments_f = os.path.join(base, "assignments.xlsx")
        fees_f = os.path.join(base, "fees.xlsx")

        files = {
            "attendance": attendance_f,
            "marks": marks_f,
            "assignments": assignments_f,
            "fees": fees_f,
        }

        dfs = []
        for key, path in files.items():
            if os.path.exists(path):
                df = pd.read_excel(path)
                # ensure student_id is present
                if "student_id" not in df.columns:
                    self.stdout.write(self.style.ERROR(f"{path} missing student_id column"))
                    return
                dfs.append(df)
            else:
                self.stdout.write(self.style.WARNING(f"Missing {key} file: {path}"))

        if not dfs:
            self.stdout.write(self.style.ERROR("No input files found"))
            return

        # merge all files on student_id
        merged = dfs[0]
        for df in dfs[1:]:
            merged = merged.merge(df, on="student_id", how="outer")

        results = []
        for _, row in merged.iterrows():
            input_dict = {
                "attendance": row.get("attendance", np.nan),
                "marks": row.get("marks", np.nan),
                "assignments": row.get("assignments", np.nan),
                "fees": row.get("fees", np.nan),
            }
            try:
                risk = predict_risk(input_dict)
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error for student {row.get('student_id')}: {e}"))
                risk = None

            results.append({"student_id": row.get("student_id"), "risk": risk})

        # save results
        out = os.path.join(base, "predictions.xlsx")
        pd.DataFrame(results).to_excel(out, index=False)
        self.stdout.write(self.style.SUCCESS(f"Predictions saved to {out}"))
