import React, { useState } from "react";

export default function DocumentUpload() {
  const [files, setFiles] = useState([]);
  const [docId, setDocId] = useState("");
  const [source, setSource] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const handleDrop = (e) => {
    e.preventDefault();
    const droppedFiles = [...e.dataTransfer.files];
    setFiles((prev) => [...prev, ...droppedFiles]);
  };

  const handleUpload = async () => {
    if (files.length === 0) {
      setMessage("Please select a file");
      return;
    }

    setLoading(true);
    try {
      const { uploadFile } = await import("../api/client");
      
      for (const file of files) {
        const result = await uploadFile(file, docId || file.name, source || file.name);
        setMessage(`✅ ${file.name}: ${result.chunks_added} chunks added`);
      }
      
      setFiles([]);
      setDocId("");
      setSource("");
    } catch (error) {
      setMessage(`❌ Error: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold mb-4">Upload Documents</h2>

      {/* Drag & Drop Zone */}
      <div
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
        className="border-2 border-dashed border-blue-300 rounded-lg p-8 text-center cursor-pointer hover:border-blue-500 transition"
      >
        <p className="text-gray-600 mb-2">📁 Drag & drop files here</p>
        <p className="text-sm text-gray-400">or click to select (PDF, TXT)</p>
        <input
          type="file"
          multiple
          accept=".pdf,.txt"
          onChange={(e) => setFiles([...files, ...e.target.files])}
          className="hidden"
          id="file-input"
        />
        <label htmlFor="file-input" className="block">
          <button className="mt-4 bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700">
            Browse Files
          </button>
        </label>
      </div>

      {/* File List */}
      {files.length > 0 && (
        <div className="mt-4">
          <p className="font-semibold text-gray-700 mb-2">Selected Files:</p>
          <div className="space-y-2">
            {files.map((file, idx) => (
              <div key={idx} className="flex justify-between items-center bg-gray-100 p-3 rounded">
                <span className="text-sm">{file.name}</span>
                <button
                  onClick={() => setFiles(files.filter((_, i) => i !== idx))}
                  className="text-red-600 hover:text-red-800 text-sm"
                >
                  Remove
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Metadata */}
      <div className="mt-4 space-y-3">
        <input
          type="text"
          placeholder="Document ID (optional)"
          value={docId}
          onChange={(e) => setDocId(e.target.value)}
          className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600"
        />
        <input
          type="text"
          placeholder="Source/Title (optional)"
          value={source}
          onChange={(e) => setSource(e.target.value)}
          className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600"
        />
      </div>

      {/* Upload Button */}
      <button
        onClick={handleUpload}
        disabled={loading || files.length === 0}
        className="w-full mt-4 bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 disabled:opacity-50 font-semibold"
      >
        {loading ? "Uploading..." : "Upload Files"}
      </button>

      {/* Message */}
      {message && (
        <div className="mt-4 p-3 bg-gray-100 rounded-lg text-sm text-gray-700">
          {message}
        </div>
      )}
    </div>
  );
}
