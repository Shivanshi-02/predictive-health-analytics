import React, { useEffect, useState } from "react";
import { NavLink, useLocation, useNavigate } from "react-router-dom";
import { api, search as searchApi } from "../api";
import type { SearchResult } from "../types";

const navLinkClass =
  "flex items-center gap-2 px-3 py-2 rounded-md text-sm font-medium hover:bg-primary-50 transition-colors";

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const location = useLocation();
  const navigate = useNavigate();

  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [chatHistory, setChatHistory] = useState<
    { role: "user" | "assistant"; content: string }[]
  >([]);

  useEffect(() => {
    setResults([]);
    setQuery("");
  }, [location.pathname]);

  useEffect(() => {
    const run = async () => {
      if (!query.trim()) {
        setResults([]);
        return;
      }
      try {
        const res = await searchApi(query.trim());
        setResults(res.results.slice(0, 8));
      } catch {
        setResults([]);
      }
    };
    const id = setTimeout(run, 300);
    return () => clearTimeout(id);
  }, [query]);

  const handleChatSend = async () => {
    const message = chatInput.trim();
    if (!message) return;
    setChatInput("");
    setChatHistory((h) => [...h, { role: "user", content: message }]);
    setChatLoading(true);
    try {
      const last = sessionStorage.getItem("lastPrediction");
      const context = last
        ? { last_prediction: JSON.parse(last), user_role: "clinician" }
        : { user_role: "clinician" };
      const res = await api.post("/api/chat", { message, context });
      const data = res.data as {
        summary: string;
        recommendations: string[];
        warning: string;
        suggested_followups: string[];
      };
      const text = [
        data.summary,
        data.recommendations.length
          ? `Recommendations:\n- ${data.recommendations.join("\n- ")}`
          : "",
        data.suggested_followups.length
          ? `Follow‑ups:\n- ${data.suggested_followups.join("\n- ")}`
          : "",
        data.warning
      ]
        .filter(Boolean)
        .join("\n\n");
      setChatHistory((h) => [...h, { role: "assistant", content: text }]);
    } catch {
      setChatHistory((h) => [
        ...h,
        {
          role: "assistant",
          content: "Sorry, the assistant is temporarily unavailable. Please try again."
        }
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex bg-slate-50">
      <aside className="hidden md:flex w-60 flex-col bg-white border-r border-slate-200">
        <div className="px-4 py-4 flex items-center gap-2 border-b border-slate-100">
          <div className="h-9 w-9 rounded-full bg-primary-100 flex items-center justify-center text-primary-600 font-semibold">
            PH
          </div>
          <div>
            <div className="text-sm font-semibold text-slate-900">Predictive Health</div>
            <div className="text-xs text-slate-500">ML Risk Analytics</div>
          </div>
        </div>
        <nav className="flex-1 px-3 py-4 space-y-1 text-slate-700">
          <NavLink
            to="/predict"
            className={({ isActive }) =>
              `${navLinkClass} ${isActive ? "bg-primary-50 text-primary-600" : ""}`
            }
          >
            Predict
          </NavLink>
          <NavLink
            to="/result"
            className={({ isActive }) =>
              `${navLinkClass} ${isActive ? "bg-primary-50 text-primary-600" : ""}`
            }
          >
            Results
          </NavLink>
          <NavLink
            to="/dashboard"
            className={({ isActive }) =>
              `${navLinkClass} ${isActive ? "bg-primary-50 text-primary-600" : ""}`
            }
          >
            Dashboard
          </NavLink>
          <NavLink
            to="/history"
            className={({ isActive }) =>
              `${navLinkClass} ${isActive ? "bg-primary-50 text-primary-600" : ""}`
            }
          >
            History
          </NavLink>
        </nav>
      </aside>
      <div className="flex-1 flex flex-col">
        <header className="h-14 border-b border-slate-200 bg-white flex items-center justify-between px-4 md:px-6">
          <div className="flex items-center gap-3 md:hidden">
            <div className="h-8 w-8 rounded-full bg-primary-100 flex items-center justify-center text-primary-600 font-semibold">
              PH
            </div>
            <span className="font-semibold text-slate-900 text-sm">Predictive Health</span>
          </div>
          <div className="hidden md:flex items-center gap-3 max-w-md flex-1 mx-6">
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search patients, history, diseases, models…"
              className="w-full rounded-full border border-slate-200 px-3 py-1.5 text-xs md:text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400"
            />
          </div>
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setIsChatOpen(true)}
              className="inline-flex items-center justify-center rounded-full bg-primary-600 text-white text-xs font-medium px-3 py-1.5 hover:bg-primary-500"
            >
              Chat
            </button>
          </div>
        </header>
        <main className="flex-1 p-4 md:p-6 relative">
          {query && results.length > 0 && (
            <div className="absolute right-4 top-4 z-20 w-80 bg-white border border-slate-200 rounded-xl shadow-lg max-h-80 overflow-auto">
              <ul className="divide-y divide-slate-100 text-sm">
                {results.map((r) => (
                  <li
                    key={r.id}
                    className="px-3 py-2 hover:bg-slate-50 cursor-pointer"
                    onClick={() => {
                      setQuery("");
                      setResults([]);
                      if (r.type === "patient" || r.type === "prediction") {
                        navigate("/history");
                      } else if (r.type === "disease" || r.type === "model") {
                        navigate("/dashboard");
                      }
                    }}
                  >
                    <div className="font-medium text-slate-800 text-xs md:text-sm">
                      {r.label}
                    </div>
                    {r.description && (
                      <div className="text-[11px] text-slate-500">{r.description}</div>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {children}

          <button
            type="button"
            onClick={() => setIsChatOpen(true)}
            className="fixed bottom-6 right-6 z-30 rounded-full bg-primary-600 text-white w-12 h-12 shadow-lg flex items-center justify-center text-sm font-semibold hover:bg-primary-500"
          >
            Chat
          </button>

          {isChatOpen && (
            <div className="fixed inset-0 z-40 flex items-end justify-end md:items-center md:justify-end bg-black/10">
              <div className="w-full md:w-96 bg-white rounded-t-2xl md:rounded-2xl shadow-xl border border-slate-200 flex flex-col max-h-[90vh]">
                <div className="px-4 py-3 border-b border-slate-100 flex items-center justify-between">
                  <div>
                    <div className="text-sm font-semibold text-slate-900">
                      Healthcare assistant
                    </div>
                    <div className="text-[11px] text-slate-500">
                      Educational only – not medical advice.
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => setIsChatOpen(false)}
                    className="text-xs text-slate-500 hover:text-slate-700"
                  >
                    Close
                  </button>
                </div>
                <div className="flex-1 overflow-auto px-4 py-3 space-y-2 text-xs">
                  {chatHistory.length === 0 && (
                    <div className="text-slate-500">
                      Ask about blood pressure, glucose, or your latest predicted risks.
                    </div>
                  )}
                  {chatHistory.map((m, idx) => (
                    <div
                      key={idx}
                      className={
                        m.role === "user"
                          ? "self-end bg-primary-600 text-white rounded-2xl px-3 py-2 ml-8 whitespace-pre-wrap"
                          : "self-start bg-slate-100 text-slate-800 rounded-2xl px-3 py-2 mr-8 whitespace-pre-wrap"
                      }
                    >
                      {m.content}
                    </div>
                  ))}
                  {chatLoading && (
                    <div className="text-slate-400 text-[11px]">Thinking…</div>
                  )}
                </div>
                <div className="border-t border-slate-100 px-3 py-2 flex items-center gap-2">
                  <input
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" && !e.shiftKey) {
                        e.preventDefault();
                        void handleChatSend();
                      }
                    }}
                    placeholder="Ask a question about risks, vitals, or lifestyle…"
                    className="flex-1 rounded-full border border-slate-200 px-3 py-1.5 text-xs focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400"
                  />
                  <button
                    type="button"
                    disabled={chatLoading}
                    onClick={() => void handleChatSend()}
                    className="text-xs px-3 py-1.5 rounded-full bg-primary-600 text-white hover:bg-primary-500 disabled:opacity-60"
                  >
                    Send
                  </button>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
};

