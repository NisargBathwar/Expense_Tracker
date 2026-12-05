const API = "/api";
const TOKEN_KEY = "ledger_access_token";
const EMAIL_KEY = "ledger_account_email";
const $ = (selector) => document.querySelector(selector);
const state = { expenses: [], mode: "login", filterMonth: false, toastTimer: null };

const iconFor = (category = "") => {
  const key = category.toLowerCase();
  if (key.includes("food") || key.includes("dining")) return "✳";
  if (key.includes("transport")) return "↗";
  if (key.includes("shop")) return "◈";
  if (key.includes("bill")) return "⌂";
  if (key.includes("entertain")) return "▷";
  if (key.includes("health")) return "+";
  if (key.includes("travel")) return "⌁";
  if (key.includes("education")) return "▤";
  return "◌";
};

function escapeHTML(value = "") {
  return String(value).replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
}

function money(value) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2 }).format(Number(value) || 0);
}

function localDate(date = new Date()) {
  const offset = date.getTimezoneOffset() * 60000;
  return new Date(date.getTime() - offset).toISOString().slice(0, 10);
}

function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.add("visible");
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => toast.classList.remove("visible"), 2800);
}

function openModal(id) {
  const modal = document.getElementById(id);
  modal.classList.add("open");
  modal.setAttribute("aria-hidden", "false");
  const input = modal.querySelector("input:not([type=hidden])");
  if (input) setTimeout(() => input.focus(), 80);
}

function closeModal(id) {
  const modal = document.getElementById(id);
  modal.classList.remove("open");
  modal.setAttribute("aria-hidden", "true");
}

async function api(path, options = {}) {
  const headers = new Headers(options.headers || {});
  const token = sessionStorage.getItem(TOKEN_KEY);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (options.body && !(options.body instanceof URLSearchParams)) headers.set("Content-Type", "application/json");
  const response = await fetch(`${API}${path}`, { ...options, headers });
  if (response.status === 401) {
    signOut(false);
    openModal("auth-modal");
    throw new Error("Please sign in to continue.");
  }
  const text = await response.text();
  let data;
  try { data = text ? JSON.parse(text) : null; } catch { data = text; }
  if (!response.ok) throw new Error(data?.detail || data?.message || `Request failed (${response.status})`);
  return data;
}

function updateProfile() {
  const email = sessionStorage.getItem(EMAIL_KEY) || "Guest";
  $("#profile-email").textContent = email;
  $("#chip-email").textContent = email;
  $("#avatar").textContent = email === "Guest" ? "L" : email.slice(0, 1).toUpperCase();
  $("#signout-button").style.visibility = sessionStorage.getItem(TOKEN_KEY) ? "visible" : "hidden";
  $("#user-chip").title = email === "Guest" ? "Sign in to view your account" : email;
}

function signOut(showMessage = true) {
  sessionStorage.removeItem(TOKEN_KEY);
  sessionStorage.removeItem(EMAIL_KEY);
  state.expenses = [];
  renderExpenses();
  renderSummary(null);
  updateProfile();
  if (showMessage) showToast("You have been signed out.");
}

async function loadData() {
  if (!sessionStorage.getItem(TOKEN_KEY)) {
    renderExpenses();
    renderSummary(null);
    openModal("auth-modal");
    return;
  }
  updateProfile();
  try {
    const [expenses, summary] = await Promise.all([api("/expenses"), api("/expense/summary")]);
    state.expenses = Array.isArray(expenses) ? expenses : [];
    renderExpenses();
    renderSummary(summary);
  } catch (error) {
    if (sessionStorage.getItem(TOKEN_KEY)) showToast(error.message || "Couldn't load your expenses.");
  }
}

function renderSummary(summary) {
  const now = new Date();
  const month = now.toLocaleDateString("en-IN", { month: "long", year: "numeric" });
  $("#summary-month").textContent = summary?.month || month;
  const total = Number(summary?.monthly_total || 0);
  const whole = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 }).format(Math.floor(total));
  const decimals = (total % 1).toFixed(2).slice(1);
  $("#monthly-total").innerHTML = `₹${whole}<span class="decimal">${decimals}</span>`;
  const categories = [...(summary?.categories || [])].sort((a, b) => Number(b.total) - Number(a.total)).slice(0, 3);
  const categoryList = $("#category-list");
  if (!categories.length) {
    categoryList.innerHTML = `<div class="empty-inline">${sessionStorage.getItem(TOKEN_KEY) ? "Add expenses to see your categories." : "Sign in to see your spending."}</div>`;
    return;
  }
  const max = Number(categories[0].total) || 1;
  categoryList.innerHTML = categories.map((item) => `<div class="category-row"><span class="category-name" title="${escapeHTML(item.category)}">${escapeHTML(item.category || "Other")}</span><span class="category-track"><span class="category-fill" style="display:block;width:${Math.max(4, Number(item.total) / max * 100)}%"></span></span><span class="category-amount">${money(item.total)}</span></div>`).join("");
}

function renderExpenses() {
  const query = $("#search-input").value.trim().toLowerCase();
  const monthKey = localDate().slice(0, 7);
  const items = state.expenses.filter((item) => {
    const matchesQuery = !query || [item.title, item.category, item.description, item.note].some((value) => String(value || "").toLowerCase().includes(query));
    const matchesMonth = !state.filterMonth || String(item.date).slice(0, 7) === monthKey;
    return matchesQuery && matchesMonth;
  }).sort((a, b) => new Date(b.date) - new Date(a.date) || Number(b.id) - Number(a.id));
  const rows = $("#expense-rows");
  $("#expense-count").textContent = `${items.length} ${items.length === 1 ? "expense" : "expenses"}${state.filterMonth ? " this month" : ""}`;
  $("#filter-button").innerHTML = `${state.filterMonth ? "This month" : "All time"} <span>⌄</span>`;
  $("#filter-button").title = state.filterMonth ? "Show all expenses" : "Show this month only";
  $("#empty-state").style.display = items.length ? "none" : "block";
  rows.innerHTML = items.map((item) => {
    const date = item.date ? new Date(`${item.date}T00:00:00`).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }) : "—";
    const desc = item.description || item.note || "";
    return `<tr><td><div class="expense-title-cell"><span class="expense-glyph">${iconFor(item.category)}</span><span>${escapeHTML(item.title)}${desc ? `<span class="expense-description">${escapeHTML(desc)}</span>` : ""}</span></div></td><td><span class="category-pill">${escapeHTML(item.category || "Other")}</span></td><td>${date}</td><td class="amount-cell">${money(item.amount)}</td><td><div class="row-actions"><button class="row-action" data-edit="${Number(item.id)}" aria-label="Edit ${escapeHTML(item.title)}" title="Edit">✎</button><button class="row-action" data-delete="${Number(item.id)}" aria-label="Delete ${escapeHTML(item.title)}" title="Delete">×</button></div></td></tr>`;
  }).join("");
}

function setAuthMode(mode) {
  state.mode = mode;
  $("#auth-title").textContent = mode === "login" ? "Welcome back." : "A fresh start.";
  $(".modal-subtitle").textContent = mode === "login" ? "Sign in to pick up where you left off." : "Create an account to start tracking your spending.";
  $("#auth-submit").innerHTML = mode === "login" ? 'Sign in <span>→</span>' : 'Create account <span>→</span>';
  $("#auth-password").autocomplete = mode === "login" ? "current-password" : "new-password";
  $("#auth-error").textContent = "";
  document.querySelectorAll("[data-auth-mode]").forEach((button) => button.classList.toggle("selected", button.dataset.authMode === mode));
}

async function submitAuth(event) {
  event.preventDefault();
  const email = $("#auth-email").value.trim().toLowerCase();
  const password = $("#auth-password").value;
  const button = $("#auth-submit");
  const errorBox = $("#auth-error");
  button.disabled = true;
  button.textContent = state.mode === "login" ? "Signing in…" : "Creating account…";
  errorBox.textContent = "";
  try {
    if (state.mode === "register") {
      await api("/register", { method: "POST", body: JSON.stringify({ email, password }) });
    }
    const form = new URLSearchParams({ username: email, password });
    const result = await api("/login", { method: "POST", body: form });
    sessionStorage.setItem(TOKEN_KEY, result.access_token);
    sessionStorage.setItem(EMAIL_KEY, email);
    closeModal("auth-modal");
    updateProfile();
    await loadData();
    showToast(state.mode === "register" ? "Account created. Welcome to Ledger." : "Welcome back.");
  } catch (error) {
    errorBox.textContent = error.message || "Unable to sign in. Please try again.";
  } finally {
    button.disabled = false;
    button.innerHTML = state.mode === "login" ? 'Sign in <span>→</span>' : 'Create account <span>→</span>';
  }
}

function openExpense(item = null) {
  $("#expense-form").reset();
  $("#expense-error").textContent = "";
  $("#expense-id").value = item?.id ?? "";
  $("#expense-modal-title").textContent = item ? "Edit expense" : "Add an expense";
  $("#expense-submit").innerHTML = item ? 'Save changes <span>→</span>' : 'Save expense <span>→</span>';
  $("#expense-title").value = item?.title || "";
  $("#expense-amount").value = item?.amount ?? "";
  $("#expense-date").value = item?.date || localDate();
  $("#expense-category").value = item?.category || "";
  $("#expense-description").value = item?.description || "";
  $("#expense-note").value = item?.note || "";
  openModal("expense-modal");
}

async function submitExpense(event) {
  event.preventDefault();
  const id = $("#expense-id").value;
  const payload = {
    title: $("#expense-title").value.trim(),
    amount: Number($("#expense-amount").value),
    description: $("#expense-description").value.trim(),
    date: $("#expense-date").value,
    category: $("#expense-category").value,
    note: $("#expense-note").value.trim() || null,
  };
  const button = $("#expense-submit");
  button.disabled = true;
  button.textContent = id ? "Saving…" : "Adding…";
  $("#expense-error").textContent = "";
  try {
    await api(id ? `/expenses/${id}` : "/expenses", { method: id ? "PUT" : "POST", body: JSON.stringify(payload) });
    closeModal("expense-modal");
    showToast(id ? "Expense updated." : "Expense added.");
    await loadData();
  } catch (error) {
    $("#expense-error").textContent = error.message || "Couldn't save that expense.";
  } finally {
    button.disabled = false;
    button.innerHTML = id ? 'Save changes <span>→</span>' : 'Save expense <span>→</span>';
  }
}

async function deleteExpense(id) {
  const item = state.expenses.find((expense) => Number(expense.id) === Number(id));
  if (!item || !window.confirm(`Delete “${item.title}”? This can't be undone.`)) return;
  try {
    await api(`/expenses/${id}`, { method: "DELETE" });
    showToast("Expense deleted.");
    await loadData();
  } catch (error) {
    showToast(error.message || "Couldn't delete that expense.");
  }
}

function init() {
  $("#today-label").textContent = new Date().toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short", year: "numeric" });
  updateProfile();
  setAuthMode("login");
  document.querySelectorAll("[data-close]").forEach((button) => button.addEventListener("click", () => closeModal(button.dataset.close)));
  document.querySelectorAll(".modal-backdrop").forEach((backdrop) => backdrop.addEventListener("click", (event) => { if (event.target === backdrop) closeModal(backdrop.id); }));
  document.addEventListener("keydown", (event) => { if (event.key === "Escape") document.querySelectorAll(".modal-backdrop.open").forEach((modal) => closeModal(modal.id)); });
  document.querySelectorAll("[data-auth-mode]").forEach((button) => button.addEventListener("click", () => setAuthMode(button.dataset.authMode)));
  $("#auth-form").addEventListener("submit", submitAuth);
  $("#expense-form").addEventListener("submit", submitExpense);
  $("#add-expense-button").addEventListener("click", () => sessionStorage.getItem(TOKEN_KEY) ? openExpense() : openModal("auth-modal"));
  $("#empty-add-button").addEventListener("click", () => sessionStorage.getItem(TOKEN_KEY) ? openExpense() : openModal("auth-modal"));
  $("#signout-button").addEventListener("click", () => signOut());
  $("#user-chip").addEventListener("click", () => { if (!sessionStorage.getItem(TOKEN_KEY)) openModal("auth-modal"); });
  $("#search-input").addEventListener("input", renderExpenses);
  $("#filter-button").addEventListener("click", () => { state.filterMonth = !state.filterMonth; renderExpenses(); });
  $("#expense-rows").addEventListener("click", (event) => {
    const edit = event.target.closest("[data-edit]");
    const del = event.target.closest("[data-delete]");
    if (edit) openExpense(state.expenses.find((item) => Number(item.id) === Number(edit.dataset.edit)));
    if (del) deleteExpense(del.dataset.delete);
  });
  loadData();
}

init();
