import { api } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  let contradictions = { contradictions: [], total: 0 };
  let documents = { documents: [], total: 0 };

  try {
    [contradictions, documents] = await Promise.all([
      api.getContradictions({ limit: 100 }),
      api.getDocuments(),
    ]);
  } catch {
    // API not running - show empty state
  }

  const total = contradictions.total;
  const critical = contradictions.contradictions.filter(
    (c) => c.severity === "critical"
  ).length;
  const major = contradictions.contradictions.filter(
    (c) => c.severity === "major"
  ).length;
  const minor = contradictions.contradictions.filter(
    (c) => c.severity === "minor"
  ).length;
  const resolved = contradictions.contradictions.filter(
    (c) => c.is_resolved
  ).length;

  const stats = [
    {
      label: "Total Documents",
      value: documents.total,
      icon: "M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z",
      color: "text-blue-400",
      bg: "bg-blue-500/10",
    },
    {
      label: "Total Contradictions",
      value: total,
      icon: "M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z",
      color: "text-amber-400",
      bg: "bg-amber-500/10",
    },
    {
      label: "Critical Issues",
      value: critical,
      icon: "M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636",
      color: "text-red-400",
      bg: "bg-red-500/10",
    },
    {
      label: "Resolved",
      value: resolved,
      icon: "M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z",
      color: "text-green-400",
      bg: "bg-green-500/10",
    },
  ];

  return (
    <div className="animate-in">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">PolicyLens Dashboard</h1>
        <p className="text-gray-400">
          AI-powered semantic contradiction detection across your policy corpus
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {stats.map((stat) => (
          <div key={stat.label} className={`card ${stat.bg} border-none`}>
            <div className="flex items-center gap-3 mb-3">
              <div className={`p-2 rounded-lg ${stat.bg}`}>
                <svg
                  className={`w-5 h-5 ${stat.color}`}
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth={1.5}
                >
                  <path strokeLinecap="round" strokeLinejoin="round" d={stat.icon} />
                </svg>
              </div>
            </div>
            <p className={`text-3xl font-bold ${stat.color}`}>{stat.value}</p>
            <p className="text-sm text-gray-400 mt-1">{stat.label}</p>
          </div>
        ))}
      </div>

      {/* Severity Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Severity Distribution</h2>
          <div className="space-y-3">
            {[
              { label: "Critical", count: critical, color: "bg-red-500", total },
              { label: "Major", count: major, color: "bg-orange-500", total },
              { label: "Minor", count: minor, color: "bg-yellow-500", total },
            ].map((item) => (
              <div key={item.label}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-400">{item.label}</span>
                  <span className="text-white font-medium">{item.count}</span>
                </div>
                <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${item.color} rounded-full transition-all duration-700`}
                    style={{
                      width: total > 0 ? `${(item.count / total) * 100}%` : "0%",
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Quick Actions</h2>
          <div className="space-y-3">
            <a
              href="/contradictions"
              className="flex items-center gap-3 p-3 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors"
            >
              <div className="w-8 h-8 rounded-lg bg-amber-500/20 flex items-center justify-center">
                <svg className="w-4 h-4 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-white">View All Contradictions</p>
                <p className="text-xs text-gray-400">{total} total detected</p>
              </div>
            </a>

            <a
              href="/graph"
              className="flex items-center gap-3 p-3 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors"
            >
              <div className="w-8 h-8 rounded-lg bg-blue-500/20 flex items-center justify-center">
                <svg className="w-4 h-4 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-white">Contradiction Graph</p>
                <p className="text-xs text-gray-400">Visual network of policy conflicts</p>
              </div>
            </a>

            <a
              href="/documents"
              className="flex items-center gap-3 p-3 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors"
            >
              <div className="w-8 h-8 rounded-lg bg-purple-500/20 flex items-center justify-center">
                <svg className="w-4 h-4 text-purple-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-white">Manage Documents</p>
                <p className="text-xs text-gray-400">{documents.total} ingested</p>
              </div>
            </a>
          </div>
        </div>
      </div>

      {/* Recent Contradictions */}
      {contradictions.contradictions.length > 0 && (
        <div className="card">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-lg font-semibold text-white">Recent Contradictions</h2>
            <a href="/contradictions" className="text-sm text-blue-400 hover:text-blue-300">
              View all →
            </a>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 border-b border-gray-800">
                  <th className="pb-2 pr-4">Severity</th>
                  <th className="pb-2 pr-4">Type</th>
                  <th className="pb-2 pr-4">Confidence</th>
                  <th className="pb-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-800">
                {contradictions.contradictions.slice(0, 5).map((c) => (
                  <tr key={c.id} className="text-gray-300">
                    <td className="py-2 pr-4">
                      <span
                        className={`badge px-2 py-0.5 rounded-full text-xs ${
                          c.severity === "critical"
                            ? "bg-red-500/20 text-red-300"
                            : c.severity === "major"
                            ? "bg-orange-500/20 text-orange-300"
                            : "bg-yellow-500/20 text-yellow-300"
                        }`}
                      >
                        {c.severity || "?"}
                      </span>
                    </td>
                    <td className="py-2 pr-4 text-gray-400">
                      {c.contradiction_type?.replace("_", " ") || "—"}
                    </td>
                    <td className="py-2 pr-4">
                      {Math.round(c.contradiction_prob * 100)}%
                    </td>
                    <td className="py-2">
                      {c.is_resolved ? (
                        <span className="text-green-400">Resolved</span>
                      ) : (
                        <span className="text-amber-400">Open</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
