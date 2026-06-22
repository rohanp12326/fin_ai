"use client";
import Link from "next/link";

const features = [
  {
    icon: "📊",
    title: "Model Performance",
    desc: "Accuracy, Precision, Recall, F1-Score, ROC-AUC and confusion matrix analysis.",
    color: "var(--blue)",
  },
  {
    icon: "⚖️",
    title: "Fairness & Bias",
    desc: "Demographic parity, disparate impact, equal opportunity across protected groups.",
    color: "var(--amber)",
  },
  {
    icon: "🔍",
    title: "SHAP Explainability",
    desc: "Global and local model explanations using SHAP values and feature importance.",
    color: "var(--purple)",
  },
  {
    icon: "🔒",
    title: "Privacy Scanner",
    desc: "PII detection, sensitive attribute identification and data ethics review.",
    color: "var(--emerald)",
  },
  {
    icon: "🎯",
    title: "Risk Score (0–100)",
    desc: "Weighted governance risk score across all four responsible-AI dimensions.",
    color: "var(--red)",
  },
  {
    icon: "📄",
    title: "PDF Governance Report",
    desc: "Regulator-style downloadable report with 11 sections and policy recommendations.",
    color: "var(--blue-light)",
  },
];

const workflow = [
  { step: "1", title: "Upload Dataset", desc: "Upload your credit-risk CSV", icon: "📂" },
  { step: "2", title: "Train Model", desc: "Select model & target column", icon: "🤖" },
  { step: "3", title: "Evaluate", desc: "Fairness, privacy, explainability", icon: "📊" },
  { step: "4", title: "Report", desc: "Download PDF governance report", icon: "📋" },
];

export default function HomePage() {
  return (
    <div className="animate-fade">
      {/* Hero */}
      <div
        style={{
          background: "linear-gradient(135deg, rgba(59,130,246,0.08), rgba(139,92,246,0.06))",
          border: "1px solid var(--border)",
          borderRadius: "var(--radius-xl)",
          padding: "60px 48px",
          marginBottom: 40,
          position: "relative",
          overflow: "hidden",
        }}
      >
        {/* Glow orbs */}
        <div
          style={{
            position: "absolute",
            top: -80,
            right: -80,
            width: 300,
            height: 300,
            background: "radial-gradient(circle, rgba(59,130,246,0.15), transparent 70%)",
            borderRadius: "50%",
          }}
        />
        <div
          style={{
            position: "absolute",
            bottom: -60,
            left: -60,
            width: 200,
            height: 200,
            background: "radial-gradient(circle, rgba(139,92,246,0.12), transparent 70%)",
            borderRadius: "50%",
          }}
        />

        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 8,
            background: "rgba(59,130,246,0.1)",
            border: "1px solid rgba(59,130,246,0.3)",
            borderRadius: 20,
            padding: "6px 16px",
            marginBottom: 24,
            fontSize: 12,
            color: "var(--blue-light)",
            fontWeight: 600,
            letterSpacing: 1,
            textTransform: "uppercase" as const,
          }}
        >
          🏛️ RBI YP0626FIN01 – AI Governance Portfolio Project
        </div>

        <h1
          style={{
            fontSize: 52,
            fontWeight: 900,
            letterSpacing: -2,
            lineHeight: 1.1,
            marginBottom: 16,
            background: "linear-gradient(135deg, #e2e8f0 0%, #93c5fd 60%, #a78bfa 100%)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
          }}
        >
          FinAI Guard
        </h1>
        <p
          style={{
            fontSize: 20,
            color: "var(--text-secondary)",
            maxWidth: 560,
            marginBottom: 32,
            lineHeight: 1.6,
          }}
        >
          Responsible AI Governance Platform for Financial ML Models. Evaluate, audit, and report
          on credit-risk AI systems with regulator-grade rigor.
        </p>

        <div style={{ display: "flex", gap: 12, flexWrap: "wrap" as const }}>
          <Link href="/dataset" className="btn btn-primary btn-lg">
            🚀 Get Started – Upload Dataset
          </Link>
          <Link href="/evaluation" className="btn btn-secondary btn-lg">
            📊 View Dashboard
          </Link>
        </div>
      </div>

      {/* Workflow Steps */}
      <div className="card mb-8">
        <div className="section-title">How It Works</div>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4,1fr)",
            gap: 0,
            position: "relative",
          }}
        >
          {workflow.map((w, i) => (
            <div
              key={i}
              style={{
                padding: "24px 20px",
                textAlign: "center",
                borderRight: i < 3 ? "1px solid var(--border)" : "none",
                position: "relative",
              }}
            >
              <div style={{ fontSize: 36, marginBottom: 12 }}>{w.icon}</div>
              <div
                style={{
                  width: 32,
                  height: 32,
                  borderRadius: "50%",
                  background: "rgba(59,130,246,0.15)",
                  color: "var(--blue-light)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 13,
                  fontWeight: 800,
                  margin: "0 auto 12px",
                }}
              >
                {w.step}
              </div>
              <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 6 }}>{w.title}</div>
              <div style={{ fontSize: 12, color: "var(--text-muted)" }}>{w.desc}</div>
              {i < 3 && (
                <div
                  style={{
                    position: "absolute",
                    right: -12,
                    top: "50%",
                    transform: "translateY(-50%)",
                    color: "var(--text-muted)",
                    fontSize: 18,
                    zIndex: 1,
                  }}
                >
                  →
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Feature Cards */}
      <div className="section-title">Platform Capabilities</div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 16 }} className="stagger">
        {features.map((f, i) => (
          <div
            key={i}
            className="card"
            style={{
              borderLeft: `3px solid ${f.color}`,
              transition: "all 0.25s",
            }}
          >
            <div style={{ fontSize: 32, marginBottom: 12 }}>{f.icon}</div>
            <div style={{ fontWeight: 700, fontSize: 15, marginBottom: 6 }}>{f.title}</div>
            <div style={{ fontSize: 13, color: "var(--text-muted)", lineHeight: 1.6 }}>{f.desc}</div>
          </div>
        ))}
      </div>

      {/* Tech Stack */}
      <div className="card mt-6">
        <div className="section-title">Technology Stack</div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginTop: 8 }}>
          {[
            "FastAPI", "Python", "scikit-learn", "SHAP",
            "pandas", "SQLite", "WeasyPrint", "Next.js", "TypeScript", "Recharts",
          ].map((tech) => (
            <span key={tech} className="badge badge-blue">
              {tech}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
