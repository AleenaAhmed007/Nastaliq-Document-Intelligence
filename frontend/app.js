const state = {
  file: null,
  sampleId: null,
  jobId: null,
  result: null,
  view: "overlay",
  poll: null,
  activeField: null,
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
  highlightBox: document.getElementById("highlightBox"),
  evalGrid: document.getElementById("evalGrid"),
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

function hideHighlight() {
  els.highlightBox.classList.add("hidden");
}

function drawActiveHighlight() {
  const result = state.result;
  const fieldKey = state.activeField;
  const field = result && fieldKey && result.fields ? result.fields[fieldKey] : null;
  const box = field && field.bbox_xyxy;
  if (state.view !== "page" || !box || !result.image_width || !result.image_height) {
    hideHighlight();
    return;
  }
  const scaleX = els.pageImage.clientWidth / result.image_width;
  const scaleY = els.pageImage.clientHeight / result.image_height;
  els.highlightBox.style.left = `${box[0] * scaleX}px`;
  els.highlightBox.style.top = `${box[1] * scaleY}px`;
  els.highlightBox.style.width = `${(box[2] - box[0]) * scaleX}px`;
  els.highlightBox.style.height = `${(box[3] - box[1]) * scaleY}px`;
  els.highlightBox.classList.remove("hidden");
}

function showHighlight(fieldKey) {
  state.activeField = fieldKey;
  state.view = "page";
  document.querySelectorAll("[data-view]").forEach((node) => node.classList.toggle("active", node.dataset.view === "page"));
  document.querySelectorAll(".field").forEach((node) => node.classList.toggle("active", node.dataset.field === fieldKey));
  const src = `/api/jobs/${state.jobId}/page`;
  if (els.pageImage.src.includes("/page") && els.pageImage.complete) {
    drawActiveHighlight();
    return;
  }
  els.pageImage.src = `${src}?t=${Date.now()}`;
}

function pct(value) {
  return value == null ? "—" : `${(100 * value).toFixed(1)}%`;
}

function renderEvaluation(data) {
  const cards = [];
  if (data.ocr) {
    cards.push(`<article class="eval-card"><strong>OCR CER / WER</strong>Test ${pct(data.ocr.test_cer)} / ${pct(data.ocr.test_wer)}<br>FBR unseen ${pct(data.ocr.test_unseen_cer)} / ${pct(data.ocr.test_unseen_wer)}<br><small>${data.ocr.system}</small></article>`);
  }
  if (data.layout) {
    cards.push(`<article class="eval-card"><strong>Layout mAP@0.5</strong>${pct(data.layout.map50)} on ${data.layout.pages} val pages<br><small>${data.layout.note}</small></article>`);
  }
  if (data.fields) {
    cards.push(`<article class="eval-card"><strong>Field F1</strong>Exact ${pct(data.fields.exact_micro_f1)} · relaxed ${pct(data.fields.relaxed_micro_f1)}<br><small>${data.fields.note}</small></article>`);
  } else {
    cards.push(`<article class="eval-card"><strong>Field F1</strong>Validation run in progress or not written yet.</article>`);
  }
  if (data.llm) {
    cards.push(`<article class="eval-card"><strong>LLM correction</strong>CER ${pct(data.llm.baseline_cer)} → ${pct(data.llm.guarded_cer)}<br>Chars fixed ${data.llm.char_fixed}, introduced ${data.llm.char_introduced}<br>Words fixed ${data.llm.word_fixed}, introduced ${data.llm.word_introduced}</article>`);
  }
  if (data.capture && data.capture.groups) {
    const g = data.capture.groups;
    cards.push(`<article class="eval-card"><strong>Capture comparison</strong>Clean digital CER ${pct(g.clean_digital && g.clean_digital.cer)}<br>Clean scan CER ${pct(g.clean_scan && g.clean_scan.cer)}<br>Phone photo CER ${pct(g.phone_photo && g.phone_photo.cer)}<br>Low-res CER ${pct(g.low_res && g.low_res.cer)}</article>`);
  }
  els.evalGrid.innerHTML = cards.join("");
}

function renderResult(job) {
  const result = job.result;
  state.result = result;
  state.jobId = job.job_id;
  state.activeField = null;
  hideHighlight();
  const src = state.view === "overlay" ? job.overlay_url : job.page_url;
  els.pageImage.onload = () => drawActiveHighlight();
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
    const box = field.bbox_xyxy ? field.bbox_xyxy.join(", ") : "no box";
    return `<article class="field" data-field="${key}"><strong>${label}</strong><div class="value" dir="rtl">${field.text || "—"}</div><small class="muted">${field.source || "missing"} · ${box}</small></article>`;
  }).join("");
  els.fieldGrid.querySelectorAll(".field").forEach((node) => {
    node.addEventListener("click", () => {
      state.activeField = node.dataset.field;
      showHighlight(node.dataset.field);
    });
  });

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
    if (state.view !== "page") hideHighlight();
    els.pageImage.src = `/api/jobs/${state.jobId}/${path}?t=${Date.now()}`;
  });
});

loadHealth().catch((err) => {
  els.engineStatus.textContent = err.message;
});
loadSamples().catch((err) => showError(err.message));
fetch("/api/evaluation").then((response) => response.json()).then(renderEvaluation).catch((err) => {
  els.evalGrid.textContent = err.message;
});
