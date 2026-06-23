/**
 * RiskBadge – reusable badge for Low / Medium / High risk labels.
 * Extracted from evaluation/page.tsx and report/page.tsx per LLD §9.1.
 */

interface RiskBadgeProps {
  level: string;
}

export default function RiskBadge({ level }: RiskBadgeProps) {
  const cls =
    level === "Low"
      ? "badge-low"
      : level === "Medium"
      ? "badge-medium"
      : "badge-high";
  return <span className={`badge ${cls}`}>{level}</span>;
}
