import React from "react";
import DocumentUpload from "../components/DocumentUpload";
import ChatWindow from "../components/ChatWindow";

export default function Dashboard() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            🚀 Enterprise Copilot
          </h1>
          <p className="text-gray-600">
            Upload documents and get instant answers powered by AI
          </p>
        </div>

        {/* Two Column Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left: Upload */}
          <div className="lg:col-span-1">
            <DocumentUpload />
          </div>

          {/* Right: Chat */}
          <div className="lg:col-span-2">
            <ChatWindow />
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-8 text-gray-600 text-sm">
          <p>💡 Upload PDF/TXT files, then ask questions about your documents</p>
        </div>
      </div>
    </div>
  );
}
