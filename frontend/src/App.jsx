
import { useCallback, useEffect, useRef, useState } from "react";
import "./App.css";
import AuthScreen from "./AuthScreen";
import {
  apiFetch,
  getAuth,
  saveAuth,
  clearAuth,
  updateActiveWorkspace,
} from "./api";

function formatFileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function formatDate(value) {
  if (!value) return "—";

  return new Date(value).toLocaleDateString(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

async function readResponse(response) {
  const result = await response.json().catch(() => ({}));

  if (!response.ok) {
    const detail = result.detail;

    if (Array.isArray(detail)) {
      throw new Error(
        detail.map((item) => item.msg || "Invalid input").join(" ")
      );
    }

    throw new Error(
      typeof detail === "string" ? detail : "The request failed."
    );
  }

  return result;
}

function App() {
  const [auth, setAuth] = useState(() => getAuth());
  const [activePage, setActivePage] = useState("assistant");

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [sending, setSending] = useState(false);
  const [chatError, setChatError] = useState("");

  const [documents, setDocuments] = useState([]);
  const [documentsLoading, setDocumentsLoading] = useState(false);
  const [documentsError, setDocumentsError] = useState("");
  const [documentMessage, setDocumentMessage] = useState("");
  const [documentActionId, setDocumentActionId] = useState(null);

  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState("");
  const [uploadResult, setUploadResult] = useState(null);

  const fileInputRef = useRef(null);

  const activeWorkspace = auth?.workspaces?.find(
    (workspace) => workspace.id === auth.activeWorkspaceId
  );

  function handleAuthenticated(response) {
    try {
      const savedAuth = saveAuth(response);

      setAuth(savedAuth);
      setActivePage("assistant");
      setQuestion("");
      setMessages([]);
      setDocuments([]);
      setChatError("");
      setDocumentsError("");
      setDocumentMessage("");
    } catch (error) {
      clearAuth();
      setAuth(null);
      setChatError(error.message);
    }
  }

  function handleLogout() {
    clearAuth();
    setAuth(null);
    setActivePage("assistant");
    setQuestion("");
    setMessages([]);
    setDocuments([]);
    setChatError("");
    setDocumentsError("");
    setDocumentMessage("");
    setSelectedFile(null);
    setUploadError("");
    setUploadResult(null);
  }

  function handleWorkspaceChange(event) {
    try {
      const updatedAuth = updateActiveWorkspace(event.target.value);

      if (!updatedAuth) return;

      setAuth(updatedAuth);
      setMessages([]);
      setDocuments([]);
      setQuestion("");
      setChatError("");
      setDocumentsError("");
      setDocumentMessage("");
      setSelectedFile(null);
      setUploadError("");
      setUploadResult(null);

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    } catch (error) {
      setDocumentsError(error.message);
    }
  }

  useEffect(() => {
    function handleUnauthorized() {
      setAuth(null);
      setMessages([]);
      setDocuments([]);
      setQuestion("");
      setChatError("Your session has expired. Please sign in again.");
    }

    window.addEventListener(
      "supportflow:unauthorized",
      handleUnauthorized
    );

    return () => {
      window.removeEventListener(
        "supportflow:unauthorized",
        handleUnauthorized
      );
    };
  }, []);

  const refreshDocuments = useCallback(async () => {
    setDocumentsLoading(true);
    setDocumentsError("");

    try {
      const response = await apiFetch("/api/v1/documents");
      const result = await readResponse(response);

      setDocuments(result.documents || []);
    } catch (error) {
      setDocumentsError(error.message || "Unable to load documents.");
    } finally {
      setDocumentsLoading(false);
    }
  }, []);

  useEffect(() => {
    if (auth && activePage === "knowledge") {
      refreshDocuments();
    }
  }, [auth?.activeWorkspaceId, activePage, refreshDocuments]);

  async function handleChatSubmit(event) {
    event.preventDefault();

    const submittedQuestion = question.trim();

    if (!submittedQuestion || sending) return;

    setMessages((previous) => [
      ...previous,
      { role: "user", content: submittedQuestion },
    ]);

    setQuestion("");
    setSending(true);
    setChatError("");

    try {
      const response = await apiFetch("/api/v1/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: submittedQuestion }),
      });

      const result = await readResponse(response);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: result.answer,
          sources: result.sources || [],
        },
      ]);
    } catch (error) {
      setChatError(error.message || "Unable to connect to the backend.");
    } finally {
      setSending(false);
    }
  }

  function handleFileSelection(event) {
    const file = event.target.files?.[0];

    setUploadError("");
    setUploadResult(null);

    if (!file) {
      setSelectedFile(null);
      return;
    }

    const allowedExtensions = [".pdf", ".md", ".markdown"];
    const extension = file.name
      .toLowerCase()
      .slice(file.name.lastIndexOf("."));

    if (!allowedExtensions.includes(extension)) {
      setUploadError("Please select a PDF or Markdown file.");
      setSelectedFile(null);
      event.target.value = "";
      return;
    }

    if (file.size > 20 * 1024 * 1024) {
      setUploadError("File size must not exceed 20 MB.");
      setSelectedFile(null);
      event.target.value = "";
      return;
    }

    setSelectedFile(file);
  }

  async function handleUpload(event) {
    event.preventDefault();

    if (!selectedFile || uploading) return;

    setUploading(true);
    setUploadError("");
    setUploadResult(null);
    setDocumentMessage("");

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const response = await apiFetch("/api/v1/documents", {
        method: "POST",
        body: formData,
      });

      const result = await readResponse(response);

      setUploadResult(result);
      setSelectedFile(null);

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }

      await refreshDocuments();
    } catch (error) {
      setUploadError(error.message || "Document upload failed.");
    } finally {
      setUploading(false);
    }
  }

  async function handleDeleteDocument(document) {
    const confirmed = window.confirm(
      `Delete "${document.original_filename}"?\n\nThis will remove the original file and its indexed content.`
    );

    if (!confirmed || documentActionId) return;

    setDocumentActionId(document.id);
    setDocumentMessage("");
    setDocumentsError("");

    try {
      const response = await apiFetch(
        `/api/v1/documents/${document.id}`,
        { method: "DELETE" }
      );

      await readResponse(response);

      setDocumentMessage(
        `"${document.original_filename}" was deleted successfully.`
      );

      await refreshDocuments();
    } catch (error) {
      setDocumentsError(error.message || "Document deletion failed.");
    } finally {
      setDocumentActionId(null);
    }
  }

  async function handleReindexDocument(document) {
    if (documentActionId) return;

    setDocumentActionId(document.id);
    setDocumentMessage("");
    setDocumentsError("");

    try {
      const response = await apiFetch(
        `/api/v1/documents/${document.id}/reindex`,
        { method: "POST" }
      );

      const result = await readResponse(response);

      setDocumentMessage(
        `"${document.original_filename}" was re-indexed successfully. ${result.indexed_chunk_count} chunks indexed.`
      );

      await refreshDocuments();
    } catch (error) {
      setDocumentsError(error.message || "Document re-indexing failed.");
      await refreshDocuments();
    } finally {
      setDocumentActionId(null);
    }
  }

  function openPage(page) {
    setActivePage(page);
    setDocumentMessage("");
    setDocumentsError("");
  }

  if (!auth) {
    return <AuthScreen onAuthenticated={handleAuthenticated} />;
  }

  if (!activeWorkspace) {
    return <AuthScreen onAuthenticated={handleAuthenticated} />;
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-logo">S</div>
          <div>
            <h2>SupportFlow</h2>
            <span>AI SUPPORT PLATFORM</span>
          </div>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <select
          className="workspace-selector"
          value={auth.activeWorkspaceId}
          onChange={handleWorkspaceChange}
          aria-label="Select workspace"
        >
          {auth.workspaces.map((workspace) => (
            <option key={workspace.id} value={workspace.id}>
              {workspace.name}
            </option>
          ))}
        </select>

        <nav className="sidebar-nav">
          <button
            type="button"
            className={`nav-item ${activePage === "assistant" ? "active" : ""}`}
            onClick={() => openPage("assistant")}
          >
            <span>◈</span> Support Assistant
          </button>

          <button
            type="button"
            className={`nav-item ${activePage === "knowledge" ? "active" : ""}`}
            onClick={() => openPage("knowledge")}
          >
            <span>▤</span> Knowledge Base
          </button>

          <div className="nav-item nav-item-disabled">
            <span>◎</span> Conversations
          </div>
        </nav>

        <div className="sidebar-bottom">
          <div className="engine-card">
            <div className="engine-heading">
              <span className="online-dot" />
              AI Engine
            </div>
            <p>Ollama integration</p>
            <span className="engine-tag">AI RUNTIME</span>
          </div>

          <div className="profile">
            <div className="profile-avatar">
              {(auth.user.email || "U").charAt(0).toUpperCase()}
            </div>

            <div className="profile-details">
              <strong>{auth.user.email}</strong>
              <span>{activeWorkspace.role || "Member"}</span>
            </div>

            <button
              type="button"
              className="profile-logout"
              onClick={handleLogout}
              title="Sign out"
              aria-label="Sign out"
            >
              ↪
            </button>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            {activeWorkspace.name} <span>/</span>
            {activePage === "assistant" ? "Support Assistant" : "Knowledge Base"}
          </div>

          <div className="topbar-right">
            <div className="environment-badge">
              <span className="online-dot" />
              Development
            </div>

            <div className="topbar-avatar">
              {(auth.user.email || "U").charAt(0).toUpperCase()}
            </div>
          </div>
        </header>

        <div className="page-content">
          {activePage === "assistant" ? (
            <>
              <section className="page-heading">
                <div>
                  <div className="eyebrow">CUSTOMER EXPERIENCE</div>
                  <h1>Support Assistant</h1>
                  <p>
                    Help customers with policy questions and support requests.
                  </p>
                </div>

                <div className="model-indicator">
                  <span className="model-icon">✳</span>
                  <div>
                    <strong>AI Assistant</strong>
                    <span>Powered by configurable AI providers</span>
                  </div>
                </div>
              </section>

              <section className="assistant-layout">
                <div className="chat-card">
                  <div className="card-header">
                    <div>
                      <h2>Conversation</h2>
                      <p>Ask questions using your business knowledge</p>
                    </div>

                    <span className="conversation-status">
                      {messages.length > 0 ? "ACTIVE SESSION" : "NEW SESSION"}
                    </span>
                  </div>

                  <div className="chat-body">
                    {messages.length === 0 ? (
                      <div className="welcome-content">
                        <div className="welcome-icon">✳</div>
                        <h2>How can I help you today?</h2>
                        <p>
                          Ask questions about company policies, refunds,
                          cancellations and customer support.
                        </p>

                        <div className="suggestion-list">
                          <div className="suggestion-label">
                            EXAMPLE QUESTIONS
                          </div>

                          {[
                            "How many days do customers have to request a refund?",
                            "What is the cancellation policy?",
                            "What documents are available in the knowledge base?",
                          ].map((example) => (
                            <button
                              type="button"
                              className="suggestion"
                              key={example}
                              onClick={() => setQuestion(example)}
                            >
                              <span>↗</span>
                              {example}
                            </button>
                          ))}
                        </div>
                      </div>
                    ) : (
                      <div className="message-list">
                        {messages.map((message, index) => (
                          <div
                            className={`message-row ${message.role}`}
                            key={`${message.role}-${index}`}
                          >
                            <div className="message-avatar">
                              {message.role === "user" ? "You" : "AI"}
                            </div>

                            <div className="message-content">
                              <div className="message-author">
                                {message.role === "user"
                                  ? "You"
                                  : "SupportFlow AI"}
                              </div>

                              <div className="message-text">
                                {message.content}
                              </div>

                              {message.role === "assistant" &&
                                message.sources?.length > 0 && (
                                  <div className="source-list">
                                    <strong>Sources</strong>

                                    {message.sources.map(
                                      (source, sourceIndex) => (
                                        <div
                                          className="source-item"
                                          key={`${source.source_name}-${source.chunk_index}-${sourceIndex}`}
                                        >
                                          <span>
                                            {source.source_name || "Document"}
                                          </span>

                                          {source.heading && (
                                            <span>{source.heading}</span>
                                          )}

                                          {source.page_number != null && (
                                            <span>
                                              Page: {source.page_number}
                                            </span>
                                          )}
                                        </div>
                                      )
                                    )}
                                  </div>
                                )}
                            </div>
                          </div>
                        ))}

                        {sending && (
                          <div className="message-row assistant">
                            <div className="message-avatar">AI</div>

                            <div className="message-content">
                              <div className="message-author">
                                SupportFlow AI
                              </div>

                              <div className="message-text typing-indicator">
                                Searching knowledge and generating an answer...
                              </div>
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </div>

                  {chatError && (
                    <p className="chat-error" role="alert">
                      {chatError}
                    </p>
                  )}

                  <form className="composer" onSubmit={handleChatSubmit}>
                    <input
                      value={question}
                      onChange={(event) => setQuestion(event.target.value)}
                      placeholder="Ask SupportFlow anything..."
                      disabled={sending}
                    />

                    <button
                      type="submit"
                      disabled={!question.trim() || sending}
                    >
                      {sending ? "Sending..." : "Send"}
                      <span>↑</span>
                    </button>
                  </form>

                  <div className="chat-disclaimer">
                    AI responses should be verified against their cited sources.
                  </div>
                </div>
              </section>
            </>
          ) : (
            <>
              <section className="page-heading">
                <div>
                  <div className="eyebrow">KNOWLEDGE MANAGEMENT</div>
                  <h1>Knowledge Base</h1>
                  <p>
                    Manage the documents used by your AI assistant to answer
                    support questions.
                  </p>
                </div>

                <div className="knowledge-summary">
                  <span className="knowledge-summary-icon">▤</span>
                  <div>
                    <strong>{documents.length}</strong>
                    <span>Documents</span>
                  </div>
                </div>
              </section>

              <section className="knowledge-page">
                <div className="knowledge-upload-card">
                  <div className="knowledge-upload-heading">
                    <div>
                      <h2>Add knowledge</h2>
                      <p>
                        Upload policies, FAQs and other support documents.
                      </p>
                    </div>

                    <span className="document-icon">↑</span>
                  </div>

                  <form className="document-upload-form" onSubmit={handleUpload}>
                    <input
                      ref={fileInputRef}
                      type="file"
                      accept=".pdf,.md,.markdown"
                      onChange={handleFileSelection}
                      hidden
                    />

                    <div className="upload-selection">
                      <div className="upload-selection-icon">↑</div>

                      <div className="upload-selection-text">
                        <strong>
                          {selectedFile
                            ? selectedFile.name
                            : "Choose a document to upload"}
                        </strong>

                        <span>PDF or Markdown · Maximum 20 MB</span>
                      </div>

                      <button
                        type="button"
                        className="secondary-button"
                        disabled={uploading}
                        onClick={() => fileInputRef.current?.click()}
                      >
                        Browse files
                      </button>
                    </div>

                    {uploadError && (
                      <p className="upload-error" role="alert">
                        {uploadError}
                      </p>
                    )}

                    {uploadResult && (
                      <div className="upload-success" role="status">
                        <strong>Document indexed successfully</strong>
                        <p>{uploadResult.source_name}</p>
                        <p>
                          Indexed chunks: {uploadResult.indexed_chunk_count}
                        </p>
                      </div>
                    )}

                    {selectedFile && (
                      <div className="upload-submit-row">
                        <span>{formatFileSize(selectedFile.size)}</span>

                        <button
                          type="submit"
                          className="primary-button"
                          disabled={uploading}
                        >
                          {uploading
                            ? "Uploading and indexing..."
                            : "Upload document"}
                        </button>
                      </div>
                    )}

                    {uploading && (
                      <p className="upload-feedback">
                        Processing your document. This may take a moment.
                      </p>
                    )}
                  </form>
                </div>

                <div className="document-list-card">
                  <div className="document-list-heading">
                    <div>
                      <h2>Documents</h2>
                      <p>
                        Documents available to your support assistant.
                      </p>
                    </div>

                    <button
                      type="button"
                      className="secondary-button"
                      onClick={refreshDocuments}
                      disabled={documentsLoading}
                    >
                      {documentsLoading ? "Refreshing..." : "Refresh"}
                    </button>
                  </div>

                  {documentsError && (
                    <p className="upload-error document-alert" role="alert">
                      {documentsError}
                    </p>
                  )}

                  {documentMessage && (
                    <p className="document-success-message" role="status">
                      {documentMessage}
                    </p>
                  )}

                  {documentsLoading && documents.length === 0 ? (
                    <div className="document-empty-state">
                      Loading documents...
                    </div>
                  ) : documents.length === 0 ? (
                    <div className="document-empty-state">
                      <div className="document-empty-icon">▤</div>
                      <strong>No documents yet</strong>
                      <p>
                        Upload your first document to start building your
                        knowledge base.
                      </p>
                    </div>
                  ) : (
                    <div className="document-table-wrapper">
                      <table className="document-table">
                        <thead>
                          <tr>
                            <th>DOCUMENT</th>
                            <th>SIZE</th>
                            <th>STATUS</th>
                            <th>CHUNKS</th>
                            <th>LAST INDEXED</th>
                            <th>ACTIONS</th>
                          </tr>
                        </thead>

                        <tbody>
                          {documents.map((document) => {
                            const isBusy = documentActionId === document.id;

                            return (
                              <tr key={document.id}>
                                <td>
                                  <div className="document-name-cell">
                                    <span className="file-type-icon">
                                      {document.file_format === "pdf"
                                        ? "PDF"
                                        : "MD"}
                                    </span>

                                    <div>
                                      <strong>
                                        {document.original_filename}
                                      </strong>

                                      <span>
                                        Added {formatDate(document.created_at)}
                                      </span>
                                    </div>
                                  </div>
                                </td>

                                <td>
                                  {formatFileSize(document.file_size_bytes)}
                                </td>

                                <td>
                                  <span
                                    className={`status-badge status-${document.indexing_status}`}
                                  >
                                    <span />
                                    {document.indexing_status}
                                  </span>
                                </td>

                                <td>{document.indexed_chunk_count}</td>

                                <td>{formatDate(document.indexed_at)}</td>

                                <td>
                                  <div className="document-actions">
                                    <button
                                      type="button"
                                      className="table-action"
                                      disabled={Boolean(documentActionId)}
                                      onClick={() =>
                                        handleReindexDocument(document)
                                      }
                                    >
                                      {isBusy ? "Working..." : "Re-index"}
                                    </button>

                                    <button
                                      type="button"
                                      className="table-action table-action-danger"
                                      disabled={Boolean(documentActionId)}
                                      onClick={() =>
                                        handleDeleteDocument(document)
                                      }
                                    >
                                      Delete
                                    </button>
                                  </div>
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  )}

                  {documents.some(
                    (document) => document.indexing_error
                  ) && (
                    <div className="document-errors">
                      {documents
                        .filter((document) => document.indexing_error)
                        .map((document) => (
                          <p key={document.id}>
                            <strong>{document.original_filename}:</strong>{" "}
                            {document.indexing_error}
                          </p>
                        ))}
                    </div>
                  )}
                </div>
              </section>
            </>
          )}

          <footer className="page-footer">
            <span>SupportFlow AI</span>
            <span>AI-powered · Provider-independent architecture</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

export default App;
