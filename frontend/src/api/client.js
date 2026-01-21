const API_BASE = "http://127.0.0.1:8000";

export const ingestText = async (docId, source, text) => {
  const response = await fetch(`${API_BASE}/ingest/text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ doc_id: docId, source, text }),
  });
  if (!response.ok) throw new Error("Failed to ingest text");
  return response.json();
};

export const uploadFile = async (file, docId, source) => {
  const formData = new FormData();
  formData.append("file", file);
  if (docId) formData.append("doc_id", docId);
  if (source) formData.append("source", source);

  const response = await fetch(`${API_BASE}/ingest/upload`, {
    method: "POST",
    body: formData,
  });
  if (!response.ok) throw new Error("Failed to upload file");
  return response.json();
};

export const chat = async (query) => {
  const response = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });
  if (!response.ok) throw new Error("Failed to send message");
  return response.json();
};
