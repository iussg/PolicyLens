"use client";

import { useState, useEffect } from "react";
import { api, Contradiction } from "@/lib/api";
import { ContradictionCard, SeverityBadge } from "@/components/ContradictionCard";

export default function ContradictionsPage() {
  const [contradictions, setContradictions] = useState<Contradiction[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [severityFilter, setSeverityFilter] = useState<string>("");
  const [resolvedFilter, setResolvedFilter] = useState<string>("");

  const fetchContradictions = async () => {
    setLoading(true);
    try {
      const data = await api.getContradictions({
        severity: severityFilter || undefined,
        resolved: resolvedFilter === "" ? undefined : resolvedFilter === "true",
        limit: 100,
      });
      setContradictions(data.contradictions);
      setTotal(data.total);
    } catch {
      setContradictions([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchContradictions();
  }, [severityFilter, resolvedFilter]);

  const handleResolve = async (id: string) => {
    try {
      await api.resolveContradiction(id);
      fetchContradictions();
    } catch {
      alert("Failed to resolve contradiction");
    }
  };

  return (
    <div className="animate-in">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">Contradictions</h1>
        <p className="text-gray-400">
          {total} contradiction{total !== 1 ? "s" : ""} detected across your policy corpus
        </p>
      </div>

      {/* Filters */}
      <div className="card mb-6 flex flex-wrap gap-4 items-center">
        <div className="flex items-center gap-2">
          <label className="text-sm text-gray-400">Severity:</label>
          <select
            id="severity-filter"
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="bg-gray-800 text-gray-300 rounded-lg px-3 py-1.5 text-sm border border-gray-700 focus:outline-none"
          >
            <option value="">All</option>
            <option value="critical">Critical</option>
            <option value="major">Major</option>
            <option value="minor">Minor</option>
          </select>
        </div>

        <div className="flex items-center gap-2">
          <label className="text-sm text-gray-400">Status:</label>
          <select
            id="resolved-filter"
            value={resolvedFilter}
            onChange={(e) => setResolvedFilter(e.target.value)}
            className="bg-gray-800 text-gray-300 rounded-lg px-3 py-1.5 text-sm border border-gray-700 focus:outline-none"
          >
            <option value="">All</option>
            <option value="false">Open</option>
            <option value="true">Resolved</option>
          </select>
        </div>

        <div className="ml-auto flex gap-2">
          {["critical", "major", "minor"].map((s) => {
            const count = contradictions.filter((c) => c.severity === s).length;
            return count > 0 ? (
              <span key={s} className="flex items-center gap-1">
                <SeverityBadge severity={s} />
                <span className="text-xs text-gray-500">{count}</span>
              </span>
            ) : null;
          })}
        </div>
      </div>

      {/* Content */}
      {loading ? (
        <div className="flex items-center justify-center h-40">
          <div className="animate-spin w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full" />
        </div>
      ) : contradictions.length === 0 ? (
        <div className="card text-center py-16">
          <p className="text-gray-500 text-xl mb-2">No contradictions found</p>
          <p className="text-gray-600 text-sm">
            {severityFilter || resolvedFilter
              ? "Try adjusting your filters"
              : "Upload documents and run a scan to detect contradictions"}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {contradictions.map((c) => (
            <ContradictionCard
              key={c.id}
              contradiction={c}
              onResolve={handleResolve}
            />
          ))}
        </div>
      )}
    </div>
  );
}
