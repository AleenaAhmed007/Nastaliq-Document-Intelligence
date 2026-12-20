const state = {
  file: null,
  sampleId: null,
  jobId: null,
  result: null,
  view: "overlay",
  poll: null,
};

const els = {
  fileInput: document.getElementById("fileInput"),
  dropZone: document.getElementById("dropZone"),
  fileName: document.getElementById("fileName"),
  sampleList: document.getElementById("sampleList"),
  llmToggle: document.getElementById("llmToggle"),
  llmHint: document.getElementById("llmHint"),
  runBtn: document.getElementById("runBtn"),
  progress: document.getElementById("progress"),
  progressBar: document.getElementById("progressBar"),
  progressText: document.getElementById("progressText"),
  errorBox: document.getElementById("errorBox"),
  pageImage: document.getElementById("pageImage"),
  emptyViewer: document.getElementById("emptyViewer"),
  fieldGrid: document.getElementById("fieldGrid"),
  fullText: document.getElementById("fullText"),
  lineBody: document.getElementById("lineBody"),
  downloadBtn: document.getElementById("downloadBtn"),
  timing: document.getElementById("timing"),
  engineStatus: document.getElementById("engineStatus"),
};

function showError(message) {
  els.errorBox.textContent = message || "";
  els.errorBox.classList.toggle("hidden", !message);
}

function setReady() {
  els.runBtn.disabled = !(state.file || state.sampleId);
}

function renderHealth(engines) {
  const rows = [
    ["Layout", engines.layout],
    ["OCR", engines.ocr],
    ["UTRNet", engines.utrnet_weights || "missing"],
    ["Tesseract", engines.tesseract ? "ready" : "missing"],
    ["Gemini", engines.llm ? "ready" : "off"],
  ];
  els.engineStatus.innerHTML = rows.map(([k, v]) => `<div><strong>${k}:</strong> ${v}</div>`).join("");
  els.llmToggle.disabled = !engines.llm;
  els.llmHint.textContent = engines.llm
    ? "Gemini correction is available on this backend."
    : "Gemini stays off until GEMINI_API_KEY is set on the backend.";
}

async function loadHealth() {
  const response = await fetch("/api/health");
  const data = await response.json();
  renderHealth(data.engines || {});
}

async function loadSamples() {
  const response = await fetch("/api/samples");
  const data = await response.json();
  els.sampleList.innerHTML = "";
  for (const sample of data.samples || []) {
    const button = document.createElement("button");
    button.className = "sample";
    button.type = "button";
    button.innerHTML = `<img src="${sample.image_url}" alt="${sample.page_id}" /><span><strong>${sample.page_id}</strong><br><small>${sample.source || ""} · ${sample.type || ""} · ${sample.split || ""}</small></span>`;
    button.addEventListener("click", () => {
      state.sampleId = sample.page_id;
      state.file = null;
      els.fileInput.value = "";
      els.fileName.textContent = `Sample ${sample.page_id}`;
      document.querySelectorAll(".sample").forEach((node) => node.classList.remove("active"));
      button.classList.add("active");
      setReady();
    });
    els.sampleList.appendChild(button);
  }
}

function setFile(file) {
  state.file = file;
  state.sampleId = null;
  document.querySelectorAll(".sample").forEach((node) => node.classList.remove("active"));
  els.fileName.textContent = file ? file.name : "No file selected";
  setReady();
}

function progressWidth(job) {
  if (job.stage === "ocr" && job.total) return Math.max(12, Math.round((job.current / job.total) * 80));
  return { queued: 8, layout: 18, ocr: 40, llm: 82, fields: 92, done: 100, error: 100 }[job.stage] || 10;
}

function renderResult(job) {
  const result = job.result;
  state.result = result;
  const src = state.view === "overlay" ? job.overlay_url : job.page_url;
  els.pageImage.src = `${src}?t=${Date.now()}`;
  els.pageImage.style.display = "block";
  els.emptyViewer.style.display = "none";
  els.timing.textContent = `${result.elapsed_s}s · layout ${result.layout_mode}`;
  els.downloadBtn.disabled = false;
  els.fullText.textContent = result.full_text || "";

  const labels = {
    department: "Department",
    reference_no: "Reference number",
    date: "Date",
    subject: "Subject",
  };
  els.fieldGrid.innerHTML = Object.entries(labels).map(([key, label]) => {
    const field = (result.fields || {})[key] || {};
    return `<article class="field" data-field="${key}"><strong>${label}</strong><div class="value" dir="rtl">${field.text || "—"}</div><small class="muted">${field.source || "missing"}</small></article>`;
  }).join("");

  els.lineBody.innerHTML = (result.lines || []).map((line) => (
    `<tr><td>${line.line_id || ""}</td><td>${line.region_type || "—"}</td><td>${line.ocr_source || ""}</td><td class="urdu">${line.ocr_text || ""}</td></tr>`
  )).join("");
}

async function pollJob(jobId) {
  const response = await fetch(`/api/jobs/${jobId}`);
  const job = await response.json();
  els.progressBar.style.width = `${progressWidth(job)}%`;
  els.progressText.textContent = job.message || job.stage;
  if (job.status === "done") {
    clearInterval(state.poll);
    els.runBtn.disabled = false;
    renderResult(job);
    return;
  }
  if (job.status === "error") {
    clearInterval(state.poll);
    els.runBtn.disabled = false;
    showError(job.error || "Pipeline failed");
  }
}

async function runPipeline() {
  showError("");
  els.runBtn.disabled = true;
  els.progress.classList.remove("hidden");
  els.progressBar.style.width = "8%";
  els.progressText.textContent = "Uploading page";
  const body = new FormData();
  if (state.file) body.append("file", state.file);
  if (state.sampleId) body.append("sample_id", state.sampleId);
  body.append("use_llm", els.llmToggle.checked ? "true" : "false");
  const response = await fetch("/api/analyze", { method: "POST", body });
  const job = await response.json();
  if (!response.ok) {
    els.runBtn.disabled = false;
    showError(job.detail || "Could not start the pipeline");
    return;
  }
  state.jobId = job.job_id;
  if (state.poll) clearInterval(state.poll);
  state.poll = setInterval(() => pollJob(state.jobId).catch((err) => showError(err.message)), 800);
  await pollJob(state.jobId);
}

els.fileInput.addEventListener("change", (event) => setFile(event.target.files[0] || null));
els.dropZone.addEventListener("dragover", (event) => {
  event.preventDefault();
  els.dropZone.classList.add("drag");
});
els.dropZone.addEventListener("dragleave", () => els.dropZone.classList.remove("drag"));
els.dropZone.addEventListener("drop", (event) => {
  event.preventDefault();
  els.dropZone.classList.remove("drag");
  setFile(event.dataTransfer.files[0] || null);
});
els.runBtn.addEventListener("click", () => runPipeline().catch((err) => {
  els.runBtn.disabled = false;
  showError(err.message);
}));
els.downloadBtn.addEventListener("click", () => {
  if (!state.result) return;
  const blob = new Blob([JSON.stringify(state.result, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${state.result.page_id || "page"}_record.json`;
  link.click();
  URL.revokeObjectURL(url);
});
document.querySelectorAll("[data-view]").forEach((button) => {
  button.addEventListener("click", () => {
    state.view = button.dataset.view;
    document.querySelectorAll("[data-view]").forEach((node) => node.classList.toggle("active", node === button));
    if (!state.jobId) return;
    const path = state.view === "overlay" ? "overlay" : "page";
    els.pageImage.src = `/api/jobs/${state.jobId}/${path}?t=${Date.now()}`;
  });
});

loadHealth().catch((err) => {
  els.engineStatus.textContent = err.message;
});
loadSamples().catch((err) => showError(err.message));
