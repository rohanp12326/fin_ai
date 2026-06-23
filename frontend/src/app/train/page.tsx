"use client";
import { useState, useEffect } from "react";
import Link from "next/link";
import { trainModel } from "@/api/datasetApi";

const MODELS = [
  { value: "random_forest", label: "Random Forest", desc: "Best for mixed data, strong explainability" },
  { value: "logistic_regression", label: "Logistic Regression", desc: "Simple, highly interpretable" },
  { value: "decision_tree", label: "Decision Tree", desc: "Visual, easy to audit" },
];

export default function TrainPage() {
  const [datasetId, setDatasetId] = useState<string>("");
  const [columns, setColumns] = useState<any[]>([]);
  const [target, setTarget] = useState<string>("");
  const [modelType, setModelType] = useState("random_forest");
  const [sensitiveAttrs, setSensitiveAttrs] = useState<string[]>([]);
  const [testSize, setTestSize] = useState(0.2);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const id = localStorage.getItem("dataset_id") || "";
    const cols = JSON.parse(localStorage.getItem("dataset_columns") || "[]");
    setDatasetId(id);
    setColumns(cols);
    // Pre-select detected sensitive columns
    const sensitive = cols.filter((c: any) => c.is_sensitive).map((c: any) => c.name);
    setSensitiveAttrs(sensitive);
    
    // Automatically pre-select default_status or other common target columns if present
    const possibleTargets = ["default_status", "default", "defaulted", "target", "class", "label", "y"];
    const foundTarget = cols.find((c: any) => possibleTargets.includes(c.name.toLowerCase()));
    if (foundTarget) {
      setTarget(foundTarget.name);
    }
  }, []);

  const toggleAttr = (attr: string) => {
    setSensitiveAttrs((prev) =>
      prev.includes(attr) ? prev.filter((a) => a !== attr) : [...prev, attr]
    );
  };

  const handleTrain = async () => {
    if (!datasetId || !target) {
      setError("Please upload a dataset first and select a target column.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await trainModel({ dataset_id: datasetId, target_column: target, model_type: modelType, sensitive_columns: sensitiveAttrs, test_size: testSize });
      setResult(res);
      localStorage.setItem("model_run_id", res.model_run_id);
      localStorage.setItem("sensitive_attrs", JSON.stringify(sensitiveAttrs));
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const colNames = columns.map((c: any) => c.name);

  return (
    <div className="animate-fade">
      <div className="page-header">
        <h1>Train Model</h1>
        <p>Configure and train your credit-risk prediction model.</p>
      </div>

      {!datasetId && (
        <div className="alert alert-warning mb-6">
          ⚠️ No dataset found. <Link href="/dataset" style={{ color: "var(--amber)" }}>Upload a dataset first →</Link>
        </div>
      )}

      <div className="grid-2">
        {/* Config Panel */}
        <div>
          <div className="card mb-4">
            <div className="section-title">Configuration</div>
            
            <div className="form-group">
              <label className="form-label">Dataset ID</label>
              <input className="form-control" value={datasetId || "Not selected"} readOnly style={{ opacity: 0.7 }} />
            </div>

            <div className="form-group">
              <label className="form-label">Target Column *</label>
              <select className="form-control" value={target} onChange={(e) => setTarget(e.target.value)}>
                <option value="">-- Select target column --</option>
                {columns.map((c) => (
                  <option key={c.name} value={c.name}>
                    {c.name} ({c.dtype})
                  </option>
                ))}
              </select>
              <small style={{ display: "block", marginTop: 6, color: "var(--text-muted)", fontSize: 11 }}>
                Must be a binary classification column (exactly 2 unique values). For the sample dataset, choose <strong>default_status</strong>.
              </small>
            </div>

            <div className="form-group">
              <label className="form-label">Test Split ({(testSize * 100).toFixed(0)}%)</label>
              <input
                type="range" min="0.1" max="0.4" step="0.05"
                value={testSize}
                onChange={(e) => setTestSize(parseFloat(e.target.value))}
                style={{ width: "100%", accentColor: "var(--blue)" }}
              />
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: "var(--text-muted)", marginTop: 4 }}>
                <span>Train: {((1 - testSize) * 100).toFixed(0)}%</span>
                <span>Test: {(testSize * 100).toFixed(0)}%</span>
              </div>
            </div>
          </div>

          {/* Sensitive Attributes */}
          <div className="card mb-4">
            <div className="section-title">Sensitive Attributes for Fairness</div>
            <p style={{ fontSize: 12, color: "var(--text-muted)", marginBottom: 12 }}>
              Select columns to include in fairness evaluation.
            </p>
            <div className="tag-group">
              {colNames.filter(c => c !== target).map((col) => (
                <button
                  key={col}
                  className={`tag-check ${sensitiveAttrs.includes(col) ? "selected" : ""}`}
                  onClick={() => toggleAttr(col)}
                >
                  {col}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Model Selection */}
        <div>
          <div className="card mb-4">
            <div className="section-title">Select Model</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              {MODELS.map((m) => (
                <div
                  key={m.value}
                  onClick={() => setModelType(m.value)}
                  style={{
                    padding: "16px",
                    borderRadius: "var(--radius)",
                    border: `2px solid ${modelType === m.value ? "var(--blue)" : "var(--border)"}`,
                    background: modelType === m.value ? "rgba(59,130,246,0.08)" : "transparent",
                    cursor: "pointer",
                    transition: "all 0.2s",
                  }}
                >
                  <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 4 }}>{m.label}</div>
                  <div style={{ fontSize: 12, color: "var(--text-muted)" }}>{m.desc}</div>
                </div>
              ))}
            </div>
          </div>

          <button
            className="btn btn-primary btn-lg"
            onClick={handleTrain}
            disabled={loading || !datasetId || !target}
            style={{ width: "100%" }}
          >
            {loading ? <><div className="spinner" /> Training model...</> : "🤖 Train Model"}
          </button>
        </div>
      </div>

      {error && <div className="alert alert-error mt-4">⚠️ {error}</div>}

      {/* Results */}
      {result && (
        <div className="animate-fade mt-6">
          <div className="alert alert-success mb-6">
            ✅ Model trained! Run ID: <strong>{result.model_run_id}</strong>
          </div>
          <div className="card mb-6">
            <div className="section-title">Performance Metrics</div>
            <div className="metric-grid">
              {[
                { label: "Accuracy", value: (result.metrics.accuracy * 100).toFixed(1) + "%", color: result.metrics.accuracy >= 0.80 ? "good" : result.metrics.accuracy >= 0.70 ? "warn" : "bad" },
                { label: "Precision", value: (result.metrics.precision * 100).toFixed(1) + "%", color: result.metrics.precision >= 0.80 ? "good" : "warn" },
                { label: "Recall",    value: (result.metrics.recall * 100).toFixed(1) + "%", color: result.metrics.recall >= 0.75 ? "good" : "warn" },
                { label: "F1 Score",  value: (result.metrics.f1_score * 100).toFixed(1) + "%", color: result.metrics.f1_score >= 0.78 ? "good" : "warn" },
                { label: "ROC-AUC",  value: result.metrics.roc_auc?.toFixed(3), color: result.metrics.roc_auc >= 0.85 ? "good" : result.metrics.roc_auc >= 0.70 ? "warn" : "bad" },
                { label: "Test Rows", value: result.test_rows, color: "blue" },
              ].map((m, i) => (
                <div className="metric-card" key={i}>
                  <div className="metric-label">{m.label}</div>
                  <div className={`metric-value ${m.color}`}>{m.value}</div>
                </div>
              ))}
            </div>
          </div>
          <div style={{ textAlign: "center" }}>
            <Link href="/evaluation" className="btn btn-primary btn-lg">
              Run Responsible AI Evaluation →
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
