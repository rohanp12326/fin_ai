"use client";
import { useState, useEffect } from "react";
import Link from "next/link";
import { runEvaluation, getDashboard } from "@/api/evaluationApi";
import RiskBadge from "@/components/RiskBadge";
import type { DashboardData, PrivacyFinding } from "@/types/evaluation";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  Cell,
} from "recharts";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

function RiskGauge({ score, level }: { score: number; level: string }) {
  const cls = level === "Low" ? "low" : level === "Medium" ? "medium" : "high";
  return (
    <div className="risk-gauge-container">
      <div style={{ fontSize: 12, color: "var(--text-muted)", textTransform: "uppercase", letterSpacing: 2, marginBottom: 8 }}>
        Governance Risk Score
      </div>
      <div className={`risk-score-display ${cls}`}>{Math.round(score)}</div>
      <div style={{ color: "var(--text-muted)", fontSize: 13 }}>/100</div>
      <div style={{ marginTop: 12 }}>
        <RiskBadge level={level} />
      </div>
    </div>
  );
}

const SEVERITY_COLOR: Record<string, string> = {
  High: "var(--red)",
  Medium: "var(--amber)",
  Low: "var(--emerald)",
};

function PrivacyFindingsTable({ findings }: { findings: PrivacyFinding[] }) {
  if (!findings || findings.length === 0) return null;
  return (
    <div className="card mb-6">
      <div className="section-title">Privacy &amp; Data Ethics Findings</div>
      <p style={{ fontSize: 12, color: "var(--text-muted)", marginBottom: 16 }}>
        Columns detected with PII, sensitive attributes, or proxy discrimination risk.
      </p>
      <div style={{ overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
          <thead>
            <tr style={{ borderBottom: "1px solid var(--border)" }}>
              {["Column", "Risk Type", "Severity", "Recommendation"].map((h) => (
                <th key={h} style={{ textAlign: "left", padding: "8px 12px", color: "var(--text-muted)", fontWeight: 600, fontSize: 11, textTransform: "uppercase", letterSpacing: 1 }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {findings.map((f, i) => (
              <tr key={i} style={{ borderBottom: "1px solid rgba(255,255,255,0.04)" }}>
                <td style={{ padding: "10px 12px", fontWeight: 600, fontFamily: "monospace", color: "var(--blue)" }}>{f.column_name}</td>
                <td style={{ padding: "10px 12px", color: "var(--text-secondary)" }}>{f.risk_type}</td>
                <td style={{ padding: "10px 12px" }}>
                  <span style={{
                    padding: "3px 10px", borderRadius: 999, fontSize: 11, fontWeight: 700,
                    background: `${SEVERITY_COLOR[f.severity]}22`,
                    color: SEVERITY_COLOR[f.severity],
                    border: `1px solid ${SEVERITY_COLOR[f.severity]}44`,
                  }}>{f.severity}</span>
                </td>
                <td style={{ padding: "10px 12px", color: "var(--text-muted)", fontSize: 12, lineHeight: 1.5 }}>{f.recommendation}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function EvaluationPage() {
  const [modelRunId, setModelRunId] = useState<string>("");
  const [sensitiveAttrs, setSensitiveAttrs] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<DashboardData | null>(null);
  const [privacyFindings, setPrivacyFindings] = useState<PrivacyFinding[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const id = localStorage.getItem("model_run_id") || "";
    const attrs = JSON.parse(localStorage.getItem("sensitive_attrs") || "[]");
    setModelRunId(id);
    setSensitiveAttrs(attrs);
    // Auto-load if already evaluated
    if (id) {
      getDashboard(id).then(setData).catch(() => {});
    }
  }, []);

  const handleEvaluate = async () => {
    if (!modelRunId) { setError("No model run found. Train a model first."); return; }
    setLoading(true);
    setError(null);
    try {
      const evalResult = await runEvaluation({ model_run_id: modelRunId, sensitive_attributes: sensitiveAttrs });
      // Capture privacy findings from the evaluation result
      setPrivacyFindings(evalResult.privacy_details || []);
      setData(await getDashboard(modelRunId));
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Evaluation failed");
    } finally {
      setLoading(false);
    }
  };

  const riskComponents = data?.risk ? [
    { name: "Performance", value: data.risk.performance_risk || 0, weight: "20%" },
    { name: "Fairness", value: data.risk.fairness_risk || 0, weight: "30%" },
    { name: "Explainability", value: data.risk.explainability_risk || 0, weight: "20%" },
    { name: "Privacy", value: data.risk.privacy_risk || 0, weight: "20%" },
    { name: "Oversight", value: data.risk.human_oversight_risk || 0, weight: "10%" },
  ] : [];

  return (
    <div className="animate-fade">
      <div className="page-header">
        <h1>Evaluation Dashboard</h1>
        <p>Full Responsible AI evaluation — fairness, privacy, explainability, and risk scoring.</p>
      </div>

      {/* Controls */}
      <div className="card mb-6">
        <div style={{ display: "flex", alignItems: "center", gap: 16, flexWrap: "wrap" }}>
          <div style={{ flex: 1 }}>
            <div className="form-label">Model Run ID</div>
            <input className="form-control" value={modelRunId} onChange={(e) => setModelRunId(e.target.value)} placeholder="Paste model run ID..." style={{ maxWidth: 360 }} />
          </div>
          <button className="btn btn-primary" onClick={handleEvaluate} disabled={loading || !modelRunId}>
            {loading ? <><div className="spinner" /> Evaluating...</> : "▶ Run Full Evaluation"}
          </button>
          {data && data.risk && (
            <Link href="/report" className="btn btn-success">
              📋 Generate Report
            </Link>
          )}
        </div>
        {error && <div className="alert alert-error mt-4">⚠️ {error}</div>}
      </div>

      {data && (
        <>
          {/* Risk Score Hero */}
          {data.risk && (
            <div className="grid-2 mb-6">
              <div className="card" style={{ display: "flex", alignItems: "center", justifyContent: "center" }}>
                <RiskGauge score={data.risk.final_risk_score} level={data.risk.risk_level} />
              </div>
              <div className="card">
                <div className="section-title">Approval Status</div>
                <div style={{ fontSize: 22, fontWeight: 800, marginBottom: 12, color: data.risk.risk_level === "Low" ? "var(--emerald)" : data.risk.risk_level === "Medium" ? "var(--amber)" : "var(--red)" }}>
                  {data.risk.approval_status}
                </div>
                {riskComponents.map((c) => (
                  <div key={c.name} style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 10 }}>
                    <div style={{ width: 110, fontSize: 11, color: "var(--text-muted)" }}>{c.name} ({c.weight})</div>
                    <div style={{ flex: 1, height: 8, background: "rgba(59,130,246,0.1)", borderRadius: 4, overflow: "hidden" }}>
                      <div style={{ height: "100%", width: `${c.value}%`, background: c.value > 60 ? "var(--red)" : c.value > 30 ? "var(--amber)" : "var(--emerald)", borderRadius: 4, transition: "width 0.8s ease" }} />
                    </div>
                    <div style={{ width: 42, textAlign: "right", fontSize: 11, fontWeight: 600, color: "var(--text-secondary)" }}>{Math.round(c.value)}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Performance Metrics */}
          {data.performance && (
            <div className="card mb-6">
              <div className="section-title">Model Performance</div>
              <div className="metric-grid">
                {[
                  { label: "Accuracy", v: data.performance.accuracy, fmt: (x: number) => (x * 100).toFixed(1) + "%" },
                  { label: "Precision", v: data.performance.precision, fmt: (x: number) => (x * 100).toFixed(1) + "%" },
                  { label: "Recall", v: data.performance.recall, fmt: (x: number) => (x * 100).toFixed(1) + "%" },
                  { label: "F1 Score", v: data.performance.f1_score, fmt: (x: number) => (x * 100).toFixed(1) + "%" },
                  { label: "ROC-AUC", v: data.performance.roc_auc, fmt: (x: number) => x?.toFixed(3) },
                ].map((m) => (
                  <div className="metric-card" key={m.label}>
                    <div className="metric-label">{m.label}</div>
                    <div className={`metric-value ${m.v >= 0.80 ? "good" : m.v >= 0.65 ? "warn" : "bad"}`}>{m.fmt(m.v)}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Feature Importance */}
          {data.top_features?.length > 0 && (
            <div className="card mb-6">
              <div className="section-title">Feature Importance (SHAP)</div>
              <div style={{ marginTop: 16 }}>
                {data.top_features.slice(0, 10).map((f) => {
                  const maxVal = data.top_features[0]?.importance || 1;
                  return (
                    <div className="feature-bar-row" key={f.feature}>
                      <div className="feature-name">{f.feature}</div>
                      <div className="feature-bar-bg">
                        <div className="feature-bar-fill" style={{ width: `${(f.importance / maxVal) * 100}%` }} />
                      </div>
                      <div className="feature-val">{f.importance.toFixed(3)}</div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Fairness Analysis */}
          {data.fairness?.length > 0 && (
            <div className="card mb-6">
              <div className="section-title">Fairness Analysis</div>
              {data.fairness.map((fr) => (
                <div key={fr.attribute} style={{ marginBottom: 28 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
                    <span style={{ fontWeight: 700, fontSize: 14 }}>Attribute: {fr.attribute}</span>
                    <RiskBadge level={fr.bias_level} />
                  </div>
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12, marginBottom: 12 }}>
                    <div className="metric-card">
                      <div className="metric-label">Demographic Parity</div>
                      <div className={`metric-value ${fr.demographic_parity_difference < 0.10 ? "good" : fr.demographic_parity_difference < 0.20 ? "warn" : "bad"}`}>
                        {fr.demographic_parity_difference?.toFixed(3)}
                      </div>
                      <div className="metric-sub">&lt;0.10 = Low</div>
                    </div>
                    <div className="metric-card">
                      <div className="metric-label">Disparate Impact</div>
                      <div className={`metric-value ${fr.disparate_impact_ratio > 0.80 ? "good" : fr.disparate_impact_ratio > 0.60 ? "warn" : "bad"}`}>
                        {fr.disparate_impact_ratio?.toFixed(3)}
                      </div>
                      <div className="metric-sub">&gt;0.80 = Low</div>
                    </div>
                    <div className="metric-card">
                      <div className="metric-label">Equal Opportunity</div>
                      <div className={`metric-value ${fr.equal_opportunity_difference < 0.10 ? "good" : "warn"}`}>
                        {fr.equal_opportunity_difference?.toFixed(3)}
                      </div>
                      <div className="metric-sub">&lt;0.10 = Low</div>
                    </div>
                  </div>
                  {fr.groups && Object.keys(fr.groups).length > 0 && (
                    <ResponsiveContainer width="100%" height={160}>
                      <BarChart data={Object.entries(fr.groups).map(([g, v]) => ({ group: g, approval: +(v.approval_rate * 100).toFixed(1) }))}>
                        <XAxis dataKey="group" tick={{ fill: "#64748b", fontSize: 11 }} />
                        <YAxis tick={{ fill: "#64748b", fontSize: 11 }} domain={[0, 100]} />
                        <Tooltip formatter={(v: unknown) => [`${v}%`, "Approval Rate"]} contentStyle={{ background: "#0d1f33", border: "1px solid rgba(59,130,246,0.2)", borderRadius: 8, color: "#e2e8f0" }} />
                        <Bar dataKey="approval" radius={[4, 4, 0, 0]}>
                          {Object.keys(fr.groups).map((_: string, idx: number) => (
                            <Cell key={idx} fill={["#3b82f6", "#f59e0b", "#10b981", "#ef4444"][idx % 4]} />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  )}
                </div>
              ))}
            </div>
          )}

          {/* ── Privacy Findings ── Gap 5b fix ── */}
          <PrivacyFindingsTable findings={privacyFindings} />

          {/* Key Risks */}
          {(data.risk?.key_risks ?? []).length > 0 && (
            <div className="card mb-6">
              <div className="section-title">Key Risks Identified</div>
              {(data.risk?.key_risks ?? []).map((r: string, i: number) => (
                <div key={i} style={{ display: "flex", gap: 10, padding: "10px 14px", background: "rgba(245,158,11,0.06)", border: "1px solid rgba(245,158,11,0.2)", borderRadius: "var(--radius-sm)", marginBottom: 8, fontSize: 13, color: "#fcd34d" }}>
                  <span>⚠</span> {r}
                </div>
              ))}
            </div>
          )}

          {/* CTA */}
          {data.risk && (
            <div style={{ textAlign: "center" }}>
              <Link href="/report" className="btn btn-primary btn-lg">
                📋 Generate Governance Report →
              </Link>
            </div>
          )}
        </>
      )}
    </div>
  );
}
