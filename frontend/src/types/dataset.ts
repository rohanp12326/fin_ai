/**
 * TypeScript interfaces for Dataset-related API responses.
 * Matches LLD §10 DatasetProfile and column detail types.
 */

export interface ColumnDetail {
  name: string;
  dtype: string;
  missing_count: number;
  is_sensitive: boolean;
  is_pii: boolean;
}

export interface DatasetProfile {
  dataset_id: string;
  filename: string;
  rows: number;
  columns: number;
  column_details: ColumnDetail[];
  detected_sensitive_columns: string[];
  detected_pii_columns: string[];
  missing_values: Record<string, number>;
}
