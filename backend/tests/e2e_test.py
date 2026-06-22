"""
End-to-end integration test: upload → train → evaluate → report
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app.db.database import create_tables, SessionLocal
from app.services.dataset_service import DatasetService
from app.services.model_service import ModelService
from app.services.evaluation_service import EvaluationService
from app.services.report_service import ReportService

class FakeUpload:
    def __init__(self, path):
        self.filename = os.path.basename(path)
        self.file = open(path, "rb")

create_tables()
db = SessionLocal()

print("1. Uploading dataset...")
svc = DatasetService(db)
fake = FakeUpload("/run/media/rohan-patil/Local Disc2/2026 Learnings/projects/FinAI/data/sample_credit_data.csv")
profile = svc.upload_dataset(fake)
fake.file.close()
dataset_id = profile["dataset_id"]
print(f"   ✅ Dataset ID: {dataset_id} — {profile['rows']} rows, {profile['columns']} cols")
print(f"   Sensitive: {profile['detected_sensitive_columns']}")
print(f"   PII: {profile['detected_pii_columns']}")

print("\n2. Training model...")
msvc = ModelService(db)
result = msvc.train_model(dataset_id, "default_status", "random_forest", ["gender", "age", "location"], 0.2)
model_run_id = result["model_run_id"]
print(f"   ✅ Model Run ID: {model_run_id}")
print(f"   Accuracy: {result['metrics']['accuracy']:.4f}")
print(f"   ROC-AUC: {result['metrics']['roc_auc']:.4f}")

print("\n3. Running full evaluation...")
esvc = EvaluationService(db)
eval_result = esvc.run_full_evaluation(model_run_id, ["gender", "age", "location"])
print(f"   ✅ Risk Score: {eval_result['risk_summary']['final_risk_score']}")
print(f"   Risk Level: {eval_result['risk_summary']['risk_level']}")
print(f"   Approval: {eval_result['risk_summary']['approval_status']}")
print(f"   Bias (gender): {next((f['bias_level'] for f in eval_result['fairness_details'] if f['attribute']=='gender'), 'N/A')}")

print("\n4. Generating report...")
rsvc = ReportService(db)
report = rsvc.generate_report(model_run_id)
print(f"   ✅ Report ID: {report['report_id']}")
print(f"   Download URL: {report['download_url']}")

print("\n🎉 End-to-end test PASSED!")
db.close()
