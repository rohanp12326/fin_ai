/**
 * TypeScript interfaces for Model training API request/response.
 * Matches LLD §10 ModelTrainingRequest and ModelTrainingResponse.
 */

export interface ModelTrainingRequest {
  dataset_id: string;
  target_column: string;
  model_type: string;
  sensitive_columns: string[];
  test_size: number;
}

export interface PerformanceMetrics {
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
  confusion_matrix?: Record<string, number[][]>;
}

export interface FeatureImportance {
  feature: string;
  importance: number;
}

export interface ModelTrainingResponse {
  model_run_id: string;
  model_type: string;
  status: string;
  metrics: PerformanceMetrics;
  train_rows: number;
  test_rows: number;
  top_features: FeatureImportance[];
  cm_chart_url: string | null;
}
