"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const navItems = [
  { href: "/", label: "Home", icon: "🏠" },
  { href: "/dataset", label: "Dataset Upload", icon: "📂" },
  { href: "/train", label: "Train Model", icon: "🤖" },
  { href: "/evaluation", label: "Evaluation", icon: "📊" },
  { href: "/report", label: "Governance Report", icon: "📋" },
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
        {navItems.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className={`nav-link ${pathname === item.href ? "active" : ""}`}
          >
            <span>{item.icon}</span>
            <span>{item.label}</span>
          </Link>
        ))}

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
