import React from "react";
import { useNavigate } from "react-router-dom";

const ResultPage: React.FC = () => {
  const navigate = useNavigate();

  const raw = sessionStorage.getItem("lastPrediction");
  const data: any = raw ? JSON.parse(raw) : null;

  if (!data) {
    return (
      <div className="max-w-xl mx-auto text-center">
        <p className="text-sm text-slate-500 mb-3">
          No recent prediction found.
        </p>
        <button
          onClick={() => navigate("/predict")}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg"
        >
          Go to form
        </button>
      </div>
    );
  }

  // 🔥 DELETE FUNCTION
  const deleteCurrent = () => {
    const history =
      JSON.parse(localStorage.getItem("predictionHistory") || "[]");

    const updated = history.filter((item: any) => item.id !== data.id);

    localStorage.setItem("predictionHistory", JSON.stringify(updated));
    alert("Report deleted");
    navigate("/history");
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* HEADER */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">
            Diagnostic Report
          </h1>
          <p className="text-sm text-slate-500">
            Explainable AI-based clinical risk assessment
          </p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={() => navigate("/history")}
            className="px-3 py-2 text-sm bg-slate-100 rounded-lg"
          >
            Back
          </button>

          <button
            onClick={deleteCurrent}
            className="px-3 py-2 text-sm bg-red-100 text-red-600 rounded-lg"
          >
            Delete
          </button>
        </div>
      </div>

      {/* 🔥 MODEL DECISION SUMMARY */}
      <div className="bg-blue-50 border border-blue-100 p-4 rounded-lg text-sm">
        <h3 className="font-semibold mb-2">Model Decision Summary</h3>
        {data.explanation_summary?.map((s: string, i: number) => (
          <p key={i}>• {s}</p>
        ))}
      </div>

      {/* 🔥 RISK CARDS */}
      <div className="grid md:grid-cols-2 gap-5">
        {(data.predictions || []).map((p: any) => {
          const percent = Math.round((p?.probability || 0) * 100);

          return (
            <div
              key={p.disease}
              className="bg-white rounded-xl shadow p-5 border-l-4 border-blue-500"
            >
              {/* TITLE */}
              <div className="flex justify-between items-center mb-3">
                <h2 className="font-semibold capitalize">
                  {p.disease.replace("_", " ")}
                </h2>
                <span className="text-xs bg-slate-100 px-2 py-1 rounded">
                  {p.risk_level}
                </span>
              </div>

              {/* SCORE */}
              <div className="mb-4">
                <div className="flex justify-between text-sm mb-1">
                  <span className="font-semibold text-lg">{percent}%</span>
                  <span className="text-xs text-slate-500">risk</span>
                </div>

                <div className="h-2 bg-slate-200 rounded">
                  <div
                    className="h-2 bg-blue-500 rounded"
                    style={{ width: `${percent}%` }}
                  />
                </div>
              </div>

              {/* FEATURE ATTRIBUTION */}
              <div>
                <h4 className="text-xs font-semibold mb-2">
                  Feature Attribution
                </h4>

                {(p.top_features || []).slice(0, 5).map((f: any, i: number) => {
                  const impact =
                    (f.normalized_importance || 0) *
                    (f.impact_direction === "negative" ? -1 : 1);

                  const width = Math.min(Math.abs(impact) * 100, 100);

                  return (
                    <div key={i} className="mb-2">
                      <div className="flex justify-between text-xs">
                        <span>{f.feature.replace("_", " ")}</span>
                        <span
                          className={
                            impact > 0
                              ? "text-red-600"
                              : "text-green-600"
                          }
                        >
                          {impact > 0 ? "+" : ""}
                          {impact.toFixed(2)}
                        </span>
                      </div>

                      <div className="h-2 bg-slate-100 rounded">
                        <div
                          className={`h-2 rounded ${
                            impact > 0 ? "bg-red-400" : "bg-green-400"
                          }`}
                          style={{ width: `${width}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>

      {/* 🔥 CLINICAL INTERPRETATION */}
      <div className="bg-white border p-4 rounded-lg">
        <h3 className="font-semibold mb-2">Clinical Interpretation</h3>
        <ul className="list-disc ml-5 text-sm">
          {data.clinical_insights?.map((c: string, i: number) => (
            <li key={i}>{c}</li>
          ))}
        </ul>
      </div>

      {/* 🔥 COUNTERFACTUAL */}
      <div className="bg-green-50 border border-green-100 p-4 rounded-lg">
        <h3 className="font-semibold mb-2">What Can Reduce Your Risk?</h3>
        {data.counterfactual?.map((c: any, i: number) => (
          <p key={i} className="text-sm">
            • {c.suggestion}
          </p>
        ))}
      </div>

      {/* 🔥 CONFIDENCE */}
      <div className="bg-slate-50 p-3 rounded text-sm">
        <b>Model Confidence:</b> {data.confidence?.level}
        <br />
        <span className="text-xs text-slate-500">
          {data.confidence?.reason}
        </span>
      </div>

      {/* 🔥 RECOMMENDATIONS */}
      <div className="bg-white rounded-xl shadow p-5">
        <h3 className="font-semibold mb-3">Recommended Actions</h3>

        <ul className="list-disc ml-5 text-sm space-y-1">
          {data.recommendations?.map((r: string) => (
            <li key={r}>{r}</li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default ResultPage;