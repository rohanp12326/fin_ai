/**
 * Evaluation & Dashboard API client (LLD §9.1 – evaluationApi.ts)
 */
import type {
  FullEvaluationRequest,
  EvaluationSummary,
  DashboardData,
} from "@/types/evaluation";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export async function runEvaluation(
  payload: FullEvaluationRequest
): Promise<EvaluationSummary> {
  const res = await fetch(`${API_BASE}/evaluations/run-full`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Evaluation failed");
  }
  return res.json();
}

export async function getDashboard(modelRunId: string): Promise<DashboardData> {
  const res = await fetch(`${API_BASE}/dashboard/${modelRunId}`);
  if (!res.ok) throw new Error("Failed to fetch dashboard");
  return res.json();
}
