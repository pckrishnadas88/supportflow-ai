
import { useRef, useState } from "react";
import "./App.css";

const API_BASE_URL = "http://localhost:8000";

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [sending, setSending] = useState(false);
  const [chatError, setChatError] = useState("");

  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState("");
  const [uploadResult, setUploadResult] = useState(null);

  const fileInputRef = useRef(null);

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
      const response = await fetch(`${API_BASE_URL}/api/v1/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: submittedQuestion }),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Unable to get an answer.");
      }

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

  function useExampleQuestion(example) {
    setQuestion(example);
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

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/v1/documents`,
        {
          method: "POST",
          body: formData,
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Document upload failed.");
      }

      setUploadResult(result);
      setSelectedFile(null);

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    } catch (error) {
      setUploadError(error.message || "Unable to connect to the backend.");
    } finally {
      setUploading(false);
    }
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

        <nav className="sidebar-nav">
          <div className="nav-item active">
            <span>◈</span> Support Assistant
          </div>
          <div className="nav-item">
            <span>▤</span> Knowledge Base
          </div>
          <div className="nav-item">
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
            <div className="profile-avatar">SF</div>
            <div>
              <strong>Support Workspace</strong>
              <span>Administrator</span>
            </div>
            <span className="profile-menu">···</span>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> Support Assistant
          </div>

          <div className="topbar-right">
            <div className="environment-badge">
              <span className="online-dot" />
              Development
            </div>
            <div className="topbar-avatar">SF</div>
          </div>
        </header>

        <div className="page-content">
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

          <section className="dashboard-grid">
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
                          onClick={() => useExampleQuestion(example)}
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

                                {message.sources.map((source, sourceIndex) => (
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
                                ))}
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

            <aside className="knowledge-card">
              <div className="card-header">
                <div>
                  <h2>Knowledge Base</h2>
                  <p>Manage support documents</p>
                </div>
                <span className="document-icon">▤</span>
              </div>

              <div className="upload-box">
                <div className="upload-symbol">↑</div>
                <h3>Upload a document</h3>
                <p>
                  Add company policies and support documentation
                  to your knowledge base.
                </p>

                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.md,.markdown"
                  onChange={handleFileSelection}
                  hidden
                />

                <button
                  type="button"
                  className="upload-button"
                  disabled={uploading}
                  onClick={() => fileInputRef.current?.click()}
                >
                  Choose files
                </button>

                <span className="file-types">
                  PDF, MD · Maximum 20 MB
                </span>

                {selectedFile && (
                  <p className="upload-feedback">
                    Selected: {selectedFile.name}
                  </p>
                )}

                {selectedFile && (
                  <button
                    type="button"
                    className="upload-button"
                    disabled={uploading}
                    onClick={handleUpload}
                  >
                    {uploading ? "Uploading and indexing..." : "Upload document"}
                  </button>
                )}

                {uploading && (
                  <p className="upload-feedback">
                    Processing your document. This may take a moment.
                  </p>
                )}

                {uploadError && (
                  <p className="upload-error" role="alert">
                    {uploadError}
                  </p>
                )}

                {uploadResult && (
                  <div className="upload-success" role="status">
                    <strong>Document indexed successfully</strong>
                    <p>
                      {uploadResult.source_name || selectedFile?.name || "Document"}
                    </p>
                    <p>
                      Indexed chunks: {
                        uploadResult.indexed_chunk_count ??
                        uploadResult.chunks_indexed ??
                        "—"
                      }
                    </p>
                  </div>
                )}
              </div>

              <div className="knowledge-divider" />

              <div className="knowledge-section">
                <h3>How it works</h3>

                <div className="process-step">
                  <span className="step-number">01</span>
                  <div>
                    <strong>Upload documents</strong>
                    <p>Add your business knowledge</p>
                  </div>
                </div>

                <div className="process-step">
                  <span className="step-number">02</span>
                  <div>
                    <strong>Generate embeddings</strong>
                    <p>Convert content into searchable vectors</p>
                  </div>
                </div>

                <div className="process-step">
                  <span className="step-number">03</span>
                  <div>
                    <strong>Retrieve relevant content</strong>
                    <p>Ground AI responses in your documents</p>
                  </div>
                </div>
              </div>
            </aside>
          </section>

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
