import React, { useEffect, useMemo, useState } from "react";

interface DiseasePrediction {
  disease: string;
  probability: number;
  risk_level: string;
}

interface HistoryItem {
  id: string;
  created_at: string;
  diseases: DiseasePrediction[];
  name?: string;
  age?: number;
  gender?: string;
  bmi?: number;
  bp?: string;
}

const PAGE_SIZE = 10;

const HistoryPage: React.FC = () => {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("All");
  const [page, setPage] = useState(0);

  // ✅ LOAD DATA
  useEffect(() => {
    const data =
      JSON.parse(localStorage.getItem("predictionHistory") || "[]");
    setItems(data);
  }, []);

  // 🔥 DELETE FUNCTION (FIXED)
  const deleteItem = (id: string) => {
    const confirmDelete = window.confirm("Delete this record?");
    if (!confirmDelete) return;

    setItems((prev) => {
      const updated = prev.filter((item) => item.id !== id);
      localStorage.setItem("predictionHistory", JSON.stringify(updated));
      return updated;
    });
  };

  // 🧠 STATUS
  const getStatus = (item: HistoryItem) => {
    const max = Math.max(
      ...item.diseases.map((d) => d.probability * 100)
    );

    if (max > 75) return "Critical";
    if (max > 50) return "Monitoring";
    return "Stable";
  };

  // 🔍 FILTERING
  const filtered = useMemo(() => {
    let result = items;

    if (query) {
      const q = query.toLowerCase();
      result = result.filter((item) =>
        item.diseases.some(
          (d) =>
            d.disease.toLowerCase().includes(q) ||
            d.risk_level.toLowerCase().includes(q)
        )
      );
    }

    if (filter !== "All") {
      result = result.filter((item) => getStatus(item) === filter);
    }

    return result;
  }, [items, query, filter]);

  const pageItems = filtered.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);

  useEffect(() => {
    setPage(0);
  }, [query, filter]);

  return (
    <div className="max-w-6xl mx-auto p-4 space-y-5">
      {/* HEADER */}
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">
          Patient Registry
        </h1>
        <p className="text-sm text-slate-500">
          {items.length} patients in database
        </p>
      </div>

      {/* SEARCH + FILTER */}
      <div className="flex flex-col md:flex-row md:justify-between gap-3">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search by disease or risk…"
          className="w-full md:w-72 border px-3 py-2 rounded-lg text-sm"
        />

        <div className="flex gap-2">
          {["All", "Stable", "Monitoring", "Critical"].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3 py-1 rounded-full text-sm font-medium ${
                filter === f
                  ? "bg-blue-600 text-white"
                  : "bg-slate-100 text-slate-600"
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {/* TABLE */}
      <div className="bg-white rounded-xl shadow border overflow-hidden">
        <table className="min-w-full text-sm">
          <thead className="bg-slate-50 border-b">
            <tr>
              <th className="px-4 py-2 text-left font-semibold text-slate-700">
                Patient
              </th>
              <th className="px-4 py-2 text-left font-semibold text-slate-700">
                Age / Gender
              </th>
              <th className="px-4 py-2 text-left font-semibold text-slate-700">
                BMI
              </th>
              <th className="px-4 py-2 text-left font-semibold text-slate-700">
                BP
              </th>
              <th className="px-4 py-2 text-left font-semibold text-slate-700">
                Risk Score
              </th>
              <th className="px-4 py-2 text-left font-semibold text-slate-700">
                Status
              </th>
              <th className="px-4 py-2 text-left font-semibold text-slate-700">
                Action
              </th>
            </tr>
          </thead>

          <tbody>
            {pageItems.length === 0 ? (
              <tr>
                <td colSpan={7} className="text-center py-6 text-slate-500">
                  No predictions yet
                </td>
              </tr>
            ) : (
              pageItems.map((item) => {
                const maxRisk = Math.max(
                  ...item.diseases.map((d) => d.probability * 100)
                );

                const status = getStatus(item);

                const statusColor =
                  status === "Critical"
                    ? "bg-red-100 text-red-600"
                    : status === "Monitoring"
                    ? "bg-yellow-100 text-yellow-600"
                    : "bg-green-100 text-green-600";

                return (
                  <tr key={item.id} className="border-b">
                    {/* PATIENT */}
                    <td className="px-4 py-3 flex items-center gap-3">
                      <div className="w-8 h-8 bg-blue-500 text-white rounded-full flex items-center justify-center text-xs font-bold">
                        {item.name?.slice(0, 2) || "PT"}
                      </div>
                      <span className="font-medium text-slate-800">
                        {item.name || "Patient"}
                      </span>
                    </td>

                    {/* AGE */}
                    <td className="px-4 py-3 text-slate-600">
                      {item.age || "-"} / {item.gender || "-"}
                    </td>

                    {/* BMI */}
                    <td className="px-4 py-3">{item.bmi || "-"}</td>

                    {/* BP */}
                    <td className="px-4 py-3">{item.bp || "-"}</td>

                    {/* SCORE */}
                    <td className="px-4 py-3 font-semibold">
                      {Math.round(maxRisk)}
                    </td>

                    {/* STATUS */}
                    <td className="px-4 py-3">
                      <span className={`px-2 py-1 rounded ${statusColor}`}>
                        {status}
                      </span>
                    </td>

                    {/* ACTION (FIXED) */}
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-4">
                        <button
                          onClick={() => {
                            sessionStorage.setItem(
                              "lastPrediction",
                              JSON.stringify({
                                id: item.id,
                                predictions: item.diseases,
                              })
                            );
                            window.location.href = "/result";
                          }}
                          className="text-blue-600 font-semibold text-sm hover:underline"
                        >
                          View
                        </button>

                        <button
                          onClick={() => deleteItem(item.id)}
                          className="text-red-600 font-semibold text-sm hover:underline"
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* PAGINATION */}
      <div className="flex justify-between text-xs text-slate-500">
        <span>
          Page {page + 1} of {Math.ceil(filtered.length / PAGE_SIZE) || 1}
        </span>

        <div className="flex gap-2">
          <button
            disabled={page === 0}
            onClick={() => setPage((p) => Math.max(p - 1, 0))}
            className="px-3 py-1 border rounded disabled:opacity-50"
          >
            Prev
          </button>
          <button
            disabled={(page + 1) * PAGE_SIZE >= filtered.length}
            onClick={() =>
              setPage((p) => p + 1)
            }
            className="px-3 py-1 border rounded disabled:opacity-50"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
};

export default HistoryPage;