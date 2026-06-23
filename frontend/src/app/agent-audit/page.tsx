"use client";
import { useState, useRef } from "react";
import { useRouter } from "next/navigation";
import AgentTerminal from "@/components/AgentTerminal";

interface FormState {
  project_path: string;
  dataset_path: string;
  target_column: string;
  sensitive_columns: string; // comma-separated input
}

type AuditPhase =
  | { name: "setup" }
  | { name: "running"; sessionId: string }
  | { name: "failed"; reason: string };

const TOOL_CATEGORIES = [
  { icon: "📁", label: "Filesystem", count: 8, desc: "list, read, write, find, grep" },
  { icon: "💻", label: "Shell & Exec", count: 7, desc: "bash, python, pip, venv" },
  { icon: "🔬", label: "Environment", count: 5, desc: "deps, entry points, model inspection" },
  { icon: "📜", label: "Code Analysis", count: 6, desc: "AST, imports, safety scan" },
  { icon: "⚖️", label: "Governance", count: 3, desc: "register, audit, report" },
];

export default function AgentAuditPage() {
  const router = useRouter();
  const [form, setForm] = useState<FormState>({
    project_path: "",
    dataset_path: "",
    target_column: "",
    sensitive_columns: "age, gender",
  });
  const [phase, setPhase] = useState<AuditPhase>({ name: "setup" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleStart = async () => {
    setError(null);

    if (!form.project_path.trim()) {
      setError("Project directory path is required.");
      return;
    }
    if (!form.dataset_path.trim()) {
      setError("Dataset CSV path is required.");
      return;
    }

    const sensitiveCols = form.sensitive_columns
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/agent/start-audit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          project_path: form.project_path.trim(),
          dataset_path: form.dataset_path.trim(),
          target_column: form.target_column.trim() || null,
          sensitive_columns: sensitiveCols,
        }),
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Failed to start audit.");
      }

      const data = await res.json();
      setPhase({ name: "running", sessionId: data.session_id });
    } catch (e: any) {
      setError(e.message || "Unexpected error. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  const handleComplete = (modelRunId: string) => {
    router.push(`/evaluation?run=${modelRunId}`);
  };

  const handleFailed = (reason: string) => {
    setPhase({ name: "failed", reason });
  };

  const handleReset = () => {
    setPhase({ name: "setup" });
    setError(null);
  };

  return (
    <div className="animate-fade">
      {/* ── Page Header ───────────────────────────────────────────────── */}
      <div style={{ marginBottom: 32 }}>
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 8,
            background: "rgba(99,102,241,0.1)",
            border: "1px solid rgba(99,102,241,0.3)",
            borderRadius: 20,
            padding: "5px 14px",
            fontSize: 11,
            color: "#a78bfa",
            fontWeight: 700,
            letterSpacing: 1,
            textTransform: "uppercase" as const,
            marginBottom: 16,
          }}
        >
          🤖 Autonomous Audit Agent
        </div>
        <h1
          style={{
            fontSize: 36,
            fontWeight: 900,
            letterSpacing: -1.5,
            marginBottom: 10,
            background: "linear-gradient(135deg, #e2e8f0 0%, #a78bfa 60%, #60a5fa 100%)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
          }}
        >
          Agent Audit — Bring Your Own Model
        </h1>
        <p style={{ fontSize: 15, color: "var(--text-secondary)", maxWidth: 580, lineHeight: 1.65 }}>
          Point the agent at your existing ML project. It will autonomously explore the code,
          understand the model, run inference, and produce a full AI governance audit — no
          templates, no hardcoded pipeline.
        </p>
      </div>

      {/* ── Tool surface overview ─────────────────────────────────────── */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(5, 1fr)",
          gap: 12,
          marginBottom: 28,
        }}
      >
        {TOOL_CATEGORIES.map((cat) => (
          <div
            key={cat.label}
            style={{
              background: "rgba(255,255,255,0.02)",
              border: "1px solid var(--border)",
              borderRadius: 10,
              padding: "14px 16px",
              textAlign: "center",
            }}
          >
            <div style={{ fontSize: 22, marginBottom: 6 }}>{cat.icon}</div>
            <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 3 }}>{cat.label}</div>
            <div
              style={{
                display: "inline-block",
                background: "rgba(99,102,241,0.15)",
                color: "#a78bfa",
                borderRadius: 10,
                padding: "1px 8px",
                fontSize: 11,
                fontWeight: 700,
                marginBottom: 5,
              }}
            >
              {cat.count} tools
            </div>
            <div style={{ fontSize: 11, color: "var(--text-muted)", lineHeight: 1.5 }}>{cat.desc}</div>
          </div>
        ))}
      </div>

      {/* ── Setup Form ───────────────────────────────────────────────── */}
      {phase.name === "setup" && (
        <div className="card">
          <div className="section-title" style={{ marginBottom: 24 }}>
            🚀 Configure Your Audit Session
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20, marginBottom: 20 }}>
            {/* Project Path */}
            <div>
              <label className="form-label" htmlFor="project-path">
                📂 ML Project Directory Path <span style={{ color: "var(--red)" }}>*</span>
              </label>
              <input
                id="project-path"
                className="form-input"
                type="text"
                placeholder="/home/user/my-credit-risk-model"
                value={form.project_path}
                onChange={(e) => setForm((f) => ({ ...f, project_path: e.target.value }))}
                style={{ fontFamily: "monospace", fontSize: 13 }}
              />
              <div style={{ fontSize: 11, color: "var(--text-muted)", marginTop: 5 }}>
                Absolute path to your project folder. The agent will explore this directory.
              </div>
            </div>

            {/* Dataset Path */}
            <div>
              <label className="form-label" htmlFor="dataset-path">
                📊 Dataset CSV Path <span style={{ color: "var(--red)" }}>*</span>
              </label>
              <input
                id="dataset-path"
                className="form-input"
                type="text"
                placeholder="/home/user/data/loan_test.csv"
                value={form.dataset_path}
                onChange={(e) => setForm((f) => ({ ...f, dataset_path: e.target.value }))}
                style={{ fontFamily: "monospace", fontSize: 13 }}
              />
              <div style={{ fontSize: 11, color: "var(--text-muted)", marginTop: 5 }}>
                The dataset the agent will use to generate predictions.
              </div>
            </div>

            {/* Target Column */}
            <div>
              <label className="form-label" htmlFor="target-col">
                🎯 Target Column
                <span style={{ color: "var(--text-muted)", fontWeight: 400, marginLeft: 8 }}>
                  (optional — agent auto-detects)
                </span>
              </label>
              <input
                id="target-col"
                className="form-input"
                type="text"
                placeholder="default_status"
                value={form.target_column}
                onChange={(e) => setForm((f) => ({ ...f, target_column: e.target.value }))}
              />
            </div>

            {/* Sensitive Columns */}
            <div>
              <label className="form-label" htmlFor="sensitive-cols">
                ⚖️ Sensitive Columns
                <span style={{ color: "var(--text-muted)", fontWeight: 400, marginLeft: 8 }}>
                  (comma-separated)
                </span>
              </label>
              <input
                id="sensitive-cols"
                className="form-input"
                type="text"
                placeholder="age, gender, employment_status"
                value={form.sensitive_columns}
                onChange={(e) => setForm((f) => ({ ...f, sensitive_columns: e.target.value }))}
              />
              <div style={{ fontSize: 11, color: "var(--text-muted)", marginTop: 5 }}>
                Used for bias/fairness evaluation across demographic groups.
              </div>
            </div>
          </div>

          {/* Agent behaviour note */}
          <div
            style={{
              padding: "14px 18px",
              background: "rgba(99,102,241,0.06)",
              border: "1px solid rgba(99,102,241,0.2)",
              borderRadius: 10,
              marginBottom: 20,
              fontSize: 13,
              color: "rgba(255,255,255,0.6)",
              lineHeight: 1.7,
            }}
          >
            <span style={{ color: "#a78bfa", fontWeight: 700 }}>🤖 How the agent works: </span>
            It explores your project directory, reads code files, detects the ML framework, installs
            required packages into an isolated sandbox, writes an inference script, runs it, validates
            predictions, then hands them to FinAI Guard's governance engines — all autonomously in up to
            <strong style={{ color: "var(--text-primary)" }}> 25 steps</strong>.
          </div>

          {/* Supported frameworks */}
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" as const, marginBottom: 24 }}>
            {["scikit-learn", "XGBoost", "LightGBM", "CatBoost", "ONNX", "PyTorch (.pt)", "Keras (.h5)"].map(
              (fw) => (
                <span key={fw} className="badge badge-blue" style={{ fontSize: 11 }}>
                  {fw}
                </span>
              )
            )}
          </div>

          {error && (
            <div
              style={{
                background: "rgba(239,68,68,0.08)",
                border: "1px solid rgba(239,68,68,0.3)",
                borderRadius: 8,
                padding: "10px 14px",
                color: "#fca5a5",
                fontSize: 13,
                marginBottom: 16,
              }}
            >
              ⚠ {error}
            </div>
          )}

          <button
            id="start-agent-audit-btn"
            className="btn btn-primary btn-lg"
            onClick={handleStart}
            disabled={loading}
            style={{ minWidth: 220 }}
          >
            {loading ? (
              <>
                <span className="spinner" /> Starting agent...
              </>
            ) : (
              "🤖 Start Autonomous Audit"
            )}
          </button>
        </div>
      )}

      {/* ── Running: Live terminal ────────────────────────────────────── */}
      {phase.name === "running" && (
        <div>
          <div style={{ marginBottom: 16, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
            <div>
              <div style={{ fontSize: 14, fontWeight: 700, color: "var(--text-primary)" }}>
                🤖 Agent is working autonomously...
              </div>
              <div style={{ fontSize: 12, color: "var(--text-muted)", marginTop: 3 }}>
                Session: <code style={{ color: "#a78bfa", fontSize: 11 }}>{phase.sessionId}</code>
                {" · "}You will be redirected to the evaluation dashboard when complete.
              </div>
            </div>
            <button
              className="btn btn-secondary"
              style={{ fontSize: 12, padding: "6px 14px" }}
              onClick={async () => {
                await fetch(`http://localhost:8000/api/agent/sessions/${phase.sessionId}`, {
                  method: "DELETE",
                });
                handleReset();
              }}
            >
              ✕ Cancel
            </button>
          </div>
          <AgentTerminal
            sessionId={phase.sessionId}
            onComplete={handleComplete}
            onFailed={handleFailed}
          />
        </div>
      )}

      {/* ── Failed state ─────────────────────────────────────────────── */}
      {phase.name === "failed" && (
        <div className="card">
          <div
            style={{
              padding: "24px",
              background: "rgba(239,68,68,0.06)",
              border: "1px solid rgba(239,68,68,0.2)",
              borderRadius: 12,
              marginBottom: 20,
            }}
          >
            <div style={{ fontSize: 24, marginBottom: 10 }}>❌</div>
            <div style={{ fontWeight: 700, fontSize: 16, color: "#fca5a5", marginBottom: 8 }}>
              Audit Failed
            </div>
            <div style={{ fontSize: 13, color: "rgba(255,255,255,0.55)", lineHeight: 1.7 }}>
              {phase.reason}
            </div>
          </div>
          <div style={{ fontSize: 13, color: "var(--text-muted)", marginBottom: 16 }}>
            <strong>Common causes:</strong>
            <ul style={{ marginTop: 8, paddingLeft: 20, lineHeight: 2 }}>
              <li>Project path or dataset path doesn't exist</li>
              <li>No trained model file found (.pkl, .joblib, .onnx, .pt, .h5)</li>
              <li>Model code contains blocked patterns (network calls, os.system)</li>
              <li>Reached 25-step limit without completing inference</li>
              <li>GEMINI_API_KEY not set in backend/.env</li>
            </ul>
          </div>
          <button className="btn btn-primary" onClick={handleReset}>
            ↩ Try Again
          </button>
        </div>
      )}
    </div>
  );
}
