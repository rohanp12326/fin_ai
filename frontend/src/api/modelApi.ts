/**
 * Model training API client (LLD §9.1 – modelApi.ts)
 */
import type { ModelTrainingRequest, ModelTrainingResponse } from "@/types/model";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export async function trainModel(
  payload: ModelTrainingRequest
): Promise<ModelTrainingResponse> {
  const res = await fetch(`${API_BASE}/models/train`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Model training failed");
  }
  return res.json();
}

export async function getModelInfo(modelRunId: string): Promise<unknown> {
  const res = await fetch(`${API_BASE}/models/${modelRunId}/info`);
  if (!res.ok) throw new Error("Failed to fetch model info");
  return res.json();
}
