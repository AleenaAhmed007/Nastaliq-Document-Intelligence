import { $, all, api, element, icon, message } from "./ui.js";

const form = $("#analysis");
const upload = form.elements.file;
const fieldNames = {
  department: ["Department", "building-2", "blue"],
  date: ["Date", "calendar-days", "amber"],
  subject: ["Subject", "align-right", "green"],
  reference_no: ["Reference number", "hash", "purple"],
};
let previewUrl;
let polling;

function removePreview() {
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = null;
  $("#preview").removeAttribute("src");
  $("#preview").hidden = true;
  $("#drop .tile").hidden = false;
}

export function resetWorkspace() {
  clearTimeout(polling);
  removePreview();
  form.reset();
  form.onsubmit = null;
  $("#drop").ondrop = upload.onchange = null;
  $("#page").removeAttribute("src");
  $("#page").onload = null;
  $("#text").value = "";
  for (const id of ["welcome","doc-title","doc-meta","jobs","samples","field-list","line-list","details"]) {
    document.getElementById(id).replaceChildren();
  }
  for (const button of all("#reading button")) button.onclick = null;
  $("#result").hidden = true;
  $("#highlight").hidden = true;
}

function recentJobs(jobs) {
  if (!jobs.length) {
    $("#jobs").append(element("p", "Your analyses will appear here after your first upload."));
    return;
  }
  for (const job of jobs) {
    const link = element("a");
    link.href = `#job/${job.job_id}`;
    const date = new Date(job.created_at).toLocaleDateString(undefined, {day:"numeric", month:"short", year:"numeric"});
    const info = element("span");
    info.append(element("strong", job.filename), element("small", date));
    const status = {done:"Ready", running:"Processing", queued:"Queued", error:"Failed"};
    link.append(icon("file-text"), info, element("small", status[job.status], job.status), icon("chevron-right"));
    $("#jobs").append(link);
  }
}

export async function workspace(user, signal) {
  $("#welcome").textContent = `Welcome, ${user.name}`;
  $("#filename").replaceChildren("Drop your file here or ", element("u", "browse"));
  $("#analyze").disabled = true;
  form.elements.llm.disabled = true;
  message($("#analysis .error"));
  const [{engines}, {samples}, {jobs}] = await Promise.all(
    ["/api/health","/api/samples","/api/jobs"].map(url => api(url, {signal}))
  );
  if (signal.aborted) return;
  recentJobs(jobs);
  form.elements.llm.disabled = !engines.llm;
  $("#llm-note").textContent = engines.llm ? "Send extracted text to Gemini for guarded correction." : "Gemini is not configured on this server.";
  $("#engines").textContent = `Layout: ${engines.layout.toUpperCase()} · OCR: ${engines.ocr} · UTRNet: ${engines.utrnet_weights || "unavailable"} · Gemini: ${engines.llm ? "available" : "off"}`;
  let selected;
  let busy = false;
  const choose = item => {
    if (busy) return;
    removePreview();
    selected = item;
    const sample = item?.page_id;
    message($("#analysis .error"));
    if (item instanceof File && (!/\.(png|jpe?g|webp|tiff?|pdf|bmp)$/i.test(item.name) || !item.size || item.size > 20 * 1024 * 1024)) {
      selected = null;
      message($("#analysis .error"), "Choose a supported, non-empty image or PDF up to 20 MB.");
    }
    $("#analyze").disabled = !selected;
    $("#filename").textContent = selected ? sample || item.name : "Choose a file";
    all("#samples button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.id === sample)));
    if (!selected) return;
    if (sample || /\.(png|jpe?g|webp|bmp)$/i.test(item.name)) {
      if (!sample) previewUrl = URL.createObjectURL(item);
      $("#preview").onerror = removePreview;
      $("#preview").src = sample ? item.image_url : previewUrl;
      $("#preview").hidden = false;
      $("#drop .tile").hidden = true;
    }
  };
  for (const sample of samples) {
    const button = element("button");
    button.dataset.id = sample.page_id;
    button.setAttribute("aria-pressed", "false");
    const image = element("img");
    image.alt = "";
    image.src = sample.image_url;
    const label = element("span", sample.page_id);
    label.append(element("small", `${sample.source} · ${sample.type}`));
    button.append(image, label, icon("circle-check"));
    button.onclick = () => choose(sample);
    $("#samples").append(button);
  }
  upload.onchange = () => {
    if (upload.files[0]) choose(upload.files[0]);
    upload.value = "";
  };
  $("#drop").ondragover = event => {
    event.preventDefault();
    $("#drop").classList.add("over");
  };
  $("#drop").ondragleave = () => $("#drop").classList.remove("over");
  $("#drop").ondrop = event => {
    event.preventDefault();
    $("#drop").classList.remove("over");
    choose(event.dataTransfer.files[0]);
  };
  form.onsubmit = async event => {
    event.preventDefault();
    if (busy || !selected) return;
    busy = true;
    $("#analyze").disabled = true;
    $("#analyze").replaceChildren("Uploading…");
    message($("#analysis .error"));
    const body = new FormData();
    if (selected.page_id) body.set("sample_id", selected.page_id);
    else body.set("file", selected);
    body.set("use_llm", String(form.elements.llm.checked));
    try {
      const job = await api("/api/analyze", {method:"POST", body, signal});
      if (!signal.aborted) location.hash = `job/${job.job_id}`;
    } catch (err) {
      if (!signal.aborted) message($("#analysis .error"), err.message);
    } finally {
      busy = false;
      $("#analyze").disabled = false;
      $("#analyze").replaceChildren("Analyze document", icon("arrow-right"));
    }
  };
}

export async function reading(jobId, signal) {
  $("#reading .back-link").href = jobId ? "#workspace" : "#home";
  $("#reading .back-link span").textContent = jobId ? "Workspace" : "Back to home";
  const loading = $("#processing");
  loading.hidden = false;
  const bar = $("progress");
  bar.hidden = false;
  bar.removeAttribute("value");
  $("#processing h1").textContent = jobId ? "Reading your page" : "Opening sample";
  $("#processing p").textContent = "Loading…";
  const poll = async () => {
    try {
      const job = jobId ? await api(`/api/jobs/${jobId}`, {signal}) : {
        result:await api("/assets/sample.json", {signal}), status:"done",
        filename:"Saved sample · AJK_0150_p01", page_url:"/api/samples/AJK_0150_p01/image",
        overlay_url:"/assets/sample-overlay.jpg",
      };
      if (signal.aborted) return;
      if (job.status === "error") throw new Error(job.error || "The analysis failed. Try a clearer scan.");
      if (job.status === "done") {
        render(job);
        loading.hidden = true;
        return;
      }
      bar.value = job.stage === "ocr" && job.total ? 12 + job.current / job.total * 76
        : {queued:4, layout:9, llm:90, fields:96}[job.stage] || 5;
      $("#processing p").textContent = `${job.message || job.stage} · You can return to this analysis from your workspace.`;
      polling = setTimeout(poll, 1100);
    } catch (err) {
      if (signal.aborted) return;
      bar.hidden = true;
      $("#processing h1").textContent = "Unable to open this analysis";
      $("#processing p").textContent = err.message;
    }
  };
  await poll();
}

function save(value, name, type) {
  const url = URL.createObjectURL(new Blob([value], {type}));
  const link = element("a");
  link.href = url;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function render(job) {
  const data = job.result;
  $("#result").hidden = false;
  $("#doc-title").textContent = job.filename || data.page_id;
  $("#doc-meta").textContent = `${data.lines.length} lines · ${data.detections.length} regions including lines · ${data.elapsed_s}s`;
  const page = $("#page");
  const highlight = $("#highlight");
  let current;
  let zoom = 100;
  let mode;
  function scrollToBox() {
    if (!highlight.hidden) highlight.scrollIntoView({block:"nearest", inline:"nearest"});
  }
  function zoomTo(value) {
    zoom = Math.min(300, Math.max(100, value));
    $("#stage").style.width = `${zoom}%`;
    $("#fit").textContent = `${zoom}%`;
    $("#less").disabled = zoom === 100;
    $("#more").disabled = zoom === 300;
    scrollToBox();
  }
  $("#less").onclick = () => zoomTo(zoom - 25);
  $("#more").onclick = () => zoomTo(zoom + 25);
  $("#fit").onclick = () => zoomTo(100);
  zoomTo(100);
  function draw() {
    highlight.hidden = mode !== "page" || !current;
    if (highlight.hidden) return;
    const [x,y,right,bottom] = current;
    Object.assign(highlight.style, {
      left:`${100*x/data.image_width}%`, top:`${100*y/data.image_height}%`,
      width:`${100*(right-x)/data.image_width}%`, height:`${100*(bottom-y)/data.image_height}%`,
    });
    scrollToBox();
  }
  page.onload = draw;
  function view(next) {
    if (next === mode) return draw();
    mode = next;
    all("[data-view]").forEach(button => button.setAttribute("aria-pressed", String(button.dataset.view === mode)));
    highlight.hidden = true;
    page.src = mode === "page" ? job.page_url : job.overlay_url;
  }
  all("[data-view]").forEach(button => button.onclick = () => view(button.dataset.view));
  view("page");
  function evidence(button, box) {
    button.disabled = !box;
    button.setAttribute("aria-pressed", "false");
    button.onclick = () => {
      current = box;
      all(".evidence").forEach(b => b.setAttribute("aria-pressed", String(button === b)));
      view("page");
    };
  }
  for (const [key,[label,symbol,color]] of Object.entries(fieldNames)) {
    const field = data.fields[key];
    const button = element("button", null, `evidence ${color}`);
    const title = element("strong", label);
    title.prepend(icon(symbol));
    const value = element("span", field.text || "Not detected", "urdu");
    value.dir = "auto";
    button.append(title, value);
    if (field.text) {
      const origin = field.source === "ocr-heuristic" ? "From OCR" : "From layout";
      button.append(element("small", [origin, ...field.line_ids].join(" · ")));
    }
    evidence(button, field.text && field.bbox_xyxy);
    $("#field-list").append(button);
  }
  $("#text").value = data.full_text;
  $("#copy span").textContent = "Copy text";
  $("#copy").onclick = async () => {
    try {
      await navigator.clipboard.writeText($("#text").value);
      $("#copy span").textContent = "Copied";
    } catch {
      $("#text").select();
      $("#copy span").textContent = "Text selected — copy manually";
    }
  };
  $("#text").oninput = () => $("#copy span").textContent = "Copy text";
  $("#save-text").onclick = () => save($("#text").value, `${data.page_id}.txt`, "text/plain;charset=utf-8");
  $("#download").onclick = () => save(JSON.stringify(data,null,2), `${data.page_id}.json`, "application/json");
  for (const line of data.lines) {
    const button = element("button",null,"evidence green");
    button.append(element("small", [line.line_id,line.region_type,line.ocr_source].filter(Boolean).join(" · ")));
    const value = element("span", line.ocr_text || "No reading", "urdu");
    value.dir = "auto";
    button.append(value);
    if (line.llm) {
      button.append(element("small", `Correction: ${line.llm.guard_status}`));
      if (line.raw_ocr !== line.ocr_text) button.append(element("span", `Original: ${line.raw_ocr}`, "urdu"));
    }
    evidence(button, line.bbox_xyxy);
    $("#line-list").append(button);
  }
  const details = element("dl");
  const summary = data.llm;
  for (const [label,value] of [
    ["Page size",`${data.image_width} × ${data.image_height} px`],
    ["Layout",data.layout_mode],["OCR",data.engines.ocr],
    ["UTRNet",data.engines.utrnet_weights || "Unavailable"],
    ["AI correction",summary.error ? "Unavailable — original OCR kept" : summary.enabled ? `${summary.changed} changed · ${summary.review} to review` : "Off"],
  ]) details.append(element("dt",label),element("dd",value));
  $("#details").append(details);
  // With UTRNet, the secondary pass is English-only, not an Urdu transcript.
  if (data.engines.utrnet_weights && data.lines.some(line => line.tesseract_text)) {
    const diagnostics = element("details");
    diagnostics.append(element("summary", "Tesseract diagnostics"),
      element("p", "This English-only pass looks for numbers and Latin text. It cannot read Urdu letters."));
    for (const line of data.lines) {
      if (line.tesseract_text) diagnostics.append(element("small", `${line.line_id}: ${line.tesseract_text}`));
    }
    $("#details").append(diagnostics);
  }
  $("#details").append(element("h3","Detected regions"));
  for (const region of data.detections.filter(d => d.class_name !== "text_line")) {
    const button = element("button", null, "evidence green");
    button.append(element("strong",region.class_name.replaceAll("_"," ")),
      element("small",`${region.source === "heuristic" ? "Heuristic" : `${(100*region.confidence).toFixed(1)}% confidence`} · [${region.bbox_xyxy.join(", ")}]`));
    evidence(button,region.bbox_xyxy);
    $("#details").append(button);
  }
  function tab(key) {
    all("[data-pane]").forEach(button => {
      const selected = button.dataset.pane === key;
      button.setAttribute("aria-pressed", String(selected));
      document.getElementById(button.dataset.pane).hidden = !selected;
    });
  }
  all("[data-pane]").forEach(button => button.onclick = () => tab(button.dataset.pane));
  tab("fields");
}
