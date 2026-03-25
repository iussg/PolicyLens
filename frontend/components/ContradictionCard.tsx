"use client";

import { Contradiction } from "@/lib/api";

interface SeverityBadgeProps {
  severity: string | null;
  className?: string;
}

const severityConfig: Record<
  string,
  { label: string; classes: string }
> = {
  critical: {
    label: "Critical",
    classes: "bg-red-500/20 text-red-300 border border-red-500/30",
  },
  major: {
    label: "Major",
    classes: "bg-orange-500/20 text-orange-300 border border-orange-500/30",
  },
  minor: {
    label: "Minor",
    classes: "bg-yellow-500/20 text-yellow-300 border border-yellow-500/30",
  },
};

export function SeverityBadge({ severity, className = "" }: SeverityBadgeProps) {
  const config =
    severity && severityConfig[severity]
      ? severityConfig[severity]
      : { label: "Unknown", classes: "bg-gray-500/20 text-gray-400 border border-gray-500/30" };

  return (
    <span
      className={`badge text-xs font-semibold px-2 py-0.5 rounded-full ${config.classes} ${className}`}
    >
      {config.label}
    </span>
  );
}

interface ContradictionCardProps {
  contradiction: Contradiction;
  clauseAText?: string;
  clauseBText?: string;
  docATitle?: string;
  docBTitle?: string;
  onResolve?: (id: string) => void;
  onViewDetails?: (contradiction: Contradiction) => void;
}

export function ContradictionCard({
  contradiction,
  clauseAText,
  clauseBText,
  docATitle,
  docBTitle,
  onResolve,
  onViewDetails,
}: ContradictionCardProps) {
  const prob = Math.round(contradiction.contradiction_prob * 100);

  return (
    <div
      className={`card animate-in border transition-all hover:border-gray-600
        ${contradiction.is_resolved ? "opacity-50" : ""}
        ${contradiction.severity === "critical" ? "border-red-900/50" : ""}
      `}
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-4 mb-4">
        <div className="flex items-center gap-2 flex-wrap">
          <SeverityBadge severity={contradiction.severity} />
          {contradiction.contradiction_type && (
            <span className="badge bg-gray-800 text-gray-400 text-xs px-2 py-0.5 rounded-full">
              {contradiction.contradiction_type.replace("_", " ")}
            </span>
          )}
          {contradiction.is_resolved && (
            <span className="badge bg-green-800/30 text-green-400 text-xs px-2 py-0.5 rounded-full">
              Resolved
            </span>
          )}
        </div>
        <div className="flex items-center gap-1 text-sm text-gray-500 whitespace-nowrap">
          <span className="font-mono text-lg font-bold text-amber-400">{prob}%</span>
          <span className="text-xs ml-1">confidence</span>
        </div>
      </div>

      {/* Document titles */}
      <div className="flex items-center gap-2 text-xs text-gray-400 mb-4">
        <span className="bg-blue-500/20 text-blue-300 px-2 py-1 rounded font-medium truncate max-w-[180px]">
          {docATitle || "Document A"}
        </span>
        <svg className="w-4 h-4 text-red-400 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7h13m0 0l-4-4m4 4l-4 4m0 6H3m0 0l4 4m-4-4l4-4" />
        </svg>
        <span className="bg-purple-500/20 text-purple-300 px-2 py-1 rounded font-medium truncate max-w-[180px]">
          {docBTitle || "Document B"}
        </span>
      </div>

      {/* Explanation */}
      {contradiction.plain_english_explanation && (
        <p className="text-sm text-gray-300 mb-4 leading-relaxed">
          {contradiction.plain_english_explanation}
        </p>
      )}

      {/* Clause texts */}
      {(clauseAText || clauseBText) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4">
          {clauseAText && (
            <div className="rounded-lg bg-blue-950/30 border border-blue-900/30 p-3">
              <p className="text-xs text-blue-400 font-medium mb-1">Clause A</p>
              <p className="text-xs text-gray-400 line-clamp-3">{clauseAText}</p>
            </div>
          )}
          {clauseBText && (
            <div className="rounded-lg bg-purple-950/30 border border-purple-900/30 p-3">
              <p className="text-xs text-purple-400 font-medium mb-1">Clause B</p>
              <p className="text-xs text-gray-400 line-clamp-3">{clauseBText}</p>
            </div>
          )}
        </div>
      )}

      {/* Resolution suggestion */}
      {contradiction.suggested_resolution && (
        <div className="bg-green-950/20 border border-green-900/20 rounded-lg p-3 mb-4">
          <p className="text-xs text-green-400 font-medium mb-1">Suggested Resolution</p>
          <p className="text-xs text-gray-400">{contradiction.suggested_resolution}</p>
        </div>
      )}

      {/* Actions */}
      <div className="flex gap-2 justify-end">
        {onViewDetails && (
          <button
            id={`view-contradiction-${contradiction.id}`}
            onClick={() => onViewDetails(contradiction)}
            className="text-xs px-3 py-1.5 bg-gray-800 hover:bg-gray-700 text-gray-300 rounded-lg transition-colors"
          >
            View Details
          </button>
        )}
        {onResolve && !contradiction.is_resolved && (
          <button
            id={`resolve-contradiction-${contradiction.id}`}
            onClick={() => onResolve(contradiction.id)}
            className="text-xs px-3 py-1.5 bg-green-800/40 hover:bg-green-700/50 text-green-300 rounded-lg transition-colors"
          >
            Mark Resolved
          </button>
        )}
      </div>
    </div>
  );
}
