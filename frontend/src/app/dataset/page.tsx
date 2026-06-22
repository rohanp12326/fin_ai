"use client";
import { useState, useRef, useCallback } from "react";
import Link from "next/link";
import { uploadDataset } from "@/api/datasetApi";

export default function DatasetPage() {
  const [file, setFile] = useState<File | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback((f: File) => {
    if (!f.name.endsWith(".csv")) {
      setError("Only .csv files are supported.");
      return;
    }
    setFile(f);
    setError(null);
    setResult(null);
  }, []);

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const f = e.dataTransfer.files[0];
    if (f) handleFile(f);
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      const data = await uploadDataset(file);
      setResult(data);
      localStorage.setItem("dataset_id", data.dataset_id);
      localStorage.setItem("dataset_columns", JSON.stringify(data.column_details || []));
    } catch (e: any) {
      setError(e.message);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="animate-fade">
      <div className="page-header">
        <h1>Dataset Upload</h1>
        <p>Upload your credit-risk CSV dataset. We'll profile it, detect sensitive columns, and check for PII.</p>
      </div>

      {/* Upload Box */}
      <div className="card mb-6">
        <div
          className={`upload-box ${dragOver ? "drag-over" : ""}`}
          onClick={() => fileRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
        >
          <input
            ref={fileRef}
            type="file"
            accept=".csv"
            style={{ display: "none" }}
            onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
          />
          <div className="upload-box-icon">📂</div>
          {file ? (
            <>
              <div className="upload-box-title" style={{ color: "var(--blue-light)" }}>
                ✓ {file.name}
              </div>
              <div className="upload-box-sub">{(file.size / 1024).toFixed(1)} KB</div>
            </>
          ) : (
            <>
              <div className="upload-box-title">Drop your CSV here or click to browse</div>
              <div className="upload-box-sub">Max 20 MB · Minimum 100 rows · CSV format</div>
            </>
          )}
        </div>

        {error && (
          <div className="alert alert-error mt-4">⚠️ {error}</div>
        )}

        {file && !result && (
          <div style={{ marginTop: 16, textAlign: "center" }}>
            <button
              className="btn btn-primary btn-lg"
              onClick={handleUpload}
              disabled={uploading}
            >
              {uploading ? (
                <><div className="spinner" /> Analyzing dataset...</>
              ) : (
                "🚀 Upload & Analyze"
              )}
            </button>
          </div>
        )}
      </div>

      {/* Results */}
      {result && (
        <div className="animate-fade stagger">
          <div className="alert alert-success mb-6">
            ✅ Dataset uploaded successfully! ID: <strong>{result.dataset_id}</strong>
          </div>

          {/* Stats */}
          <div className="metric-grid mb-6">
            <div className="metric-card" style={{ "--accent-color": "var(--blue)" } as any}>
              <div className="metric-label">Rows</div>
              <div className="metric-value blue">{result.rows?.toLocaleString()}</div>
            </div>
            <div className="metric-card" style={{ "--accent-color": "var(--blue)" } as any}>
              <div className="metric-label">Columns</div>
              <div className="metric-value blue">{result.columns}</div>
            </div>
            <div className="metric-card" style={{ "--accent-color": "var(--amber)" } as any}>
              <div className="metric-label">Sensitive</div>
              <div className="metric-value warn">{result.detected_sensitive_columns?.length || 0}</div>
            </div>
            <div className="metric-card" style={{ "--accent-color": result.detected_pii_columns?.length > 0 ? "var(--red)" : "var(--emerald)" } as any}>
              <div className="metric-label">PII Cols</div>
              <div className={`metric-value ${result.detected_pii_columns?.length > 0 ? "bad" : "good"}`}>
                {result.detected_pii_columns?.length || 0}
              </div>
            </div>
          </div>

          {/* Column Details */}
          <div className="card mb-6">
            <div className="section-title">Column Profile</div>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Column</th>
                  <th>Type</th>
                  <th>Missing</th>
                  <th>Sensitive</th>
                  <th>PII</th>
                </tr>
              </thead>
              <tbody>
                {result.column_details?.map((col: any) => (
                  <tr key={col.name}>
                    <td style={{ fontWeight: 600, color: "var(--text-primary)" }}>{col.name}</td>
                    <td style={{ fontFamily: "monospace", fontSize: 12 }}>{col.dtype}</td>
                    <td>{col.missing_count > 0 ? <span style={{ color: "var(--amber)" }}>{col.missing_count}</span> : <span style={{ color: "var(--emerald)" }}>0</span>}</td>
                    <td>{col.is_sensitive ? <span className="badge badge-medium">Yes</span> : <span style={{ color: "var(--text-muted)" }}>—</span>}</td>
                    <td>{col.is_pii ? <span className="badge badge-high">PII</span> : <span style={{ color: "var(--text-muted)" }}>—</span>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Warnings */}
          {result.detected_pii_columns?.length > 0 && (
            <div className="alert alert-warning mb-6">
              ⚠️ <strong>PII Detected:</strong> {result.detected_pii_columns.join(", ")}. 
              Consider removing these columns before model training.
            </div>
          )}

          {/* CTA */}
          <div style={{ textAlign: "center" }}>
            <Link href="/train" className="btn btn-primary btn-lg">
              Continue to Model Training →
            </Link>
          </div>
        </div>
      )}

      {/* Sample dataset tip */}
      {!result && (
        <div className="card" style={{ borderColor: "rgba(59,130,246,0.3)" }}>
          <div style={{ fontWeight: 600, marginBottom: 8, color: "var(--blue-light)" }}>
            💡 Sample Dataset Available
          </div>
          <p style={{ fontSize: 13, color: "var(--text-muted)", marginBottom: 12 }}>
            Use the pre-built sample credit-risk dataset with 1,000 rows including age, gender,
            income, credit history, and default status — perfect for demonstrating fairness analysis.
          </p>
          <code style={{ fontSize: 11, color: "var(--text-muted)", display: "block" }}>
            data/sample_credit_data.csv
          </code>
        </div>
      )}
    </div>
  );
}
