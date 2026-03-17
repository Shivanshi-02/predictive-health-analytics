import axios from "axios";
import type {
  AnalyticsOverview,
  PatientFeatures,
  PredictionHistoryItem,
  PredictionResponse,
  SearchResponse,
  TrendsResponse
} from "./types";

const baseURL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL
});

export async function predict(
  features: PatientFeatures
): Promise<PredictionResponse> {
  const res = await api.post("/api/predict", { features });
  return res.data;
}

export async function getOverview(): Promise<AnalyticsOverview> {
  const res = await api.get("/api/analytics/overview");
  return res.data;
}

export async function getFeatureImportance(): Promise<Record<string, number>[]> {
  const res = await api.get("/api/analytics/feature-importance");
  return res.data;
}

export async function getHistory(): Promise<PredictionHistoryItem[]> {
  const res = await api.get("/api/patients/history");
  return res.data;
}

export async function getTrends(): Promise<TrendsResponse> {
  const res = await api.get("/api/analytics/trends");
  return res.data;
}

export async function search(query: string): Promise<SearchResponse> {
  const res = await api.get("/api/search", { params: { q: query } });
  return res.data;
}