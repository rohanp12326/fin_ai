"use client";
import { useState, useEffect } from "react";
import { generateReport } from "@/api/datasetApi";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

function RiskBadge({ level }: { level: string }) {
  const cls = level === "Low" ? "badge-low" : level === "Medium" ? "badge-medium" : "badge-high";
  return <span className={`badge ${cls}`}>{level}</span>;
}

export default function ReportPage() {
  const [modelRunId, setModelRunId] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const id = localStorage.getItem("model_run_id") || "";
    setModelRunId(id);
  }, []);

  const handleGenerate = async () => {
    if (!modelRunId) { setError("No model run found. Complete evaluation first."); return; }
    setLoading(true);
    setError(null);
    try {
      const res = await generateReport(modelRunId);
      setReport(res);
    } catch (e: any) { setError(e.message); }
    finally { setLoading(false); }
  };

  const handleDownload = () => {
    if (!report) return;
    window.open(`${API_BASE}/reports/${report.report_id}/download`, "_blank");
  };

  return (
    <div className="animate-fade">
      <div className="page-header">
        <h1>Governance Report</h1>
        <p>Generate a regulator-style AI governance PDF report with all findings and policy recommendations.</p>
      </div>

      {/* Generate Panel */}
      <div className="card mb-6">
        <div style={{ display: "flex", alignItems: "center", gap: 16, flexWrap: "wrap" }}>
          <div style={{ flex: 1 }}>
            <div className="form-label">Model Run ID</div>
            <input
              className="form-control"
              value={modelRunId}
              onChange={(e) => setModelRunId(e.target.value)}
              placeholder="Paste model run ID..."
              style={{ maxWidth: 400 }}
            />
          </div>
          <button
            className="btn btn-primary btn-lg"
            onClick={handleGenerate}
            disabled={loading || !modelRunId}
          >
            {loading ? <><div className="spinner" /> Generating...</> : "📋 Generate Report"}
          </button>
        </div>
        {error && <div className="alert alert-error mt-4">⚠️ {error}</div>}
      </div>

      {/* Report Preview */}
      {report && (
        <div className="animate-fade stagger">
          <div className="alert alert-success mb-6">
            ✅ Report generated! ID: <strong>{report.report_id}</strong>
          </div>

          {/* Summary Card */}
          <div
            style={{
              background: "linear-gradient(135deg, #0d1f33, #112540)",
              border: "1px solid var(--border)",
              borderRadius: "var(--radius-xl)",
              padding: "40px",
              marginBottom: 24,
              position: "relative",
              overflow: "hidden",
            }}
          >
            <div style={{ position: "absolute", top: -40, right: -40, width: 180, height: 180, background: "radial-gradient(circle, rgba(59,130,246,0.1), transparent 70%)", borderRadius: "50%" }} />
            <div style={{ fontSize: 11, textTransform: "uppercase", letterSpacing: 2, color: "var(--text-muted)", marginBottom: 8 }}>AI Governance Assessment Report</div>
            <div style={{ fontSize: 22, fontWeight: 800, marginBottom: 24 }}>{report.report_title}</div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 24 }}>
              <div>
                <div style={{ fontSize: 11, color: "var(--text-muted)", textTransform: "uppercase", letterSpacing: 1, marginBottom: 8 }}>Risk Score</div>
                <div style={{ fontSize: 48, fontWeight: 900, letterSpacing: -2, color: report.risk_level === "Low" ? "var(--emerald)" : report.risk_level === "Medium" ? "var(--amber)" : "var(--red)" }}>
                  {Math.round(report.final_risk_score)}
                </div>
                <div style={{ fontSize: 12, color: "var(--text-muted)" }}>out of 100</div>
              </div>
              <div>
                <div style={{ fontSize: 11, color: "var(--text-muted)", textTransform: "uppercase", letterSpacing: 1, marginBottom: 8 }}>Risk Level</div>
                <RiskBadge level={report.risk_level} />
              </div>
              <div>
                <div style={{ fontSize: 11, color: "var(--text-muted)", textTransform: "uppercase", letterSpacing: 1, marginBottom: 8 }}>Final Status</div>
                <div style={{ fontWeight: 700, fontSize: 14, color: report.approval_status === "Approved" ? "var(--emerald)" : report.approval_status === "Approved with Conditions" ? "var(--amber)" : "var(--red)" }}>
                  {report.approval_status}
                </div>
              </div>
            </div>
          </div>

          {/* Report Sections Preview */}
          <div className="card mb-6">
            <div className="section-title">Report Sections</div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12, marginTop: 16 }}>
              {[
                "1. Executive Summary",
                "2. Model Purpose",
                "3. Dataset Overview",
                "4. Model Performance",
                "5. Fairness & Bias Assessment",
                "6. Explainability Assessment",
                "7. Privacy & Data Ethics",
                "8. Governance Risk Score",
                "9. Human Oversight Recommendation",
                "10. Key Risks Identified",
                "11. Policy Recommendations",
              ].map((s) => (
                <div
                  key={s}
                  style={{
                    padding: "10px 14px",
                    background: "rgba(59,130,246,0.05)",
                    border: "1px solid var(--border)",
                    borderRadius: "var(--radius-sm)",
                    fontSize: 12,
                    color: "var(--text-secondary)",
                    display: "flex",
                    alignItems: "center",
                    gap: 8,
                  }}
                >
                  <span style={{ color: "var(--emerald)" }}>✓</span> {s}
                </div>
              ))}
            </div>
          </div>

          {/* Download Button */}
          <div style={{ textAlign: "center", padding: "24px 0" }}>
            <button
              className="btn btn-success btn-lg"
              onClick={handleDownload}
              style={{ fontSize: 17, padding: "18px 48px", gap: 12 }}
            >
              ⬇️ Download PDF Governance Report
            </button>
            <p style={{ marginTop: 12, fontSize: 12, color: "var(--text-muted)" }}>
              Report ID: {report.report_id}
            </p>
          </div>
        </div>
      )}

      {/* Info Cards */}
      {!report && (
        <div className="grid-2">
          <div className="card">
            <div style={{ fontSize: 28, marginBottom: 12 }}>📄</div>
            <div style={{ fontWeight: 700, marginBottom: 8 }}>What's in the Report?</div>
            <ul style={{ paddingLeft: 20, color: "var(--text-muted)", fontSize: 13, lineHeight: 2 }}>
              <li>Executive summary</li>
              <li>Dataset description & PII findings</li>
              <li>Model performance metrics & confusion matrix</li>
              <li>Fairness analysis with group-wise rates</li>
              <li>SHAP explainability summary</li>
              <li>Privacy & data ethics review</li>
              <li>Governance risk score (0–100)</li>
              <li>Policy recommendations</li>
            </ul>
          </div>
          <div className="card">
            <div style={{ fontSize: 28, marginBottom: 12 }}>📋</div>
            <div style={{ fontWeight: 700, marginBottom: 8 }}>Prerequisites</div>
            <div style={{ color: "var(--text-muted)", fontSize: 13, lineHeight: 2 }}>
              <div>1. ✅ Upload a dataset (Dataset page)</div>
              <div>2. ✅ Train a model (Train page)</div>
              <div>3. ✅ Run full evaluation (Evaluation page)</div>
              <div>4. 📋 Generate report here</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
