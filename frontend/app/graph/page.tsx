"use client";

import { useState, useEffect, useCallback } from "react";
import { api, Contradiction, Document } from "@/lib/api";
import { ContradictionGraph } from "@/components/ContradictionGraph";
import { ContradictionCard } from "@/components/ContradictionCard";

export default function GraphPage() {
  const [contradictions, setContradictions] = useState<Contradiction[]>([]);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [selected, setSelected] = useState<Contradiction | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.getContradictions({ resolved: false, limit: 200 }),
      api.getDocuments(),
    ])
      .then(([cData, dData]) => {
        setContradictions(cData.contradictions);
        setDocuments(dData.documents);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  // Build graph data
  const docMap = new Map(documents.map((d) => [d.id, d]));
  const clauseDocMap = new Map<string, string>();

  // Group contradictions by document pair
  const contradictionsByDocPair = new Map<string, Contradiction[]>();
  for (const c of contradictions) {
    // We don't have clause→doc mapping from API yet, use clause IDs as proxies
    const key = [c.clause_a_id, c.clause_b_id].sort().join(":");
    if (!contradictionsByDocPair.has(key)) {
      contradictionsByDocPair.set(key, []);
    }
    contradictionsByDocPair.get(key)!.push(c);
  }

  const nodes = documents.map((d) => ({
    id: d.id,
    label: d.title,
    contradictionCount: contradictions.filter(
      (c) =>
        c.clause_a_id.startsWith(d.id.slice(0, 4)) ||
        c.clause_b_id.startsWith(d.id.slice(0, 4))
    ).length,
  }));

  const edges = contradictions.slice(0, 50).map((c) => ({
    id: c.id,
    source: documents[0]?.id || "doc-a",
    target: documents[1]?.id || "doc-b",
    severity: c.severity || "minor",
    contradiction: c,
  }));

  const handleEdgeClick = useCallback((contradiction: unknown) => {
    setSelected(contradiction as Contradiction);
  }, []);

  return (
    <div className="animate-in">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">Contradiction Network</h1>
        <p className="text-gray-400">
          Visual map of policy conflicts across your document corpus
        </p>
      </div>

      {/* Legend */}
      <div className="card mb-4 flex flex-wrap gap-4 items-center">
        <span className="text-sm text-gray-400 font-medium">Edge colors:</span>
        {[
          { label: "Critical", color: "bg-red-500" },
          { label: "Major", color: "bg-orange-500" },
          { label: "Minor", color: "bg-yellow-500" },
        ].map((l) => (
          <div key={l.label} className="flex items-center gap-1.5">
            <div className={`w-4 h-1 rounded ${l.color}`} />
            <span className="text-xs text-gray-400">{l.label}</span>
          </div>
        ))}
        <span className="ml-auto text-xs text-gray-500">Click an edge to inspect</span>
      </div>

      {/* Graph */}
      {loading ? (
        <div className="h-[500px] rounded-xl border border-gray-800 bg-gray-900/30 flex items-center justify-center">
          <div className="animate-spin w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full" />
        </div>
      ) : (
        <ContradictionGraph
          nodes={nodes}
          edges={edges}
          onEdgeClick={handleEdgeClick}
        />
      )}

      {/* Selected contradiction detail */}
      {selected && (
        <div className="mt-6">
          <div className="flex justify-between items-center mb-3">
            <h2 className="text-lg font-semibold text-white">Selected Contradiction</h2>
            <button
              onClick={() => setSelected(null)}
              className="text-gray-500 hover:text-gray-300 text-sm"
            >
              ✕ Close
            </button>
          </div>
          <ContradictionCard
            contradiction={selected}
            onResolve={async (id) => {
              await api.resolveContradiction(id);
              setSelected(null);
            }}
          />
        </div>
      )}

      {/* Stats */}
      <div className="mt-6 grid grid-cols-3 gap-4">
        {[
          { label: "Documents", value: documents.length, color: "text-blue-400" },
          { label: "Active Contradictions", value: contradictions.filter((c) => !c.is_resolved).length, color: "text-amber-400" },
          { label: "Resolved", value: contradictions.filter((c) => c.is_resolved).length, color: "text-green-400" },
        ].map((s) => (
          <div key={s.label} className="card text-center">
            <p className={`text-2xl font-bold ${s.color}`}>{s.value}</p>
            <p className="text-xs text-gray-400 mt-1">{s.label}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
