/**
 * TypeScript interfaces for Evaluation API request/response.
 * Matches LLD §10 EvaluationSummary and sub-types.
 */
import type { PerformanceMetrics, FeatureImportance } from "./model";

export interface FullEvaluationRequest {
  model_run_id: string;
  sensitive_attributes: string[];
}

export interface GroupMetrics {
  approval_rate: number;
  rejection_rate: number;
  false_positive_rate: number;
  false_negative_rate: number;
  count: number;
}

export interface FairnessAttributeResult {
  attribute: string;
  groups: Record<string, GroupMetrics>;
  demographic_parity_difference: number;
  disparate_impact_ratio: number;
  equal_opportunity_difference: number;
  bias_level: "Low" | "Medium" | "High";
  fairness_risk_score: number;
}

export interface PrivacyFinding {
  column_name: string;
  risk_type: string;
  severity: "Low" | "Medium" | "High";
  recommendation: string;
}

export interface ExplainabilityResult {
  top_features: FeatureImportance[];
  explanation_summary: string;
  explainability_risk: "Low" | "Medium" | "High";
  shap_chart_url?: string;
}

export interface RiskBreakdown {
  performance_risk: number;
  fairness_risk: number;
  explainability_risk: number;
  privacy_risk: number;
  human_oversight_risk: number;
  final_risk_score: number;
  risk_level: "Low" | "Medium" | "High";
  approval_status: "Approved" | "Approved with Conditions" | "Not Recommended";
}

export interface FairnessSummary {
  bias_level: "Low" | "Medium" | "High" | "N/A";
  sensitive_attributes_checked: string[];
}

export interface PrivacySummary {
  privacy_risk: "Low" | "Medium" | "High";
  pii_columns: string[];
}

export interface EvaluationSummary {
  model_run_id: string;
  performance_summary: PerformanceMetrics;
  fairness_summary: FairnessSummary;
  privacy_summary: PrivacySummary;
  explainability_summary: ExplainabilityResult;
  risk_summary: RiskBreakdown;
  fairness_details: FairnessAttributeResult[];
  privacy_details: PrivacyFinding[];
  key_risks: string[];
  recommendations: string[];
  risk_assessment_id: string;
}

/** Dashboard response (GET /api/dashboard/{model_run_id}) */
export interface DashboardData {
  model_run_id: string;
  model_type: string;
  target_column: string;
  sensitive_columns: string[];
  performance: PerformanceMetrics & { confusion_matrix?: unknown };
  top_features: FeatureImportance[];
  fairness: Array<FairnessAttributeResult & { groups: Record<string, GroupMetrics> }>;
  risk: RiskBreakdown & { key_risks: string[]; recommendations: string[] } | null;
  chart_urls: Record<string, string>;
  created_at: string;
}
