import React, { useEffect, useState } from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid
} from "recharts";

import { getOverview, getFeatureImportance } from "../api";
import type { AnalyticsOverview } from "../types";

interface FeatureImportanceItem {
  disease: string;
  features: Record<string, number>;
}

const DashboardPage: React.FC = () => {
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [importance, setImportance] = useState<FeatureImportanceItem[]>([]);

  useEffect(() => {
    void (async () => {
      try {
        const [overviewData, importanceData] = await Promise.all([
          getOverview(),
          getFeatureImportance()
        ]);

        setOverview(overviewData);
        setImportance(importanceData as FeatureImportanceItem[]);
      } catch (err) {
        console.error("Dashboard API error:", err);
      }
    })();
  }, []);

  if (!overview) {
    return (
      <div className="space-y-4">
        <div className="h-8 w-48 bg-slate-100 rounded-md animate-pulse" />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {Array.from({ length: 3 }).map((_, idx) => (
            <div
              key={idx}
              className="h-32 bg-white border border-slate-100 rounded-2xl shadow-sm animate-pulse"
            />
          ))}
        </div>
        <div className="h-64 bg-white border border-slate-100 rounded-2xl shadow-sm animate-pulse" />
      </div>
    );
  }

  const diseaseRiskData = Object.entries(overview.by_risk_level).map(
    ([disease, risks]) => ({
      disease,
      Low: risks.Low || 0,
      Medium: risks.Medium || 0,
      High: risks.High || 0
    })
  );

  const avgProbabilityData = Object.entries(overview.avg_probabilities).map(
    ([disease, avg]) => ({
      disease,
      probability: Math.round(avg * 100)
    })
  );

  const featureImportanceData = importance.map((item) => {
    const entries = Object.entries(item.features || {});
    const top = entries.sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0];

    return {
      disease: item.disease,
      topFeature: top ? top[0] : "feature",
      impact: top ? Math.abs(top[1]) : 0.1
    };
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-semibold text-slate-900">
          Analytics dashboard
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          High-level view of model usage, risk distribution, and important features.
        </p>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-2xl border border-slate-100 shadow-sm p-4">
          <div className="text-xs text-slate-500">Total predictions</div>
          <div className="text-2xl font-semibold text-slate-900 mt-1">
            {overview.total_predictions}
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-100 shadow-sm p-4">
          <div className="text-xs text-slate-500">
            Average risk (all diseases)
          </div>
          <div className="text-2xl font-semibold text-slate-900 mt-1">
            {Math.round(
              (Object.values(overview.avg_probabilities).reduce(
                (a, b) => a + b,
                0
              ) /
                Math.max(
                  Object.keys(overview.avg_probabilities).length,
                  1
                )) *
                100
            )}
            %
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-100 shadow-sm p-4">
          <div className="text-xs text-slate-500">Tracked diseases</div>
          <div className="text-2xl font-semibold text-slate-900 mt-1">
            {Object.keys(overview.by_risk_level).length}
          </div>
        </div>
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">

        {/* Risk distribution */}
        <div className="bg-white rounded-2xl border border-slate-100 shadow-sm p-4">
          <div className="text-sm font-semibold text-slate-900 mb-2">
            Distribution by risk level
          </div>

          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={diseaseRiskData} margin={{ left: -20 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis
                  dataKey="disease"
                  tickFormatter={(d) => d.replaceAll("_", " ")}
                />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Legend />
                <Bar dataKey="Low" stackId="a" fill="#22c55e" />
                <Bar dataKey="Medium" stackId="a" fill="#f97316" />
                <Bar dataKey="High" stackId="a" fill="#ef4444" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Average probability */}
        <div className="bg-white rounded-2xl border border-slate-100 shadow-sm p-4">
          <div className="text-sm font-semibold text-slate-900 mb-2">
            Average predicted probability
          </div>

          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={avgProbabilityData} margin={{ left: -20 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis
                  dataKey="disease"
                  tickFormatter={(d) => d.replaceAll("_", " ")}
                />
                <YAxis />
                <Tooltip />
                <Bar dataKey="probability" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Feature importance */}
      <div className="bg-white rounded-2xl border border-slate-100 shadow-sm p-4">
        <div className="text-sm font-semibold text-slate-900 mb-2">
          Top feature importance snapshot
        </div>

        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={featureImportanceData}
              layout="vertical"
              margin={{ left: 60 }}
            >
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" domain={[0, "auto"]} />
              <YAxis
                type="category"
                dataKey="topFeature"
                tickFormatter={(f) => f.replaceAll("_", " ")}
              />
              <Tooltip />
              <Bar dataKey="impact" fill="#0ea5e9" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;