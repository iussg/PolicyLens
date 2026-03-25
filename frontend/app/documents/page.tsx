"use client";

import { useState, useEffect } from "react";
import { api, Document } from "@/lib/api";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);

  const fetchDocs = async () => {
    try {
      const data = await api.getDocuments();
      setDocuments(data.documents);
      setTotal(data.total);
    } catch {
      setDocuments([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocs();
  }, []);

  const handleUpload = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setUploading(true);
    const form = e.currentTarget;
    const formData = new FormData(form);
    try {
      await api.ingestDocument(formData);
      form.reset();
      fetchDocs();
    } catch {
      alert("Upload failed. Make sure the API is running.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="animate-in">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">Documents</h1>
        <p className="text-gray-400">{total} policy document{total !== 1 ? "s" : ""} in corpus</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload Form */}
        <div className="card lg:col-span-1">
          <h2 className="text-lg font-semibold text-white mb-4">Upload New Document</h2>
          <form id="upload-form" onSubmit={handleUpload} className="space-y-3">
            <div>
              <label className="text-xs text-gray-400 mb-1 block">File (PDF, DOCX, TXT)</label>
              <input
                id="file-input"
                type="file"
                name="file"
                accept=".pdf,.docx,.txt"
                required
                className="w-full text-xs text-gray-400 bg-gray-800 rounded-lg border border-gray-700 p-2 focus:outline-none file:mr-3 file:py-1 file:px-2 file:rounded file:bg-blue-600 file:text-white file:text-xs file:border-0 file:cursor-pointer"
              />
            </div>
            <div>
              <label className="text-xs text-gray-400 mb-1 block">Title *</label>
              <input
                id="title-input"
                type="text"
                name="title"
                required
                placeholder="GDPR Article 17"
                className="w-full bg-gray-800 text-gray-300 rounded-lg border border-gray-700 px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
              />
            </div>
            <div>
              <label className="text-xs text-gray-400 mb-1 block">Organization</label>
              <input
                id="organization-input"
                type="text"
                name="organization"
                placeholder="EU / MIT / Acme Corp"
                className="w-full bg-gray-800 text-gray-300 rounded-lg border border-gray-700 px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
              />
            </div>
            <div>
              <label className="text-xs text-gray-400 mb-1 block">Domain</label>
              <select
                id="domain-input"
                name="domain"
                className="w-full bg-gray-800 text-gray-300 rounded-lg border border-gray-700 px-3 py-2 text-sm focus:outline-none"
              >
                <option value="">Select domain...</option>
                <option value="data_privacy">Data Privacy</option>
                <option value="hr">HR</option>
                <option value="security">Security</option>
                <option value="compliance">Compliance</option>
                <option value="finance">Finance</option>
                <option value="legal">Legal</option>
                <option value="engineering">Engineering</option>
                <option value="operations">Operations</option>
              </select>
            </div>
            <button
              id="upload-submit"
              type="submit"
              disabled={uploading}
              className="w-full py-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-sm rounded-lg transition-colors font-medium"
            >
              {uploading ? "Uploading..." : "Upload & Ingest"}
            </button>
          </form>
        </div>

        {/* Document List */}
        <div className="lg:col-span-2">
          {loading ? (
            <div className="card flex items-center justify-center h-40">
              <div className="animate-spin w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full" />
            </div>
          ) : documents.length === 0 ? (
            <div className="card text-center py-16">
              <p className="text-gray-500 text-xl mb-2">No documents yet</p>
              <p className="text-gray-600 text-sm">Upload a policy document to get started</p>
            </div>
          ) : (
            <div className="space-y-3">
              {documents.map((doc) => (
                <div key={doc.id} className="card hover:border-gray-700 transition-all animate-in">
                  <div className="flex items-start justify-between gap-4">
                    <div className="min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <h3 className="text-white font-medium truncate">{doc.title}</h3>
                        <span className="text-xs text-gray-600 flex-shrink-0">v{doc.version}</span>
                      </div>
                      <div className="flex items-center gap-2 flex-wrap">
                        {doc.organization && (
                          <span className="text-xs text-gray-500">{doc.organization}</span>
                        )}
                        {doc.domain && (
                          <span className="text-xs bg-gray-800 text-gray-400 px-2 py-0.5 rounded">
                            {doc.domain.replace("_", " ")}
                          </span>
                        )}
                      </div>
                    </div>
                    <div className="text-right flex-shrink-0">
                      <p className="text-xl font-bold text-blue-400">{doc.clause_count}</p>
                      <p className="text-xs text-gray-500">clauses</p>
                    </div>
                  </div>
                  <div className="mt-3 flex gap-2">
                    <a
                      href={`/documents/${doc.id}`}
                      className="text-xs px-3 py-1 bg-gray-800 hover:bg-gray-700 text-gray-300 rounded-lg transition-colors"
                    >
                      View Details
                    </a>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
