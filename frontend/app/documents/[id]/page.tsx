import { api } from "@/lib/api";
import { SeverityBadge } from "@/components/ContradictionCard";

export default async function DocumentDetailPage({
  params,
}: {
  params: { id: string };
}) {
  let document = null;

  try {
    document = await api.getDocument(params.id);
  } catch {
    // Document not found
  }

  if (!document) {
    return (
      <div className="animate-in text-center py-16">
        <p className="text-gray-500 text-xl">Document not found</p>
        <a href="/documents" className="text-blue-400 text-sm mt-2 block hover:underline">
          ← Back to Documents
        </a>
      </div>
    );
  }

  return (
    <div className="animate-in">
      <div className="mb-6">
        <a href="/documents" className="text-sm text-gray-500 hover:text-gray-300 mb-2 block">
          ← Back to Documents
        </a>
        <div className="flex items-start gap-4 justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white mb-1">{document.title}</h1>
            <div className="flex items-center gap-2 text-sm text-gray-400">
              {document.organization && <span>{document.organization}</span>}
              {document.domain && (
                <span className="bg-gray-800 px-2 py-0.5 rounded">
                  {document.domain.replace("_", " ")}
                </span>
              )}
              <span className="text-gray-600">v{document.version}</span>
            </div>
          </div>
          <div className="card text-center">
            <p className="text-3xl font-bold text-blue-400">{document.clause_count}</p>
            <p className="text-xs text-gray-500">clauses</p>
          </div>
        </div>
      </div>

      {/* Metadata Card */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {[
          { label: "Version", value: `v${document.version}`, color: "text-white" },
          { label: "Clauses", value: document.clause_count, color: "text-blue-400" },
          {
            label: "Created",
            value: new Date(document.created_at).toLocaleDateString(),
            color: "text-gray-300",
          },
          { label: "Domain", value: document.domain || "—", color: "text-purple-300" },
        ].map((m) => (
          <div key={m.label} className="card">
            <p className="text-xs text-gray-500 mb-1">{m.label}</p>
            <p className={`font-semibold ${m.color}`}>{m.value}</p>
          </div>
        ))}
      </div>

      <div className="card">
        <p className="text-gray-400 text-sm">
          This document has been ingested and segmented into {document.clause_count} clauses.
          Use the Contradictions page to scan this document against the corpus.
        </p>
      </div>
    </div>
  );
}
