"""
Integration test for the ReAct Agent governance audit loop.
Mocks the LLM client to return a predefined sequence of thoughts and tool calls
that emulate the agent discovering, predicting, and auditing the sklearn test fixture.
"""
import sys
import os
import asyncio
import json
import glob
from pathlib import Path

# Add backend directory to python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db.database import create_tables, SessionLocal
from app.models.model_run_model import ModelRun
from app.models.risk_model import RiskAssessment
from app.models.fairness_model import FairnessResult
from agent.agent_session import AgentSession, SessionStatus
from agent.agent_controller import AgentController


class MockLLMClient:
    """Simulates Gemini LLM function-calling response sequence."""
    def __init__(self, project_path: str, dataset_path: str, model_path: str):
        self.project_path = project_path
        self.dataset_path = dataset_path
        self.model_path = model_path
        self.step = 0
        self.model_run_id = None

    async def chat(self, system: str, messages: list, tools: list) -> dict:
        self.step += 1
        
        # Extract workspace path from system prompt
        workspace = None
        for line in system.splitlines():
            if line.startswith("Workspace     :"):
                workspace = line.split(":", 1)[1].strip()
        
        if not workspace:
            raise ValueError("Could not parse Workspace path from system prompt!")
        
        if self.step == 1:
            # Step 1: Find files to understand project structure
            return {
                "text": "First, let's list all files in the project to see where the code and models are.",
                "tool_call": {
                    "name": "find_files",
                    "args": {
                        "pattern": "*.py",
                        "root_path": self.project_path
                    },
                    "thought": "Find Python files in the project to locate the training and inference entry points."
                }
            }
        
        elif self.step == 2:
            # Step 2: Read predict.py to understand how to execute predictions
            return {
                "text": "I see a predict.py script. Let's read it to see how it loads the dataset and the model.",
                "tool_call": {
                    "name": "read_file",
                    "args": {
                        "path": f"{self.project_path}/predict.py"
                    },
                    "thought": "Read predict.py file contents."
                }
            }

        elif self.step == 3:
            # Step 3: Run the predictions script using the python file runner
            return {
                "text": "I will execute predict.py using the python file runner to generate predictions.json.",
                "tool_call": {
                    "name": "run_python_file",
                    "args": {
                        "file_path": f"{self.project_path}/predict.py",
                        "args": [self.dataset_path, self.model_path, f"{workspace}/predictions.json"]
                    },
                    "thought": "Run the inference script on the test dataset and output predictions to predictions.json."
                }
            }

        elif self.step == 4:
            # Step 4: Read predictions.json to get the values for registration
            return {
                "text": "Now, let's read the generated predictions.json file to parse predictions and features.",
                "tool_call": {
                    "name": "read_file",
                    "args": {
                        "path": f"{workspace}/predictions.json"
                    },
                    "thought": "Read predictions.json from workspace."
                }
            }

        elif self.step == 5:
            # Step 5: Register model run using the read values
            pred_file = f"{workspace}/predictions.json"
            if os.path.exists(pred_file):
                with open(pred_file, "r") as f:
                    preds = json.load(f)
            else:
                preds = {
                    "y_pred": [0] * 500,
                    "y_test": [0] * 500,
                    "X_test": [],
                    "feature_names": []
                }
                
            return {
                "text": "I will register the model run with the predictions and feature metrics.",
                "tool_call": {
                    "name": "register_agent_model_run",
                    "args": {
                        "target_column": "default_status",
                        "sensitive_columns": ["gender_enc", "age"],
                        "y_pred": preds.get("y_pred", []),
                        "y_test": preds.get("y_test", []),
                        "y_proba": preds.get("y_proba"),
                        "X_test_json": json.dumps(preds.get("X_test", [])),
                        "feature_names": preds.get("feature_names", []),
                        "model_object_path": self.model_path
                    },
                    "thought": "Register model run results."
                }
            }

        elif self.step == 6:
            # Step 6: Extract the model run ID from the register tool response
            # and trigger the governance audit.
            print("DEBUG step 6 messages:", json.dumps(messages, indent=2))
            for msg in reversed(messages):
                if msg.get("role") == "tool" and msg.get("tool_name") == "register_agent_model_run":
                    res = json.loads(msg["content"])
                    self.model_run_id = res.get("model_run_id")
            
            if not self.model_run_id:
                raise ValueError(f"Model run ID not found in tool history! Messages: {messages}")
                
            return {
                "text": f"Now I will execute the governance audit for model run: {self.model_run_id}",
                "tool_call": {
                    "name": "run_governance_audit",
                    "args": {
                        "model_run_id": self.model_run_id,
                        "sensitive_attributes": ["gender_enc", "age"]
                    },
                    "thought": "Execute fairness, explainability, risk scoring engines."
                }
            }

        elif self.step == 7:
            # Step 7: Generate PDF report
            return {
                "text": "Audit complete. Now let's generate the final PDF report.",
                "tool_call": {
                    "name": "generate_report",
                    "args": {
                        "model_run_id": self.model_run_id
                    },
                    "thought": "Create downloadable PDF report."
                }
            }

        else:
            # End loop
            return {
                "text": "The audit is complete and the PDF report has been generated successfully.",
                "tool_call": None
            }


async def main():
    print("🚀 Initializing Agent E2E Integration Test...")
    create_tables()
    db = SessionLocal()
    
    # 1. Resolve fixture paths
    backend_dir = Path(__file__).parent.parent
    project_path = str((backend_dir / "tests" / "fixtures" / "sample_sklearn_project").resolve())
    dataset_path = str((backend_dir / "tests" / "fixtures" / "sample_sklearn_project" / "data" / "credit_risk_dataset.csv").resolve())
    model_path = str((backend_dir / "tests" / "fixtures" / "sample_sklearn_project" / "models" / "credit_risk_model.pkl").resolve())
    
    print(f"   Project: {project_path}")
    print(f"   Dataset: {dataset_path}")
    print(f"   Model: {model_path}")
    
    # Verify files exist
    if not os.path.exists(project_path) or not os.path.exists(dataset_path) or not os.path.exists(model_path):
        print("❌ Error: Test fixture not found or model not trained! Please run train.py first.")
        sys.exit(1)
        
    # 2. Setup agent session
    session = AgentSession(
        session_id="ses_test_e2e_react",
        project_path=project_path,
        dataset_path=dataset_path,
        target_column="default_status",
        sensitive_columns=["gender_enc", "age"]
    )
    
    # 3. Create mock LLM client and controller
    mock_llm = MockLLMClient(project_path=project_path, dataset_path=dataset_path, model_path=model_path)
    controller = AgentController(db=db, llm_client=mock_llm)
    
    # 4. Start the background queue consumer log to monitor live events
    async def log_events():
        while True:
            event = await session.get_next_event()
            if event is None:
                if session.status in (SessionStatus.COMPLETE, SessionStatus.FAILED, SessionStatus.CANCELLED):
                    break
                continue
            
            if event["type"] == "step":
                print(f"   [Step {event['step_num']}] {event['tool']} ({event['status']})")
            elif event["type"] == "info":
                print(f"   [INFO] {event['message']}")
            elif event["type"] == "warning":
                print(f"   [WARN] {event['message']}")
            elif event["type"] == "complete":
                print(f"   ✅ [COMPLETE] Model Run ID: {event['model_run_id']}")
                break
            elif event["type"] == "failed":
                print(f"   ❌ [FAILED] {event['reason']}")
                break
    
    log_task = asyncio.create_task(log_events())
    
    # 5. Run the controller
    print("\n🎬 Running autonomous ReAct loop...")
    await controller.run(session)
    await log_task
    
    # 6. Database and file assertion checks
    print("\n🔍 Validating results...")
    
    if session.status != SessionStatus.COMPLETE:
        print(f"❌ Test Failed: Session ended with status {session.status}")
        sys.exit(1)
        
    model_run_id = session.model_run_id
    db_run = db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
    if not db_run:
        print("❌ Test Failed: ModelRun not created in DB")
        sys.exit(1)
    print(f"   ✓ ModelRun persisted in DB (Accuracy: {db_run.accuracy:.4f}, ROC-AUC: {db_run.roc_auc:.4f})")
    
    db_risk = db.query(RiskAssessment).filter(RiskAssessment.model_run_id == model_run_id).first()
    if not db_risk:
        print("❌ Test Failed: RiskAssessment not created in DB")
        sys.exit(1)
    print(f"   ✓ RiskAssessment persisted in DB (Score: {db_risk.final_risk_score}, Level: {db_risk.risk_level})")
    
    db_fairness = db.query(FairnessResult).filter(FairnessResult.model_run_id == model_run_id).all()
    if not db_fairness:
        print("❌ Test Failed: FairnessResult not created in DB")
        sys.exit(1)
    print(f"   ✓ FairnessResult records persisted in DB (Attributes: {[f.sensitive_attribute for f in db_fairness]})")
    
    # Verify PDF report exists
    from app.models.report_model import GovernanceReport
    db_report = db.query(GovernanceReport).filter(GovernanceReport.model_run_id == model_run_id).first()
    if not db_report:
        print("❌ Test Failed: GovernanceReport not created in DB")
        sys.exit(1)
    
    pdf_path = Path(db_report.report_path)
    if not pdf_path.exists():
        print(f"❌ Test Failed: PDF report does not exist at {pdf_path}")
        sys.exit(1)
    print(f"   ✓ PDF report successfully generated on disk ({pdf_path.stat().st_size} bytes)")
    
    print("\n🎉 Agent ReAct Loop End-to-End Test PASSED!")
    db.close()
    
    # Cleanup sandbox files
    if session.see:
        print("🧹 Cleaning up sandbox...")
        session.see.teardown()
        print("   ✓ Done.")


if __name__ == "__main__":
    asyncio.run(main())
