const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export async function uploadDataset(file: File) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_BASE}/datasets/upload`, { method: "POST", body: formData });
  if (!res.ok) { const err = await res.json(); throw new Error(err.detail || "Upload failed"); }
  return res.json();
}

export async function getDatasetProfile(datasetId: string) {
  const res = await fetch(`${API_BASE}/datasets/${datasetId}/profile`);
  if (!res.ok) throw new Error("Failed to fetch profile");
  return res.json();
}

export async function trainModel(payload: {
  dataset_id: string;
  target_column: string;
  model_type: string;
  sensitive_columns: string[];
  test_size: number;
}) {
  const res = await fetch(`${API_BASE}/models/train`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) { const err = await res.json(); throw new Error(err.detail || "Training failed"); }
  return res.json();
}

export async function runEvaluation(payload: {
  model_run_id: string;
  sensitive_attributes: string[];
}) {
  const res = await fetch(`${API_BASE}/evaluations/run-full`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) { const err = await res.json(); throw new Error(err.detail || "Evaluation failed"); }
  return res.json();
}

export async function getDashboard(modelRunId: string) {
  const res = await fetch(`${API_BASE}/dashboard/${modelRunId}`);
  if (!res.ok) throw new Error("Failed to fetch dashboard");
  return res.json();
}

export async function generateReport(modelRunId: string) {
  const res = await fetch(`${API_BASE}/reports/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ model_run_id: modelRunId }),
  });
  if (!res.ok) { const err = await res.json(); throw new Error(err.detail || "Report generation failed"); }
  return res.json();
}
