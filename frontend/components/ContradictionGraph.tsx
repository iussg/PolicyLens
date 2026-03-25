"use client";

import { useEffect, useRef } from "react";

interface GraphNode {
  id: string;
  label: string;
  contradictionCount: number;
}

interface GraphEdge {
  id: string;
  source: string;
  target: string;
  severity: string;
  contradiction: unknown;
}

interface GraphProps {
  nodes: GraphNode[];
  edges: GraphEdge[];
  onEdgeClick: (contradiction: unknown) => void;
}

const severityColor: Record<string, string> = {
  critical: "#ef4444",
  major: "#f97316",
  minor: "#eab308",
};

export function ContradictionGraph({ nodes, edges, onEdgeClick }: GraphProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<unknown>(null);

  useEffect(() => {
    if (!containerRef.current || nodes.length === 0) return;

    let cytoscape: typeof import("cytoscape").default;

    import("cytoscape").then((mod) => {
      cytoscape = mod.default;

      const elements = [
        ...nodes.map((n) => ({
          data: {
            id: n.id,
            label: n.label.length > 18 ? n.label.slice(0, 18) + "…" : n.label,
            contradictionCount: n.contradictionCount,
          },
        })),
        ...edges.map((e) => ({
          data: {
            id: e.id,
            source: e.source,
            target: e.target,
            severity: e.severity || "minor",
            contradiction: e.contradiction,
          },
        })),
      ];

      if (cyRef.current) {
        (cyRef.current as { destroy: () => void }).destroy();
      }

      const cy = cytoscape({
        container: containerRef.current,
        elements,
        style: [
          {
            selector: "node",
            style: {
              label: "data(label)" as string,
              "background-color": "#1d4ed8",
              "border-width": 2,
              "border-color": "#3b82f6",
              color: "#e2e8f0",
              "font-size": "10px",
              "text-valign": "center" as const,
              "text-halign": "center" as const,
              width: "mapData(contradictionCount, 0, 10, 40, 100)" as string,
              height: "mapData(contradictionCount, 0, 10, 40, 100)" as string,
            },
          },
          {
            selector: "node:hover",
            style: {
              "background-color": "#2563eb",
              "border-color": "#93c5fd",
            },
          },
          {
            selector: "edge",
            style: {
              width: 2,
              "line-color": "#6b7280",
              "curve-style": "bezier" as const,
              opacity: 0.7,
            },
          },
          ...["critical", "major", "minor"].map((sev) => ({
            selector: `edge[severity='${sev}']`,
            style: {
              "line-color": severityColor[sev],
              width: sev === "critical" ? 3 : sev === "major" ? 2 : 1.5,
            },
          })),
          {
            selector: "edge:hover",
            style: {
              opacity: 1,
              width: 4,
            },
          },
        ],
        layout: { name: "cose", animate: true, animationDuration: 800 },
      });

      cy.on("tap", "edge", (event) => {
        onEdgeClick(event.target.data("contradiction"));
      });

      cyRef.current = cy;
    });

    return () => {
      if (cyRef.current) {
        (cyRef.current as { destroy: () => void }).destroy();
      }
    };
  }, [nodes, edges, onEdgeClick]);

  if (nodes.length === 0) {
    return (
      <div className="w-full h-[500px] rounded-xl border border-gray-800 bg-gray-900/50 flex items-center justify-center">
        <div className="text-center text-gray-500">
          <svg
            className="w-16 h-16 mx-auto mb-3 opacity-30"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1}
              d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1"
            />
          </svg>
          <p className="text-sm">No documents ingested yet</p>
          <p className="text-xs mt-1">Upload policy documents to see the contradiction graph</p>
        </div>
      </div>
    );
  }

  return (
    <div
      ref={containerRef}
      id="contradiction-graph"
      className="w-full h-[500px] rounded-xl border border-gray-800 bg-gray-900/30"
    />
  );
}
