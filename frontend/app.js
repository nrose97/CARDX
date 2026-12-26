const API_BASE = window.CARDX_API_BASE || "http://127.0.0.1:8081";

async function refreshDashboard() {
  const apiStatus = document.getElementById("api-status");
  const cardList = document.getElementById("card-list");
  const jobList = document.getElementById("job-list");
  try {
    const [healthResponse, cardsResponse, jobsResponse] = await Promise.all([
      fetch(API_BASE + "/api/health"),
      fetch(API_BASE + "/api/cards"),
      fetch(API_BASE + "/api/imports")
    ]);
    if (!healthResponse.ok || !cardsResponse.ok || !jobsResponse.ok) throw new Error("API request failed");
    const health = await healthResponse.json();
    const cards = await cardsResponse.json();
    const jobs = await jobsResponse.json();
    apiStatus.textContent = health.status === "ok" ? "API online" : "API unavailable";
    renderCards(cards, cardList);
    renderJobs(jobs, jobList);
  } catch {
    apiStatus.textContent = "API offline";
  }
}

function renderCards(cards, container) {
  if (!cards.length) {
    container.className = "empty-state";
    container.innerHTML = '<div class="empty-icon">＋</div><strong>No SD card reported</strong><p>Device detection is not implemented yet. No import can start automatically.</p>';
    return;
  }
  container.className = "card-list";
  container.replaceChildren();
  cards.forEach(card => {
    const row = document.createElement("div");
    row.className = "job-row";
    const details = document.createElement("div");
    const name = document.createElement("strong");
    name.textContent = card.label;
    const meta = document.createElement("div");
    meta.className = "muted-text";
    meta.textContent = card.device_id + " · " + formatBytes(card.capacity_bytes);
    details.append(name, meta);
    const button = document.createElement("button");
    button.textContent = "Approve import";
    button.addEventListener("click", () => approveCard(card.device_id, button));
    row.append(details, button);
    container.append(row);
  });
}

async function approveCard(deviceId, button) {
  button.disabled = true;
  try {
    const response = await fetch(API_BASE + "/api/imports/approve/" + encodeURIComponent(deviceId), {method:"POST"});
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.detail || "Approval failed");
    alert("Approval recorded. The actual copy engine is not implemented in this development build.");
    await refreshDashboard();
  } catch (error) {
    alert(error.message);
    button.disabled = false;
  }
}

function renderJobs(jobs, container) {
  const active = jobs.filter(job => ["awaiting_approval","copying","verifying"].includes(job.state)).length;
  document.getElementById("active-count").textContent = String(active);
  container.replaceChildren();
  if (!jobs.length) {
    const empty = document.createElement("p");
    empty.className = "muted-text";
    empty.textContent = "No import jobs yet.";
    container.append(empty);
    return;
  }
  jobs.slice(0, 8).forEach(job => {
    const row = document.createElement("div");
    row.className = "job-row";
    const name = document.createElement("strong");
    name.textContent = job.card_label;
    const state = document.createElement("span");
    state.className = "job-state";
    state.textContent = job.state.replaceAll("_", " ").toUpperCase();
    row.append(name, state);
    container.append(row);
  });
}

function formatBytes(bytes) {
  if (!Number.isFinite(bytes)) return "Capacity unknown";
  const units = ["B","KB","MB","GB","TB"];
  let value = bytes, index = 0;
  while (value >= 1024 && index < units.length - 1) { value /= 1024; index++; }
  return value.toFixed(index === 0 ? 0 : 1) + " " + units[index];
}

refreshDashboard();
setInterval(refreshDashboard, 10000);
