/**
 * Dataset API client (LLD §9.1 – datasetApi.ts)
 *
 * Re-exports from the other API modules for backward compatibility.
 * Prefer importing directly from modelApi, evaluationApi, or reportApi
 * in new code.
 */
import type { DatasetProfile } from "@/types/dataset";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

// ── Dataset APIs ──────────────────────────────────────────────────────────────

export async function uploadDataset(file: File): Promise<DatasetProfile> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_BASE}/datasets/upload`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function getDatasetProfile(datasetId: string): Promise<DatasetProfile> {
  const res = await fetch(`${API_BASE}/datasets/${datasetId}/profile`);
  if (!res.ok) throw new Error("Failed to fetch profile");
  return res.json();
}

// ── Re-exports for backward compatibility ────────────────────────────────────
export { trainModel } from "@/api/modelApi";
export { runEvaluation, getDashboard } from "@/api/evaluationApi";
export { generateReport } from "@/api/reportApi";
