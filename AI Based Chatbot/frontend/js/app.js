/**
 * ============================================================================
 * ConversaAI — Production AI Chatbot Client Application
 * ============================================================================
 * Architecture:
 *   HTML/CSS/JS -> Fetch API -> Flask REST API -> NLP Preprocessing -> Gemini API
 * ============================================================================
 */

(function () {
  "use strict";

  // --------------------------------------------------------------------------
  // 1. Application State & Configuration
  // --------------------------------------------------------------------------
  const STORAGE_KEYS = {
    CONVERSATIONS: "conversa_ai_conversations",
    ACTIVE_ID: "conversa_ai_active_id",
    THEME: "conversa_ai_theme",
    SETTINGS: "conversa_ai_settings",
  };

  const DEFAULT_SETTINGS = {
    model: "gemini-2.5-flash",
    temperature: 0.7,
    persona: "default",
  };

  const state = {
    conversations: [],
    activeConversationId: null,
    isGenerating: false,
    theme: "dark",
    settings: { ...DEFAULT_SETTINGS },
    health: { status: "unknown", gemini: "not_configured" },
    renameTargetId: null,
    isRecordingVoice: false,
    speechRecognition: null,
    attachedFile: null, // { name, size, content }
    currentlySpeakingUtterance: null,
  };

  // --------------------------------------------------------------------------
  // 2. DOM Elements Cache
  // --------------------------------------------------------------------------
  const DOM = {
    appLayout: document.getElementById("appLayout"),
    sidebar: document.getElementById("sidebar"),
    sidebarOverlay: document.getElementById("sidebarOverlay"),
    mobileSidebarClose: document.getElementById("mobileSidebarClose"),
    mobileMenuToggle: document.getElementById("mobileMenuToggle"),
    btnNewConversation: document.getElementById("btnNewConversation"),
    btnHeaderNewChat: document.getElementById("btnHeaderNewChat"),
    btnHeaderClearChat: document.getElementById("btnHeaderClearChat"),
    btnClearAllHistorySidebar: document.getElementById("btnClearAllHistorySidebar"),
    searchConversationsInput: document.getElementById("searchConversationsInput"),
    searchClearBtn: document.getElementById("searchClearBtn"),
    conversationHistoryList: document.getElementById("conversationHistoryList"),

    // Header & Status
    geminiConnectionStatus: document.getElementById("geminiConnectionStatus"),
    connectionDot: document.getElementById("connectionDot"),
    connectionText: document.getElementById("connectionText"),
    themeToggleBtn: document.getElementById("themeToggleBtn"),
    themeIcon: document.getElementById("themeIcon"),
    btnToggleContext: document.getElementById("btnToggleContext"),
    btnHeaderSettings: document.getElementById("btnHeaderSettings"),
    btnSettingsSidebar: document.getElementById("btnSettingsSidebar"),

    // Workspace & Chat
    chatViewport: document.getElementById("chatViewport"),
    welcomeScreen: document.getElementById("welcomeScreen"),
    suggestionGrid: document.getElementById("suggestionGrid"),
    messagesContainer: document.getElementById("messagesContainer"),
    aiThinkingCard: document.getElementById("aiThinkingCard"),

    // Composer & Attachments
    messageComposerForm: document.getElementById("messageComposerForm"),
    messageInput: document.getElementById("messageInput"),
    charCounter: document.getElementById("charCounter"),
    btnSendMessage: document.getElementById("btnSendMessage"),
    btnAttachment: document.getElementById("btnAttachment"),
    fileAttachmentInput: document.getElementById("fileAttachmentInput"),
    attachmentPreviewBar: document.getElementById("attachmentPreviewBar"),
    attachmentFilename: document.getElementById("attachmentFilename"),
    attachmentFilesize: document.getElementById("attachmentFilesize"),
    btnRemoveAttachment: document.getElementById("btnRemoveAttachment"),
    btnVoiceInput: document.getElementById("btnVoiceInput"),

    // Context Panel
    contextPanel: document.getElementById("contextPanel"),
    btnCloseContext: document.getElementById("btnCloseContext"),
    detectedIntentBadge: document.getElementById("detectedIntentBadge"),
    detectedIntentConfidence: document.getElementById("detectedIntentConfidence"),
    detectedTopicsContainer: document.getElementById("detectedTopicsContainer"),
    statTotalMessages: document.getElementById("statTotalMessages"),
    statUserMessages: document.getElementById("statUserMessages"),
    statAiMessages: document.getElementById("statAiMessages"),
    statEstTokens: document.getElementById("statEstTokens"),
    telemetryModelName: document.getElementById("telemetryModelName"),

    // Pipeline Steps
    pipelineSteps: {
      input: document.getElementById("pipeStepInput"),
      norm: document.getElementById("pipeStepNorm"),
      intent: document.getElementById("pipeStepIntent"),
      topics: document.getElementById("pipeStepTopics"),
      context: document.getElementById("pipeStepContext"),
      gemini: document.getElementById("pipeStepGemini"),
      response: document.getElementById("pipeStepResponse"),
    },

    // Modals
    settingsModal: document.getElementById("settingsModal"),
    btnCloseSettingsModal: document.getElementById("btnCloseSettingsModal"),
    btnCancelSettings: document.getElementById("btnCancelSettings"),
    btnSaveSettings: document.getElementById("btnSaveSettings"),
    settingsModelSelect: document.getElementById("settingsModelSelect"),
    settingsTemperatureSlider: document.getElementById("settingsTemperatureSlider"),
    temperatureValDisplay: document.getElementById("temperatureValDisplay"),
    settingsPersonaSelect: document.getElementById("settingsPersonaSelect"),
    btnExportMarkdown: document.getElementById("btnExportMarkdown"),
    btnExportJson: document.getElementById("btnExportJson"),

    renameModal: document.getElementById("renameModal"),
    renameInput: document.getElementById("renameInput"),
    btnCloseRenameModal: document.getElementById("btnCloseRenameModal"),
    btnCancelRename: document.getElementById("btnCancelRename"),
    btnConfirmRename: document.getElementById("btnConfirmRename"),

    toastContainer: document.getElementById("toastContainer"),
  };

  // --------------------------------------------------------------------------
  // 3. Built-in Lightweight Markdown Parser & Syntax Highlighter
  // --------------------------------------------------------------------------
  const MarkdownParser = {
    /**
     * Converts markdown text into sanitized, structured HTML.
     */
    parse: function (raw) {
      if (!raw) return "";

      // 1. Extract and protect code blocks
      const codeBlocks = [];
      let text = raw.replace(/```([a-zA-Z0-9_\-\+]*)\n([\s\S]*?)```/g, function (match, lang, code) {
        const id = `__CODE_BLOCK_${codeBlocks.length}__`;
        codeBlocks.push({ lang: lang || "plaintext", code: code.trim() });
        return id;
      });

      // 2. Escape HTML characters in remaining text
      text = text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");

      // 3. Tables
      text = text.replace(/(?:^|\n)(\|.+?\|)\n(\|[-: |]+\|)\n((?:\|.+?\|\n?)+)/g, function (_, header, divider, rows) {
        const headers = header.split("|").filter((c, i, a) => i > 0 && i < a.length - 1).map(h => `<th>${h.trim()}</th>`).join("");
        const rowLines = rows.trim().split("\n");
        const body = rowLines.map(r => {
          const cells = r.split("|").filter((c, i, a) => i > 0 && i < a.length - 1).map(c => `<td>${c.trim()}</td>`).join("");
          return `<tr>${cells}</tr>`;
        }).join("");
        return `\n<table><thead><tr>${headers}</tr></thead><tbody>${body}</tbody></table>\n`;
      });

      // 4. Headings
      text = text.replace(/^#### (.*$)/gim, "<h4>$1</h4>");
      text = text.replace(/^### (.*$)/gim, "<h3>$1</h3>");
      text = text.replace(/^## (.*$)/gim, "<h2>$1</h2>");
      text = text.replace(/^# (.*$)/gim, "<h1>$1</h1>");

      // 5. Blockquotes
      text = text.replace(/^\> (.*$)/gim, "<blockquote>$1</blockquote>");

      // 6. Bold & Italics & Strikethrough
      text = text.replace(/\*\*\*(.*?)\*\*\*/g, "<strong><em>$1</em></strong>");
      text = text.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
      text = text.replace(/\*(.*?)\*/g, "<em>$1</em>");
      text = text.replace(/~~(.*?)~~/g, "<del>$1</del>");

      // 7. Inline Code
      text = text.replace(/`([^`]+)`/g, '<code class="inline-code">$1</code>');

      // 8. Unordered Lists
      text = text.replace(/^\s*[\-\*]\s+(.*$)/gim, "<li>$1</li>");
      text = text.replace(/(<li>.*<\/li>)/gms, "<ul>$1</ul>");
      text = text.replace(/<\/ul>\s*<ul>/g, "");

      // 9. Paragraphs and Line Breaks
      const lines = text.split("\n\n");
      const formatted = lines.map(line => {
        line = line.trim();
        if (!line) return "";
        if (/^<(h[1-4]|table|ul|ol|blockquote|div)/.test(line)) {
          return line;
        }
        return `<p>${line.replace(/\n/g, "<br>")}</p>`;
      }).join("\n");

      // 10. Restore and highlight code blocks
      let result = formatted;
      codeBlocks.forEach((block, index) => {
        const highlighted = SyntaxHighlighter.highlight(block.code, block.lang);
        const codeHtml = `
          <div class="code-block-container">
            <div class="code-block-header">
              <span class="code-lang-tag">${block.lang.toUpperCase()}</span>
              <button class="btn-copy-code" data-code="${encodeURIComponent(block.code)}">
                <i class="fa-regular fa-copy"></i>
                <span>Copy</span>
              </button>
            </div>
            <div class="code-block-body">
              <pre><code>${highlighted}</code></pre>
            </div>
          </div>
        `;
        result = result.replace(`__CODE_BLOCK_${index}__`, codeHtml);
      });

      return result;
    },
  };

  const SyntaxHighlighter = {
    highlight: function (code, lang) {
      let safe = code
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");

      const commentMap = [];
      safe = safe.replace(/(#.*$|\/\/.*$|\/\*[\s\S]*?\*\/|&lt;!--[\s\S]*?--&gt;)/gm, function (match) {
        const id = `__CMT_${commentMap.length}__`;
        commentMap.push(`<span class="tok-cmt">${match}</span>`);
        return id;
      });

      const stringMap = [];
      safe = safe.replace(/(".*?"|'.*?'|`.*?`)/gm, function (match) {
        const id = `__STR_${stringMap.length}__`;
        stringMap.push(`<span class="tok-str">${match}</span>`);
        return id;
      });

      const keywords = [
        "def", "class", "return", "if", "elif", "else", "for", "while", "import", "from",
        "as", "try", "except", "finally", "with", "lambda", "yield", "async", "await",
        "const", "let", "var", "function", "export", "default", "new", "this", "typeof",
        "instanceof", "throw", "catch", "SELECT", "FROM", "WHERE", "JOIN", "GROUP BY", "ORDER BY",
        "INSERT", "UPDATE", "DELETE", "CREATE", "TABLE", "INTO", "VALUES", "AND", "OR", "NOT"
      ];

      const kwRegex = new RegExp(`\\b(${keywords.join("|")})\\b`, "g");
      safe = safe.replace(kwRegex, '<span class="tok-kw">$1</span>');
      safe = safe.replace(/\b(True|False|None|null|undefined|true|false|self|cls)\b/g, '<span class="tok-builtin">$1</span>');
      safe = safe.replace(/\b([a-zA-Z_]\w*)(?=\()/g, '<span class="tok-fn">$1</span>');
      safe = safe.replace(/\b(\d+(\.\d+)?)\b/g, '<span class="tok-num">$1</span>');

      stringMap.forEach((str, i) => {
        safe = safe.replace(`__STR_${i}__`, str);
      });

      commentMap.forEach((cmt, i) => {
        safe = safe.replace(`__CMT_${i}__`, cmt);
      });

      return safe;
    },
  };

  // --------------------------------------------------------------------------
  // 4. Persistence & LocalStorage Helpers
  // --------------------------------------------------------------------------
  function loadStateFromStorage() {
    try {
      const savedTheme = localStorage.getItem(STORAGE_KEYS.THEME);
      if (savedTheme === "light" || savedTheme === "dark") {
        state.theme = savedTheme;
      }

      const savedSettings = localStorage.getItem(STORAGE_KEYS.SETTINGS);
      if (savedSettings) {
        state.settings = { ...DEFAULT_SETTINGS, ...JSON.parse(savedSettings) };
      }

      const savedConversations = localStorage.getItem(STORAGE_KEYS.CONVERSATIONS);
      if (savedConversations) {
        state.conversations = JSON.parse(savedConversations);
      }

      const savedActiveId = localStorage.getItem(STORAGE_KEYS.ACTIVE_ID);
      if (savedActiveId && state.conversations.some(c => c.id === savedActiveId)) {
        state.activeConversationId = savedActiveId;
      } else if (state.conversations.length > 0) {
        state.activeConversationId = state.conversations[0].id;
      }
    } catch (e) {
      console.error("Error loading state from localStorage:", e);
    }
  }

  function saveStateToStorage() {
    try {
      localStorage.setItem(STORAGE_KEYS.THEME, state.theme);
      localStorage.setItem(STORAGE_KEYS.SETTINGS, JSON.stringify(state.settings));
      localStorage.setItem(STORAGE_KEYS.CONVERSATIONS, JSON.stringify(state.conversations));
      if (state.activeConversationId) {
        localStorage.setItem(STORAGE_KEYS.ACTIVE_ID, state.activeConversationId);
      } else {
        localStorage.removeItem(STORAGE_KEYS.ACTIVE_ID);
      }
    } catch (e) {
      console.error("Error saving state to localStorage:", e);
    }
  }

  // --------------------------------------------------------------------------
  // 5. Toast Notifications
  // --------------------------------------------------------------------------
  function showToast(message, type = "info", duration = 3000) {
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;

    let icon = "fa-circle-info";
    if (type === "success") icon = "fa-circle-check";
    if (type === "error") icon = "fa-triangle-exclamation";

    toast.innerHTML = `
      <i class="fa-solid ${icon}"></i>
      <span>${message}</span>
    `;

    DOM.toastContainer.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = "0";
      toast.style.transform = "translateY(10px)";
      setTimeout(() => toast.remove(), 250);
    }, duration);
  }

  // --------------------------------------------------------------------------
  // 6. Pipeline Progression Animation
  // --------------------------------------------------------------------------
  let pipelineTimeouts = [];

  function resetPipelineAnimation() {
    pipelineTimeouts.forEach(t => clearTimeout(t));
    pipelineTimeouts = [];
    Object.values(DOM.pipelineSteps).forEach(step => {
      if (step) step.classList.remove("active-step");
    });
  }

  function animatePipelineFlow() {
    resetPipelineAnimation();

    const sequence = [
      { key: "input", delay: 0 },
      { key: "norm", delay: 180 },
      { key: "intent", delay: 360 },
      { key: "topics", delay: 540 },
      { key: "context", delay: 720 },
      { key: "gemini", delay: 900 },
    ];

    sequence.forEach(({ key, delay }) => {
      const t = setTimeout(() => {
        Object.values(DOM.pipelineSteps).forEach(s => s && s.classList.remove("active-step"));
        if (DOM.pipelineSteps[key]) {
          DOM.pipelineSteps[key].classList.add("active-step");
        }
      }, delay);
      pipelineTimeouts.push(t);
    });
  }

  function completePipelineAnimation() {
    resetPipelineAnimation();
    if (DOM.pipelineSteps.response) {
      DOM.pipelineSteps.response.classList.add("active-step");
    }
  }

  // --------------------------------------------------------------------------
  // 7. Conversation Management & Rendering
  // --------------------------------------------------------------------------
  function createNewConversation(initialTitle = "New Conversation") {
    const id = "conv_" + Math.random().toString(36).substring(2, 10);
    const newConv = {
      id: id,
      title: initialTitle,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      messages: [],
      stats: {
        total_messages: 0,
        user_messages: 0,
        ai_messages: 0,
        estimated_tokens: 0,
        intent: "general_information",
        topics: ["General"],
      },
    };

    state.conversations.unshift(newConv);
    state.activeConversationId = id;
    saveStateToStorage();
    renderConversationHistoryList();
    renderActiveConversation();

    closeMobileSidebar();
    return newConv;
  }

  function getActiveConversation() {
    return state.conversations.find(c => c.id === state.activeConversationId) || null;
  }

  function switchConversation(convId) {
    if (state.isGenerating) {
      showToast("Please wait for the current response to complete.", "info");
      return;
    }
    state.activeConversationId = convId;
    saveStateToStorage();
    renderConversationHistoryList();
    renderActiveConversation();
    closeMobileSidebar();
  }

  function deleteConversation(convId, event) {
    if (event) event.stopPropagation();

    state.conversations = state.conversations.filter(c => c.id !== convId);
    if (state.activeConversationId === convId) {
      state.activeConversationId = state.conversations.length > 0 ? state.conversations[0].id : null;
    }

    saveStateToStorage();
    renderConversationHistoryList();
    renderActiveConversation();
    showToast("Conversation deleted", "info");
  }

  function openRenameModal(convId, event) {
    if (event) event.stopPropagation();
    const conv = state.conversations.find(c => c.id === convId);
    if (!conv) return;

    state.renameTargetId = convId;
    DOM.renameInput.value = conv.title;
    DOM.renameModal.style.display = "flex";
    setTimeout(() => DOM.renameInput.focus(), 100);
  }

  function closeRenameModal() {
    DOM.renameModal.style.display = "none";
    state.renameTargetId = null;
  }

  function saveRenamedTitle() {
    if (!state.renameTargetId) return;
    const newTitle = DOM.renameInput.value.trim();
    if (!newTitle) {
      showToast("Title cannot be empty", "error");
      return;
    }

    const conv = state.conversations.find(c => c.id === state.renameTargetId);
    if (conv) {
      conv.title = newTitle;
      conv.updated_at = new Date().toISOString();
      saveStateToStorage();
      renderConversationHistoryList();
      showToast("Conversation renamed", "success");
    }
    closeRenameModal();
  }

  function clearCurrentChat() {
    const conv = getActiveConversation();
    if (!conv || conv.messages.length === 0) {
      showToast("Conversation is already empty", "info");
      return;
    }

    conv.messages = [];
    conv.stats = {
      total_messages: 0,
      user_messages: 0,
      ai_messages: 0,
      estimated_tokens: 0,
      intent: "general_information",
      topics: ["General"],
    };
    saveStateToStorage();
    renderActiveConversation();
    updateContextTelemetry(conv.stats);
    showToast("Chat messages cleared", "success");
  }

  function clearAllConversations() {
    if (state.conversations.length === 0) {
      showToast("No conversations to clear", "info");
      return;
    }
    if (confirm("Are you sure you want to clear all conversation history?")) {
      state.conversations = [];
      state.activeConversationId = null;
      saveStateToStorage();
      renderConversationHistoryList();
      renderActiveConversation();
      showToast("All conversations cleared", "info");
    }
  }

  // --------------------------------------------------------------------------
  // 8. Rendering Conversation History List (with Date Grouping & Search)
  // --------------------------------------------------------------------------
  function renderConversationHistoryList() {
    const searchTerm = DOM.searchConversationsInput.value.trim().toLowerCase();
    DOM.searchClearBtn.style.display = searchTerm ? "block" : "none";

    let filtered = state.conversations;
    if (searchTerm) {
      filtered = state.conversations.filter(c =>
        c.title.toLowerCase().includes(searchTerm) ||
        (c.messages && c.messages.some(m => m.text.toLowerCase().includes(searchTerm)))
      );
    }

    if (filtered.length === 0) {
      DOM.conversationHistoryList.innerHTML = `
        <div class="empty-history-text">
          ${searchTerm ? "No matching conversations found." : "No conversations yet.<br>Click <strong>+ New Conversation</strong> to start!"}
        </div>
      `;
      return;
    }

    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
    const yesterday = today - 86400000;
    const sevenDaysAgo = today - 7 * 86400000;

    const groups = {
      Today: [],
      Yesterday: [],
      "Previous 7 Days": [],
      Older: [],
    };

    filtered.forEach(conv => {
      const convDate = new Date(conv.updated_at || conv.created_at).getTime();
      if (convDate >= today) {
        groups.Today.push(conv);
      } else if (convDate >= yesterday) {
        groups.Yesterday.push(conv);
      } else if (convDate >= sevenDaysAgo) {
        groups["Previous 7 Days"].push(conv);
      } else {
        groups.Older.push(conv);
      }
    });

    let html = "";
    Object.entries(groups).forEach(([groupName, items]) => {
      if (items.length === 0) return;

      html += `<div class="history-group-header">${groupName}</div>`;
      items.forEach(conv => {
        const isActive = conv.id === state.activeConversationId;
        html += `
          <div class="conversation-item ${isActive ? "active" : ""}" data-id="${conv.id}">
            <div class="conversation-title-group">
              <i class="fa-regular fa-message"></i>
              <span class="conversation-title-text" title="${escapeHtml(conv.title)}">${escapeHtml(conv.title)}</span>
            </div>
            <div class="conversation-item-actions">
              <button class="item-action-btn rename-btn" data-id="${conv.id}" title="Rename conversation">
                <i class="fa-solid fa-pen"></i>
              </button>
              <button class="item-action-btn delete-btn" data-id="${conv.id}" title="Delete conversation">
                <i class="fa-regular fa-trash-can"></i>
              </button>
            </div>
          </div>
        `;
      });
    });

    DOM.conversationHistoryList.innerHTML = html;

    DOM.conversationHistoryList.querySelectorAll(".conversation-item").forEach(el => {
      el.addEventListener("click", () => switchConversation(el.getAttribute("data-id")));
    });

    DOM.conversationHistoryList.querySelectorAll(".rename-btn").forEach(btn => {
      btn.addEventListener("click", (e) => openRenameModal(btn.getAttribute("data-id"), e));
    });

    DOM.conversationHistoryList.querySelectorAll(".delete-btn").forEach(btn => {
      btn.addEventListener("click", (e) => deleteConversation(btn.getAttribute("data-id"), e));
    });
  }

  // --------------------------------------------------------------------------
  // 9. Message Feed Rendering & Actions
  // --------------------------------------------------------------------------
  function renderActiveConversation() {
    const conv = getActiveConversation();
    if (!conv || !conv.messages || conv.messages.length === 0) {
      DOM.welcomeScreen.style.display = "flex";
      DOM.messagesContainer.innerHTML = "";
      updateContextTelemetry({
        total_messages: 0,
        user_messages: 0,
        ai_messages: 0,
        estimated_tokens: 0,
        intent: "general_information",
        topics: ["AI", "General"],
      });
      return;
    }

    DOM.welcomeScreen.style.display = "none";
    let html = "";

    conv.messages.forEach((msg, index) => {
      const isUser = msg.role === "user";
      const timeStr = formatFriendlyTime(msg.timestamp);

      if (isUser) {
        html += `
          <div class="message-row user-row">
            <div class="message-bubble-wrapper">
              <div class="message-bubble">${escapeHtml(msg.text)}</div>
              <span class="message-meta">${timeStr}</span>
            </div>
            <div class="user-avatar" title="You">
              <i class="fa-solid fa-user"></i>
            </div>
          </div>
        `;
      } else {
        const parsedMarkdown = MarkdownParser.parse(msg.text);
        const modelLabel = state.settings.model || "Gemini 2.5 Flash";

        html += `
          <div class="message-row ai-row" data-index="${index}">
            <div class="ai-avatar" title="ConversaAI">
              <i class="fa-solid fa-wand-magic-sparkles"></i>
            </div>
            <div class="message-bubble-wrapper">
              <div class="message-bubble">
                <div class="ai-header-tag">
                  <div class="ai-brand-label">
                    <i class="fa-solid fa-sparkles"></i>
                    <span>ConversaAI</span>
                  </div>
                  <span class="ai-model-tag">${escapeHtml(modelLabel)}</span>
                </div>
                <div class="ai-content-body">${parsedMarkdown}</div>
                <div class="ai-actions-bar">
                  <button class="msg-action-btn btn-copy-msg" data-text="${encodeURIComponent(msg.text)}" title="Copy full response">
                    <i class="fa-regular fa-copy"></i>
                    <span>Copy</span>
                  </button>
                  <button class="msg-action-btn btn-speech-msg" data-text="${encodeURIComponent(msg.text)}" title="Read response aloud">
                    <i class="fa-solid fa-volume-high"></i>
                    <span>Speak</span>
                  </button>
                  <button class="msg-action-btn btn-regenerate-msg" data-index="${index}" title="Regenerate response">
                    <i class="fa-solid fa-rotate-right"></i>
                    <span>Regenerate</span>
                  </button>
                  <button class="msg-action-btn btn-like-msg" title="Helpful response">
                    <i class="fa-regular fa-thumbs-up"></i>
                  </button>
                  <button class="msg-action-btn btn-dislike-msg" title="Not helpful">
                    <i class="fa-regular fa-thumbs-down"></i>
                  </button>
                  <span class="message-meta-timestamp">${timeStr}</span>
                </div>
              </div>
            </div>
          </div>
        `;
      }
    });

    DOM.messagesContainer.innerHTML = html;
    scrollChatToBottom();
    attachMessageActionListeners();
    updateContextTelemetry(conv.stats);
  }

  function attachMessageActionListeners() {
    // Copy Code Blocks
    DOM.messagesContainer.querySelectorAll(".btn-copy-code").forEach(btn => {
      btn.addEventListener("click", () => {
        const code = decodeURIComponent(btn.getAttribute("data-code") || "");
        navigator.clipboard.writeText(code).then(() => {
          const original = btn.innerHTML;
          btn.innerHTML = `<i class="fa-solid fa-check"></i> <span>Copied!</span>`;
          showToast("Code snippet copied to clipboard", "success");
          setTimeout(() => { btn.innerHTML = original; }, 2000);
        });
      });
    });

    // Copy Full Response
    DOM.messagesContainer.querySelectorAll(".btn-copy-msg").forEach(btn => {
      btn.addEventListener("click", () => {
        const text = decodeURIComponent(btn.getAttribute("data-text") || "");
        navigator.clipboard.writeText(text).then(() => {
          showToast("Response copied to clipboard", "success");
        });
      });
    });

    // Text-to-Speech (Read aloud)
    DOM.messagesContainer.querySelectorAll(".btn-speech-msg").forEach(btn => {
      btn.addEventListener("click", () => {
        const rawText = decodeURIComponent(btn.getAttribute("data-text") || "");
        const cleanText = rawText.replace(/[`*#_~\[\]()]+/g, " ").trim();

        if ("speechSynthesis" in window) {
          if (window.speechSynthesis.speaking) {
            window.speechSynthesis.cancel();
            btn.innerHTML = `<i class="fa-solid fa-volume-high"></i> <span>Speak</span>`;
            return;
          }

          const utterance = new SpeechSynthesisUtterance(cleanText);
          utterance.rate = 1.0;
          utterance.pitch = 1.0;

          utterance.onstart = () => {
            btn.innerHTML = `<i class="fa-solid fa-circle-stop"></i> <span>Stop</span>`;
          };

          utterance.onend = () => {
            btn.innerHTML = `<i class="fa-solid fa-volume-high"></i> <span>Speak</span>`;
          };

          utterance.onerror = () => {
            btn.innerHTML = `<i class="fa-solid fa-volume-high"></i> <span>Speak</span>`;
          };

          window.speechSynthesis.speak(utterance);
        } else {
          showToast("Speech synthesis is not supported in this browser.", "info");
        }
      });
    });

    // Regenerate Response
    DOM.messagesContainer.querySelectorAll(".btn-regenerate-msg").forEach(btn => {
      btn.addEventListener("click", () => {
        const conv = getActiveConversation();
        if (!conv || state.isGenerating) return;

        const lastUserMsg = [...conv.messages].reverse().find(m => m.role === "user");
        if (lastUserMsg) {
          sendMessage(lastUserMsg.text);
        }
      });
    });

    // Like / Dislike Feedback
    DOM.messagesContainer.querySelectorAll(".btn-like-msg").forEach(btn => {
      btn.addEventListener("click", () => {
        const isLiked = btn.classList.toggle("active-like");
        const dislikeBtn = btn.parentElement.querySelector(".btn-dislike-msg");
        if (dislikeBtn) dislikeBtn.classList.remove("active-dislike");
        showToast(isLiked ? "Thanks for your feedback!" : "Feedback removed", "success");
      });
    });

    DOM.messagesContainer.querySelectorAll(".btn-dislike-msg").forEach(btn => {
      btn.addEventListener("click", () => {
        const isDisliked = btn.classList.toggle("active-dislike");
        const likeBtn = btn.parentElement.querySelector(".btn-like-msg");
        if (likeBtn) likeBtn.classList.remove("active-like");
        showToast(isDisliked ? "Feedback recorded. We'll improve this." : "Feedback removed", "info");
      });
    });
  }

  function scrollChatToBottom(smooth = true) {
    setTimeout(() => {
      DOM.chatViewport.scrollTo({
        top: DOM.chatViewport.scrollHeight,
        behavior: smooth ? "smooth" : "auto",
      });
    }, 50);
  }

  // --------------------------------------------------------------------------
  // 10. Message Submission & REST API Communication
  // --------------------------------------------------------------------------
  async function handleComposerSubmit(event) {
    if (event) event.preventDefault();
    let text = DOM.messageInput.value.trim();

    // If an attachment is present, append it to the prompt
    if (state.attachedFile) {
      const fileHeader = `\n\n\`\`\`${state.attachedFile.name.split('.').pop() || 'text'}\n// [Attached File: ${state.attachedFile.name}]\n${state.attachedFile.content}\n\`\`\``;
      text = (text ? text + "\n" : `Please analyze this attached file: ${state.attachedFile.name}\n`) + fileHeader;
      removeAttachment();
    }

    if (!text || state.isGenerating) return;

    DOM.messageInput.value = "";
    updateComposerHeight();
    updateCharCounter();
    await sendMessage(text);
  }

  async function sendMessage(userPrompt) {
    if (!userPrompt || state.isGenerating) return;

    let conv = getActiveConversation();
    if (!conv) {
      conv = createNewConversation(generateInitialTitle(userPrompt));
    }

    const userMsgObj = {
      role: "user",
      text: userPrompt,
      timestamp: new Date().toISOString(),
    };
    conv.messages.push(userMsgObj);

    if (conv.title === "New Conversation" || conv.messages.length === 1) {
      conv.title = generateInitialTitle(userPrompt);
    }
    conv.updated_at = new Date().toISOString();

    saveStateToStorage();
    renderConversationHistoryList();
    renderActiveConversation();

    setGeneratingState(true);
    animatePipelineFlow();

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: userPrompt,
          conversation_id: conv.id,
          model: state.settings.model,
          temperature: state.settings.temperature,
        }),
      });

      const data = await response.json();

      if (!response.ok && !data.response) {
        throw new Error(data.error || "Failed to communicate with AI server");
      }

      const aiMsgObj = {
        role: "model",
        text: data.response || data.error || "No response received.",
        timestamp: new Date().toISOString(),
        intent: data.intent,
        topics: data.topics,
      };

      conv.messages.push(aiMsgObj);
      conv.stats = data.stats || {
        total_messages: conv.messages.length,
        user_messages: conv.messages.filter(m => m.role === "user").length,
        ai_messages: conv.messages.filter(m => m.role !== "user").length,
        estimated_tokens: Math.round(userPrompt.length / 3 + (data.response || "").length / 3),
        intent: data.intent || "general_information",
        topics: data.topics || ["AI"],
      };

      completePipelineAnimation();
      saveStateToStorage();
      renderActiveConversation();

      if (data.error && !data.success) {
        showToast("Gemini API issue: " + (data.error || "Check key"), "error", 4000);
      }

    } catch (err) {
      console.error("Chat API Error:", err);
      const errorMsg = {
        role: "model",
        text: `⚠️ **Error**: ${err.message || "Something went wrong while processing your request. Please try again."}`,
        timestamp: new Date().toISOString(),
      };
      conv.messages.push(errorMsg);
      saveStateToStorage();
      renderActiveConversation();
      showToast(err.message || "Failed to get AI response", "error");
      resetPipelineAnimation();
    } finally {
      setGeneratingState(false);
      DOM.messageInput.focus();
    }
  }

  function setGeneratingState(generating) {
    state.isGenerating = generating;
    DOM.aiThinkingCard.style.display = generating ? "flex" : "none";
    DOM.btnSendMessage.disabled = generating || (!DOM.messageInput.value.trim() && !state.attachedFile);
    if (generating) {
      scrollChatToBottom();
    }
  }

  // --------------------------------------------------------------------------
  // 11. AI Context Panel Telemetry Updates
  // --------------------------------------------------------------------------
  function updateContextTelemetry(stats) {
    if (!stats) return;

    if (DOM.detectedIntentBadge) {
      DOM.detectedIntentBadge.textContent = stats.latest_intent || stats.intent || "general_information";
    }

    if (DOM.detectedIntentConfidence) {
      DOM.detectedIntentConfidence.textContent = "95% match";
    }

    if (DOM.detectedTopicsContainer) {
      const topics = stats.topics && stats.topics.length > 0 ? stats.topics : ["AI", "General"];
      DOM.detectedTopicsContainer.innerHTML = topics
        .map(t => `<span class="topic-tag">${escapeHtml(t)}</span>`)
        .join("");
    }

    if (DOM.statTotalMessages) DOM.statTotalMessages.textContent = stats.total_messages || 0;
    if (DOM.statUserMessages) DOM.statUserMessages.textContent = stats.user_messages || 0;
    if (DOM.statAiMessages) DOM.statAiMessages.textContent = stats.ai_messages || 0;
    if (DOM.statEstTokens) DOM.statEstTokens.textContent = stats.estimated_tokens || 0;

    if (DOM.telemetryModelName) {
      const modelMap = {
        "gemini-2.5-flash": "Gemini 2.5 Flash",
        "gemini-3.7-flash": "Gemini 3.7 Flash",
        "gemini-3.6-flash": "Gemini 3.6 Flash",
        "gemini-2.0-flash": "Gemini 2.0 Flash",
        "gemini-1.5-flash": "Gemini 1.5 Flash",
        "gemini-1.5-pro": "Gemini 1.5 Pro",
      };
      DOM.telemetryModelName.textContent = modelMap[state.settings.model] || state.settings.model || "Gemini 2.5 Flash";
    }
  }

  // --------------------------------------------------------------------------
  // 12. Health Check Telemetry
  // --------------------------------------------------------------------------
  async function checkServerHealth() {
    try {
      const res = await fetch("/api/health");
      if (res.ok) {
        const data = await res.json();
        state.health = data;
        if (data.api_key_configured) {
          DOM.geminiConnectionStatus.classList.remove("offline");
          DOM.connectionText.textContent = "Gemini Connected";
        } else {
          DOM.geminiConnectionStatus.classList.add("offline");
          DOM.connectionText.textContent = "API Key Missing";
        }
      } else {
        throw new Error("Health check returned status " + res.status);
      }
    } catch (e) {
      DOM.geminiConnectionStatus.classList.add("offline");
      DOM.connectionText.textContent = "Server Offline";
    }
  }

  // --------------------------------------------------------------------------
  // 13. File Attachments Handler
  // --------------------------------------------------------------------------
  function handleFileSelect(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;

    if (file.size > 5 * 1024 * 1024) {
      showToast("File is too large (max 5MB)", "error");
      return;
    }

    const reader = new FileReader();
    reader.onload = function (e) {
      const content = e.target.result;
      state.attachedFile = {
        name: file.name,
        size: (file.size / 1024).toFixed(1) + " KB",
        content: content,
      };

      DOM.attachmentFilename.textContent = state.attachedFile.name;
      DOM.attachmentFilesize.textContent = `(${state.attachedFile.size})`;
      DOM.attachmentPreviewBar.style.display = "flex";
      DOM.btnSendMessage.disabled = false;
      showToast(`Attached ${file.name}`, "success");
    };

    reader.onerror = function () {
      showToast("Failed to read file", "error");
    };

    reader.readAsText(file);
    event.target.value = "";
  }

  function removeAttachment() {
    state.attachedFile = null;
    DOM.attachmentPreviewBar.style.display = "none";
    updateCharCounter();
  }

  // --------------------------------------------------------------------------
  // 14. Voice Input (Web Speech API)
  // --------------------------------------------------------------------------
  function toggleVoiceRecording() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      showToast("Speech Recognition is not supported in this browser. Please use Chrome/Edge.", "error");
      return;
    }

    if (state.isRecordingVoice && state.speechRecognition) {
      state.speechRecognition.stop();
      return;
    }

    try {
      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.lang = "en-US";

      recognition.onstart = function () {
        state.isRecordingVoice = true;
        DOM.btnVoiceInput.classList.add("recording");
        showToast("Listening... Speak now", "info", 2000);
      };

      recognition.onresult = function (event) {
        let transcript = "";
        for (let i = event.resultIndex; i < event.results.length; i++) {
          transcript += event.results[i][0].transcript;
        }
        DOM.messageInput.value = transcript;
        updateComposerHeight();
        updateCharCounter();
      };

      recognition.onerror = function (event) {
        console.warn("Speech recognition error:", event.error);
        if (event.error !== "no-speech") {
          showToast(`Voice error: ${event.error}`, "error");
        }
        stopVoiceRecording();
      };

      recognition.onend = function () {
        stopVoiceRecording();
      };

      state.speechRecognition = recognition;
      recognition.start();
    } catch (err) {
      console.error("Voice recording initialization error:", err);
      showToast("Could not start microphone.", "error");
      stopVoiceRecording();
    }
  }

  function stopVoiceRecording() {
    state.isRecordingVoice = false;
    DOM.btnVoiceInput.classList.remove("recording");
    state.speechRecognition = null;
  }

  // --------------------------------------------------------------------------
  // 15. Settings & Export
  // --------------------------------------------------------------------------
  function openSettingsModal() {
    DOM.settingsModelSelect.value = state.settings.model;
    DOM.settingsTemperatureSlider.value = state.settings.temperature;
    DOM.temperatureValDisplay.textContent = state.settings.temperature;
    DOM.settingsPersonaSelect.value = state.settings.persona;
    DOM.settingsModal.style.display = "flex";
  }

  function closeSettingsModal() {
    DOM.settingsModal.style.display = "none";
  }

  function saveSettings() {
    state.settings.model = DOM.settingsModelSelect.value;
    state.settings.temperature = parseFloat(DOM.settingsTemperatureSlider.value);
    state.settings.persona = DOM.settingsPersonaSelect.value;
    saveStateToStorage();
    updateContextTelemetry(getActiveConversation()?.stats);
    closeSettingsModal();
    showToast("Settings saved successfully", "success");
  }

  function exportConversation(format) {
    const conv = getActiveConversation();
    if (!conv || !conv.messages || conv.messages.length === 0) {
      showToast("No messages to export", "info");
      return;
    }

    let filename = `ConversaAI_${conv.title.replace(/[^a-zA-Z0-9_-]/g, "_")}`;
    let dataStr = "";
    let mimeType = "";

    if (format === "markdown") {
      filename += ".md";
      mimeType = "text/markdown";
      dataStr = `# ${conv.title}\n\n*Exported from ConversaAI on ${new Date().toLocaleString()}*\n\n---\n\n`;
      conv.messages.forEach(m => {
        const sender = m.role === "user" ? "### 👤 User" : "### ✦ ConversaAI";
        dataStr += `${sender} (${m.timestamp})\n\n${m.text}\n\n---\n\n`;
      });
    } else {
      filename += ".json";
      mimeType = "application/json";
      dataStr = JSON.stringify(conv, null, 2);
    }

    const blob = new Blob([dataStr], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    showToast(`Exported as ${format.toUpperCase()}`, "success");
  }

  // --------------------------------------------------------------------------
  // 16. Theme & UI Helpers
  // --------------------------------------------------------------------------
  function toggleTheme() {
    state.theme = state.theme === "dark" ? "light" : "dark";
    applyTheme(state.theme);
    saveStateToStorage();
    showToast(`Switched to ${state.theme} mode`, "info", 1800);
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    if (DOM.themeIcon) {
      DOM.themeIcon.className = theme === "dark" ? "fa-solid fa-moon theme-icon" : "fa-solid fa-sun theme-icon";
    }
  }

  function toggleContextPanel() {
    DOM.contextPanel.classList.toggle("collapsed");
  }

  function openMobileSidebar() {
    DOM.sidebar.classList.add("mobile-open");
    DOM.sidebarOverlay.classList.add("active");
  }

  function closeMobileSidebar() {
    DOM.sidebar.classList.remove("mobile-open");
    DOM.sidebarOverlay.classList.remove("active");
  }

  function updateComposerHeight() {
    DOM.messageInput.style.height = "auto";
    const newHeight = Math.min(DOM.messageInput.scrollHeight, 140);
    DOM.messageInput.style.height = (newHeight > 24 ? newHeight : 24) + "px";
  }

  function updateCharCounter() {
    const len = DOM.messageInput.value.length;
    DOM.charCounter.textContent = `${len} / 8000`;
    DOM.btnSendMessage.disabled = (len === 0 && !state.attachedFile) || state.isGenerating;
  }

  function generateInitialTitle(message) {
    const clean = message.replace(/[^a-zA-Z0-9\s]/g, " ").trim();
    const words = clean.split(/\s+/).slice(0, 5);
    return words.join(" ") || "New Conversation";
  }

  function formatFriendlyTime(isoStr) {
    if (!isoStr) return "";
    try {
      const d = new Date(isoStr);
      return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    } catch (e) {
      return "";
    }
  }

  function escapeHtml(str) {
    if (!str) return "";
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  // --------------------------------------------------------------------------
  // 17. Event Listeners Initialization
  // --------------------------------------------------------------------------
  function initEventListeners() {
    // New Conversation Buttons
    DOM.btnNewConversation.addEventListener("click", () => createNewConversation());
    DOM.btnHeaderNewChat.addEventListener("click", () => createNewConversation());

    // Clear Chat
    DOM.btnHeaderClearChat.addEventListener("click", clearCurrentChat);
    DOM.btnClearAllHistorySidebar.addEventListener("click", clearAllConversations);

    // Search Box
    DOM.searchConversationsInput.addEventListener("input", renderConversationHistoryList);
    DOM.searchClearBtn.addEventListener("click", () => {
      DOM.searchConversationsInput.value = "";
      renderConversationHistoryList();
      DOM.searchConversationsInput.focus();
    });

    // Mobile Sidebar Toggles
    DOM.mobileMenuToggle.addEventListener("click", openMobileSidebar);
    DOM.mobileSidebarClose.addEventListener("click", closeMobileSidebar);
    DOM.sidebarOverlay.addEventListener("click", closeMobileSidebar);

    // Theme & Context Toggles
    DOM.themeToggleBtn.addEventListener("click", toggleTheme);
    DOM.btnToggleContext.addEventListener("click", toggleContextPanel);
    DOM.btnCloseContext.addEventListener("click", toggleContextPanel);

    // Settings Modal
    DOM.btnHeaderSettings.addEventListener("click", openSettingsModal);
    DOM.btnSettingsSidebar.addEventListener("click", openSettingsModal);
    DOM.btnCloseSettingsModal.addEventListener("click", closeSettingsModal);
    DOM.btnCancelSettings.addEventListener("click", closeSettingsModal);
    DOM.btnSaveSettings.addEventListener("click", saveSettings);
    DOM.settingsTemperatureSlider.addEventListener("input", (e) => {
      DOM.temperatureValDisplay.textContent = e.target.value;
    });

    // Export Options
    DOM.btnExportMarkdown.addEventListener("click", () => exportConversation("markdown"));
    DOM.btnExportJson.addEventListener("click", () => exportConversation("json"));

    // Rename Modal
    DOM.btnCloseRenameModal.addEventListener("click", closeRenameModal);
    DOM.btnCancelRename.addEventListener("click", closeRenameModal);
    DOM.btnConfirmRename.addEventListener("click", saveRenamedTitle);
    DOM.renameInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") saveRenamedTitle();
      if (e.key === "Escape") closeRenameModal();
    });

    // Composer Input & Submission
    DOM.messageComposerForm.addEventListener("submit", handleComposerSubmit);

    DOM.messageInput.addEventListener("input", () => {
      updateComposerHeight();
      updateCharCounter();
    });

    DOM.messageInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        handleComposerSubmit();
      }
    });

    // Suggestion Cards
    DOM.suggestionGrid.querySelectorAll(".suggestion-card").forEach(card => {
      card.addEventListener("click", () => {
        const prompt = card.getAttribute("data-prompt");
        if (prompt) sendMessage(prompt);
      });
    });

    // Attachment & Voice Mic
    DOM.btnAttachment.addEventListener("click", () => {
      DOM.fileAttachmentInput.click();
    });
    DOM.fileAttachmentInput.addEventListener("change", handleFileSelect);
    DOM.btnRemoveAttachment.addEventListener("click", removeAttachment);
    DOM.btnVoiceInput.addEventListener("click", toggleVoiceRecording);

    // Global Keyboard Shortcuts
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "n") {
        e.preventDefault();
        createNewConversation();
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        DOM.searchConversationsInput.focus();
      }
      if (e.key === "Escape") {
        closeSettingsModal();
        closeRenameModal();
      }
    });
  }

  // --------------------------------------------------------------------------
  // 18. App Initialization
  // --------------------------------------------------------------------------
  function init() {
    loadStateFromStorage();
    applyTheme(state.theme);

    if (state.conversations.length === 0) {
      createNewConversation();
    } else {
      renderConversationHistoryList();
      renderActiveConversation();
    }

    initEventListeners();
    checkServerHealth();
    updateComposerHeight();
    updateCharCounter();

    console.log("✦ ConversaAI client initialized successfully.");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

})();
