export interface PatientFeatures {
  age: number;
  gender: "male" | "female" | "other";
  blood_pressure: number;
  heart_rate: number;
  cholesterol: number;
  glucose: number;
  bmi: number;
  smoking_status: string;
  family_history: boolean;
  physical_activity: string;
}

export interface FeatureContribution {
  feature: string;
  impact_direction: string;
  normalized_importance: number;
  explanation: string;
}

export interface DiseasePrediction {
  disease: string;
  probability: number;
  risk_level: "Low" | "Medium" | "High";
  top_features: FeatureContribution[];
  model_name: string;
}

export interface RecommendationSummary {
  diet: string[];
  exercise: string[];
  tests: string[];
  doctor: string[];
  habits: string[];
}

export interface PredictionResponse {
  predictions: DiseasePrediction[];
  recommendation_summary: RecommendationSummary;
  confidence_note: string;
  prediction_id: number;
  patient_id: number | null;
  created_at: string;
}

export interface PredictionHistoryItem {
  id: number;
  patient_id: number | null;
  created_at: string;
  avg_risk: number | null;
  diseases: Record<string, number>;
}

export interface AnalyticsOverview {
  total_predictions: number;
  avg_probabilities: Record<string, number>;
  by_risk_level: Record<string, Record<string, number>>;
}

export interface DiseaseDistributionChartItem {
  disease: string;
  low: number;
  medium: number;
  high: number;
}

export interface TrendPoint {
  date: string;
  count: number;
}

export interface TrendsResponse {
  total_by_day: TrendPoint[];
}

export interface SearchResult {
  id: string;
  type: "patient" | "prediction" | "disease" | "model";
  label: string;
  description?: string;
}

export interface SearchResponse {
  query: string;
  results: SearchResult[];
}

