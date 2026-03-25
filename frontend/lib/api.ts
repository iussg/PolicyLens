const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export interface ClauseInfo {
  id: string;
  text: string;
  section: string | null;
  document_id: string;
  document_title: string;
}

export interface Contradiction {
  id: string;
  clause_a_id: string;
  clause_b_id: string;
  contradiction_prob: number;
  severity: "critical" | "major" | "minor" | null;
  contradiction_type: string | null;
  plain_english_explanation: string | null;
  suggested_resolution: string | null;
  is_resolved: boolean;
  created_at: string;
}

export interface Document {
  id: string;
  title: string;
  organization: string | null;
  domain: string | null;
  version: number;
  clause_count: number;
  created_at: string;
}

export interface ContradictionList {
  contradictions: Contradiction[];
  total: number;
}

export interface DocumentList {
  documents: Document[];
  total: number;
}

export const api = {
  getContradictions: async (params?: {
    severity?: string;
    resolved?: boolean;
    domain?: string;
    skip?: number;
    limit?: number;
  }): Promise<ContradictionList> => {
    const query = new URLSearchParams();
    if (params?.severity) query.set("severity", params.severity);
    if (params?.resolved !== undefined)
      query.set("resolved", String(params.resolved));
    if (params?.domain) query.set("domain", params.domain);
    if (params?.skip !== undefined) query.set("skip", String(params.skip));
    if (params?.limit !== undefined) query.set("limit", String(params.limit));
    const res = await fetch(`${API_BASE}/contradictions?${query}`);
    if (!res.ok) throw new Error("Failed to fetch contradictions");
    return res.json();
  },

  getContradiction: async (id: string): Promise<Contradiction> => {
    const res = await fetch(`${API_BASE}/contradictions/${id}`);
    if (!res.ok) throw new Error("Contradiction not found");
    return res.json();
  },

  getDocuments: async (): Promise<DocumentList> => {
    const res = await fetch(`${API_BASE}/documents`);
    if (!res.ok) throw new Error("Failed to fetch documents");
    return res.json();
  },

  getDocument: async (id: string): Promise<Document> => {
    const res = await fetch(`${API_BASE}/documents/${id}`);
    if (!res.ok) throw new Error("Document not found");
    return res.json();
  },

  scanDocument: async (documentId: string) => {
    const res = await fetch(`${API_BASE}/contradictions/scan/${documentId}`, {
      method: "POST",
    });
    if (!res.ok) throw new Error("Scan failed");
    return res.json();
  },

  resolveContradiction: async (contradictionId: string): Promise<Contradiction> => {
    const res = await fetch(
      `${API_BASE}/contradictions/${contradictionId}/resolve`,
      { method: "PATCH" }
    );
    if (!res.ok) throw new Error("Failed to resolve contradiction");
    return res.json();
  },

  ingestDocument: async (formData: FormData): Promise<Document> => {
    const res = await fetch(`${API_BASE}/documents`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) throw new Error("Ingestion failed");
    return res.json();
  },
};
