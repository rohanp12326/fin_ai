/**
 * TypeScript interfaces for Report API request/response.
 * Matches LLD §10 ReportResponse.
 */

export interface ReportGenerateRequest {
  model_run_id: string;
}

export interface ReportResponse {
  report_id: string;
  report_title: string;
  risk_level: "Low" | "Medium" | "High";
  approval_status: "Approved" | "Approved with Conditions" | "Not Recommended";
  final_risk_score: number;
  download_url: string;
}
