"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const navItems = [
  { href: "/", label: "Home", icon: "🏠" },
  { href: "/dataset", label: "Dataset Upload", icon: "📂" },
  { href: "/train", label: "Train Model", icon: "🤖" },
  { href: "/evaluation", label: "Evaluation", icon: "📊" },
  { href: "/report", label: "Governance Report", icon: "📋" },
  { href: "/agent-audit", label: "Agent Audit", icon: "🧠", highlight: true },
];


export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <Link href="/" className="sidebar-logo-mark" style={{ textDecoration: "none" }}>
          <div className="sidebar-logo-icon">F</div>
          <div>
            <div className="sidebar-logo-text">FinAI Guard</div>
            <div className="sidebar-logo-sub">AI Governance Platform</div>
          </div>
        </Link>
      </div>

      <nav className="sidebar-nav">
        <div className="nav-section-label">Navigation</div>
        {navItems.map((item) => {
          const isHighlight = (item as any).highlight;
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`nav-link ${isActive ? "active" : ""}`}
              style={isHighlight ? {
                background: isActive ? "rgba(99,102,241,0.2)" : "rgba(99,102,241,0.08)",
                border: "1px solid rgba(99,102,241,0.25)",
                color: isActive ? "#a78bfa" : "#818cf8",
                marginTop: 8,
              } : {}}
            >
              <span>{item.icon}</span>
              <span>{item.label}</span>
              {isHighlight && (
                <span style={{ marginLeft: "auto", fontSize: 9, fontWeight: 700, background: "rgba(99,102,241,0.3)", color: "#c4b5fd", padding: "2px 6px", borderRadius: 8 }}>
                  NEW
                </span>
              )}
            </Link>
          );
        })}


        <div className="nav-section-label" style={{ marginTop: 32 }}>Workflow</div>
        <div style={{ padding: "0 8px" }}>
          {["Upload Dataset", "Train Model", "Run Evaluation", "Generate Report"].map(
            (step, i) => (
              <div
                key={i}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                  padding: "6px 0",
                  fontSize: 12,
                  color: "var(--text-muted)",
                }}
              >
                <div
                  style={{
                    width: 20,
                    height: 20,
                    borderRadius: "50%",
                    background: "rgba(59,130,246,0.15)",
                    color: "var(--blue-light)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontSize: 10,
                    fontWeight: 700,
                    flexShrink: 0,
                  }}
                >
                  {i + 1}
                </div>
                {step}
              </div>
            )
          )}
        </div>
      </nav>

      <div style={{ padding: "16px 20px", borderTop: "1px solid var(--border)" }}>
        <div style={{ fontSize: 11, color: "var(--text-muted)", lineHeight: 1.5 }}>
          <div style={{ fontWeight: 600, color: "var(--text-secondary)", marginBottom: 4 }}>
            RBI YP0626FIN01
          </div>
          AI Governance & Responsible ML for Financial Systems
        </div>
      </div>
    </aside>
  );
}
