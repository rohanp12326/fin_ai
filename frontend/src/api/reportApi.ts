/**
 * Report API client (LLD §9.1 – reportApi.ts)
 */
import type { ReportGenerateRequest, ReportResponse } from "@/types/report";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export async function generateReport(
  modelRunId: string
): Promise<ReportResponse> {
  const payload: ReportGenerateRequest = { model_run_id: modelRunId };
  const res = await fetch(`${API_BASE}/reports/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Report generation failed");
  }
  return res.json();
}

export async function getReportInfo(reportId: string): Promise<unknown> {
  const res = await fetch(`${API_BASE}/reports/${reportId}/info`);
  if (!res.ok) throw new Error("Failed to fetch report info");
  return res.json();
}

export function getReportDownloadUrl(reportId: string): string {
  return `${API_BASE}/reports/${reportId}/download`;
}
