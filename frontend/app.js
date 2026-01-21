/* =========================
   CONFIG
========================= */
const API_BASE = "http://127.0.0.1:8000";

/* =========================
   STATE
========================= */
let AUTH_TOKEN = localStorage.getItem("AUTH_TOKEN") || "";
let selectedFiles = [];
let isChatBusy = false;

/* =========================
   DOM HELPERS
========================= */
const $ = (id) => document.getElementById(id);

function safeOn(id, event, handler) {
  const el = $(id);
  if (!el) {
    console.warn(`[bind skipped] Missing element #${id}`);
    return;
  }
  el.addEventListener(event, handler);
}

function authHeaders(extra = {}) {
  const h = { ...extra };
  if (AUTH_TOKEN) h["Authorization"] = `Bearer ${AUTH_TOKEN}`;
  return h;
}

function setToken(t) {
  AUTH_TOKEN = t || "";
  if (AUTH_TOKEN) localStorage.setItem("AUTH_TOKEN", AUTH_TOKEN);
  else localStorage.removeItem("AUTH_TOKEN");
  updateAdminUI();
}

function showMsg(id, text, type = "info") {
  const el = $(id);
  if (!el) return;
  el.className = `message ${type}`;
  el.textContent = text;
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

/* =========================
   ADMIN UI
========================= */
function updateAdminUI() {
  const pill = $("authPill");
  const label = $("authLabel");
  if (!pill || !label) return;

  if (AUTH_TOKEN) {
    pill.classList.add("ok");
    label.textContent = "Logged in";
    $("loginBtn") && ($("loginBtn").style.display = "none");
    $("logoutBtn") && ($("logoutBtn").style.display = "block");
    $("resetBtn") && ($("resetBtn").disabled = false);
    $("adminFab") && ($("adminFab").textContent = "Admin ✓");
  } else {
    pill.classList.remove("ok");
    label.textContent = "Not logged in";
    $("loginBtn") && ($("loginBtn").style.display = "block");
    $("logoutBtn") && ($("logoutBtn").style.display = "none");
    $("resetBtn") && ($("resetBtn").disabled = true);
    $("adminFab") && ($("adminFab").textContent = "Admin");
    $("adminPanel") && ($("adminPanel").style.display = "none");
  }
}

function openLoginModal() {
  $("loginUser") && ($("loginUser").value = "");
  $("loginPass") && ($("loginPass").value = "");
  $("loginMessage") && ($("loginMessage").innerHTML = "");

  const modal = $("loginModal");
  if (modal) modal.classList.add("show"); // ✅ fixed: use .show class

  setTimeout(() => $("loginUser")?.focus(), 50);
}

function closeLoginModal() {
  const modal = $("loginModal");
  if (modal) modal.classList.remove("show"); // ✅ fixed
}

async function doLogin() {
  const username = $("loginUser")?.value?.trim() || "";
  const password = $("loginPass")?.value || "";

  if (!username || !password) {
    showMsg("loginMessage", "Enter username & password", "error");
    return;
  }

  const btn = $("loginSubmitBtn");
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Logging in...";
  }

  try {
    const r = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });

    // show backend detail
    if (!r.ok) {
      let detail = `Login failed (${r.status})`;
      try {
        const err = await r.json();
        if (err?.detail) detail = err.detail;
      } catch (_) {}
      throw new Error(detail);
    }

    const data = await r.json();
    if (!data?.access_token) throw new Error("No token returned from server");

    setToken(data.access_token);
    showMsg("adminMessage", "✅ Logged in", "success");
    closeLoginModal();
    $("adminPanel") && ($("adminPanel").style.display = "block");
  } catch (e) {
    showMsg("loginMessage", `❌ ${e.message}`, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "Login";
    }
  }
}

function logoutAdmin() {
  setToken("");
  showMsg("adminMessage", "Logged out", "info");
}

function openAdmin() {
  if (AUTH_TOKEN) $("adminPanel") && ($("adminPanel").style.display = "block");
  else openLoginModal();
}

function closeAdminPanel() {
  $("adminPanel") && ($("adminPanel").style.display = "none");
}

/* =========================
   ADMIN ACTIONS
========================= */
async function resetDB() {
  try {
    const r = await fetch(`${API_BASE}/admin/reset`, {
      method: "POST",
      headers: authHeaders(),
    });

    if (!r.ok) {
      let detail = "Reset failed (login required)";
      try {
        const err = await r.json();
        if (err?.detail) detail = err.detail;
      } catch (_) {}
      throw new Error(detail);
    }

    const data = await r.json();
    showMsg("adminMessage", `✅ ${data.message || "KB reset"}`, "success");
  } catch (e) {
    showMsg("adminMessage", `❌ ${e.message}`, "error");
  }
}

async function loadAdminStats() {
  const box = $("adminStats");
  if (!box) return;
  box.innerHTML = "Loading...";

  try {
    const r = await fetch(`${API_BASE}/admin/stats`, { headers: authHeaders() });
    if (!r.ok) throw new Error("Failed");
    const s = await r.json();
    box.innerHTML = `
      <div><b>Meta rows:</b> ${s.meta_rows}</div>
      <div><b>FAISS size:</b> ${(s.faiss_index_bytes / 1024).toFixed(1)} KB</div>
      <div><b>Meta size:</b> ${(s.meta_bytes / 1024).toFixed(1)} KB</div>
    `;
  } catch {
    box.innerHTML = "❌ Failed (login required)";
  }
}

async function loadEvalHistory() {
  const box = $("adminEval");
  if (!box) return;
  box.innerHTML = "Loading...";

  try {
    const r = await fetch(`${API_BASE}/admin/eval/history?limit=30`, {
      headers: authHeaders(),
    });
    if (!r.ok) throw new Error("Failed");
    const rows = await r.json();

    if (!rows.length) {
      box.innerHTML = "No eval history yet.";
      return;
    }

    box.innerHTML = rows.reverse().map(x => `
      <div style="background:#f6f6f6;padding:8px;border-radius:8px;margin:6px 0;">
        <div><b>${escapeHtml(x.timestamp || "")}</b></div>
        <div>pass_rate: <b>${x.pass_rate}%</b> | avg_latency: ${x.avg_latency_s}s</div>
        <div>avg_citations: ${x.avg_citations}</div>
      </div>
    `).join("");
  } catch {
    box.innerHTML = "❌ Failed (login required)";
  }
}

async function downloadEvalReport() {
  try {
    const r = await fetch(`${API_BASE}/admin/eval/report`, { headers: authHeaders() });
    if (!r.ok) throw new Error("No report");
    const blob = await r.blob();
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "report.json";
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  } catch {
    alert("Eval report not found. Run eval first.");
  }
}

/* =========================
   UPLOAD
========================= */
function renderFiles() {
  const list = $("fileList");
  if (!list) return;

  list.innerHTML = "";
  selectedFiles.forEach((f, i) => {
    const div = document.createElement("div");
    div.className = "file-item";
    div.innerHTML = `<span>${escapeHtml(f.name)}</span><button type="button" data-remove="${i}">Remove</button>`;
    list.appendChild(div);
  });

  list.querySelectorAll("button[data-remove]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const i = Number(btn.getAttribute("data-remove"));
      selectedFiles.splice(i, 1);
      renderFiles();
    });
  });
}

async function uploadFiles() {
  if (!selectedFiles.length) {
    showMsg("uploadMessage", "Please select a file", "error");
    return;
  }

  const btn = $("uploadBtn");
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Uploading...";
  }

  try {
    for (const file of selectedFiles) {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("doc_id", $("docId")?.value || file.name);
      fd.append("source", $("source")?.value || file.name);

      const r = await fetch(`${API_BASE}/ingest/upload`, { method: "POST", body: fd });
      if (!r.ok) throw new Error("Upload failed");

      const data = await r.json();
      showMsg("uploadMessage", `✅ ${file.name}: ${data.chunks_added} chunks added`, "success");
    }

    selectedFiles = [];
    renderFiles();
  } catch (e) {
    showMsg("uploadMessage", `❌ ${e.message}`, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "Upload";
    }
  }
}

/* =========================
   CHAT (with thinking UI)
========================= */
function setChatBusy(busy) {
  isChatBusy = busy;
  const sendBtn = $("sendBtn");
  const input = $("queryInput");
  if (sendBtn) sendBtn.disabled = busy;
  if (input) input.disabled = busy;
}

function addThinkingBubble(chat) {
  const div = document.createElement("div");
  div.className = "message-item bot thinking";
  div.id = "thinkingBubble";
  div.innerHTML = `Thinking <span class="dots"><span></span><span></span><span></span></span>`;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
  return div;
}

async function sendMessage() {
  if (isChatBusy) return;

  const input = $("queryInput");
  const chat = $("chatMessages");
  if (!input || !chat) return;

  const q = input.value.trim();
  if (!q) return;

  // user message
  chat.innerHTML += `<div class="message-item user">${escapeHtml(q)}</div>`;
  input.value = "";
  chat.scrollTop = chat.scrollHeight;

  // thinking UI
  setChatBusy(true);
  const thinking = addThinkingBubble(chat);

  try {
    const r = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: q }),
    });

    if (!r.ok) {
      let detail = `Chat failed (${r.status})`;
      try {
        const err = await r.json();
        if (err?.detail) detail = err.detail;
      } catch (_) {}
      throw new Error(detail);
    }

    const data = await r.json();
    thinking.remove();
    chat.innerHTML += `<div class="message-item bot">${escapeHtml(data.answer || "")}</div>`;
    chat.scrollTop = chat.scrollHeight;
  } catch (e) {
    thinking.remove();
    chat.innerHTML += `<div class="message-item bot">❌ ${escapeHtml(e.message)}</div>`;
    chat.scrollTop = chat.scrollHeight;
  } finally {
    setChatBusy(false);
    $("queryInput")?.focus();
  }
}

/* =========================
   INIT
========================= */
window.addEventListener("DOMContentLoaded", () => {
  console.log("[app.js] loaded ✅");

  // browse
  safeOn("browseBtn", "click", () => $("fileInput")?.click());

  // file input
  safeOn("fileInput", "change", (e) => {
    selectedFiles.push(...(e.target.files || []));
    renderFiles();
  });

  // drag drop
  const zone = $("uploadZone");
  if (zone) {
    zone.addEventListener("dragover", (e) => { e.preventDefault(); zone.classList.add("dragover"); });
    zone.addEventListener("dragleave", () => zone.classList.remove("dragover"));
    zone.addEventListener("drop", (e) => {
      e.preventDefault();
      zone.classList.remove("dragover");
      selectedFiles.push(...(e.dataTransfer.files || []));
      renderFiles();
    });
  }

  // upload
  safeOn("uploadBtn", "click", uploadFiles);

  // chat
  safeOn("sendBtn", "click", sendMessage);
  safeOn("queryInput", "keydown", (e) => { if (e.key === "Enter") sendMessage(); });

  // admin left
  safeOn("loginBtn", "click", openLoginModal);
  safeOn("logoutBtn", "click", logoutAdmin);
  safeOn("resetBtn", "click", resetDB);

  // modal buttons
  safeOn("loginSubmitBtn", "click", doLogin);
  safeOn("loginCancelBtn", "click", closeLoginModal);

  // click outside modal to close
  safeOn("loginModal", "click", (e) => {
    if (e.target && e.target.id === "loginModal") closeLoginModal();
  });

  // allow Enter on password field
  safeOn("loginPass", "keydown", (e) => {
    if (e.key === "Enter") doLogin();
  });

  // floating admin + close
  safeOn("adminFab", "click", openAdmin);
  safeOn("adminCloseBtn", "click", closeAdminPanel);

  // panel actions
  safeOn("panelResetBtn", "click", resetDB);
  safeOn("panelStatsBtn", "click", loadAdminStats);
  safeOn("panelEvalBtn", "click", loadEvalHistory);
  safeOn("panelReportBtn", "click", downloadEvalReport);
  safeOn("panelLogoutBtn", "click", () => { logoutAdmin(); closeAdminPanel(); });

  updateAdminUI();
});
