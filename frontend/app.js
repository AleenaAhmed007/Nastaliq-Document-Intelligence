import { $, all, api, element, icon, message } from "./ui.js";
import { workspace, reading, resetWorkspace } from "./workspace.js";

all("[data-icon]").forEach(node => node.replaceWith(icon(node.dataset.icon)));
const dialog = $("#dialog");
const body = $("#dialog-body");
const services = {
  ocr: "Read printed Urdu from photos, scanned notices and the first page of a PDF. See line-by-line readings or edit the full transcript and download a UTF-8 text file.",
  layout: "The trained YOLO models locate text lines and document regions, including tables and signatures. Switch between the original page and the annotated layout to check the detections.",
  fields: "Review the department, date, subject and reference number in a structured record. Choose a field to highlight its source, then download the record with page coordinates as JSON.",
  ai: "When enabled on the server, optional Gemini correction checks Urdu OCR for reading errors. The service sends text to Gemini, checks suggested changes to numbers and identifiers, and keeps the original readings for comparison.",
};
function openDialog(title) {
  const heading = element("h2", title);
  heading.id = "dialog-title";
  body.replaceChildren(heading);
  dialog.showModal();
  dialog.scrollTop = 0;
}

all("[data-service]").forEach(button => {
  button.append(icon("arrow-up-right"));
  button.onclick = () => {
    openDialog(button.querySelector("strong").textContent);
    body.prepend(button.querySelector(".tile").cloneNode(true));
    body.className = button.className;
    const link = element("a", "View sample", "button compact");
    link.append(icon("arrow-right"));
    link.href = "/sample";
    body.append(element("p", services[button.dataset.service]), link);
  };
});
$("#close").onclick = () => dialog.close();
dialog.onclick = e => {
  if (e.target !== dialog) return;
  const rect = dialog.getBoundingClientRect();
  if (e.clientX < rect.left || e.clientX > rect.right || e.clientY < rect.top || e.clientY > rect.bottom) dialog.close();
};

const percent = n => n == null ? "—" : `${(100 * n).toFixed(1)}%`;
$("#metrics").onclick = async () => {
  openDialog("Project evaluation");
  const content = element("div", "Loading benchmarks…");
  body.append(content);
  try {
    const {ocr, layout, fields, llm, capture} = await api("/api/evaluation");
    content.replaceChildren(element("p", "These research benchmarks use different models and splits. They do not measure the accuracy of your upload."));
    const row = (name, value) => content.append(element("h3", name), element("p", value));
    if (ocr) row("OCR · CER / WER", `Test: ${percent(ocr.test_cer)} / ${percent(ocr.test_wer)}. Unseen FBR: ${percent(ocr.test_unseen_cer)} / ${percent(ocr.test_unseen_wer)}. ${ocr.system}.`);
    if (layout) row("Layout", `${percent(layout.map50)} mAP@0.5 on ${layout.pages} validation pages.`);
    if (fields) row("Field extraction", `Exact F1: ${percent(fields.exact_micro_f1)}. Relaxed F1: ${percent(fields.relaxed_micro_f1)}. ${fields.note}`);
    if (llm) row("Gemini correction", `Test CER: ${percent(llm.baseline_cer)} → ${percent(llm.guarded_cer)}. Character errors: ${llm.char_fixed} fixed, ${llm.char_introduced} introduced. Word errors: ${llm.word_fixed} fixed, ${llm.word_introduced} introduced.`);
    if (capture) row("Capture type · CER", ["clean_digital","clean_scan","phone_photo","low_res"].map(key => `${key.replace("_"," ")}: ${percent(capture.groups[key]?.cer)}`).join(" · "));
  } catch (err) { content.textContent = err.message; }
};

const form = $("#auth");
const password = form.elements.password;
function showPassword(show) {
  password.type = show ? "text" : "password";
  $("#reveal").setAttribute("aria-label", show ? "Hide password" : "Show password");
  $("#reveal").replaceChildren(icon(show ? "eye-off" : "eye"));
}
$("#reveal").onclick = () => showPassword(password.type === "password");

function showAuth(register) {
  form.reset();
  showPassword(false);
  $("#name-label").hidden = !register;
  form.elements.name.disabled = !register;
  form.elements.name.required = register;
  password.autocomplete = register ? "new-password" : "current-password";
  $("#auth-title").textContent = register ? "Create your account" : "Welcome back";
  $("#auth-intro").textContent = register ? "Save and review your Urdu documents in one workspace." : "Log in to upload a page or revisit your documents.";
  $("#auth-submit span").textContent = register ? "Create account" : "Log in";
  $(".switch span").textContent = register ? "Already have an account?" : "New to Nastaliq?";
  $("#auth-switch").textContent = register ? "Log in" : "Create an account";
  $("#auth-switch").href = register ? "/login" : "/signup";
  message($("#auth .error"));
  form.onsubmit = async event => {
    event.preventDefault();
    $("#auth-submit").disabled = true;
    message($("#auth .error"));
    try {
      await api(`/api/auth/${register ? "register" : "login"}`, {
        method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify(Object.fromEntries(new FormData(form))),
      });
      form.reset();
      location.replace("/workspace");
    } catch (err) { message($("#auth .error"), err.message); }
    finally { $("#auth-submit").disabled = false; }
  };
}

$("#logout").onclick = async () => {
  try {
    await api("/api/auth/logout", {method:"POST"});
    location.replace("/");
  } catch (err) { message($("#failure"), err.message); }
};

const menu = $("#menu");
function toggleMenu(open) {
  $("#navigation").classList.toggle("open", open);
  menu.setAttribute("aria-expanded", String(open));
  menu.replaceChildren(icon(open ? "x" : "menu"));
}
menu.onclick = () => toggleMenu(menu.getAttribute("aria-expanded") !== "true");
document.addEventListener("keydown", event => {
  if (event.key === "Escape") toggleMenu(false);
});
document.addEventListener("click", event => {
  // The icon changes on tap, so its original element may already be detached.
  if (menu.getAttribute("aria-expanded") === "true" && !event.composedPath().includes(menu)) {
    toggleMenu(false);
  }
});

const sections = [...all("#landing > section")];
function updateNav() {
  let current = null;
  if (!$("#landing").hidden) {
    const last = window.scrollY + innerHeight >= document.documentElement.scrollHeight - 3;
    current = last ? "about" : sections.filter(s => s.getBoundingClientRect().top <= innerHeight * .34).at(-1)?.id || "home";
  }
  all("nav a").forEach(link => {
    const home = current === "home" && link.pathname === "/";
    if (home || link.pathname === "/" + current) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
}
window.addEventListener("scroll", updateNav, {passive:true});

let controller;
async function route() {
  controller?.abort();
  controller = new AbortController();
  const {signal} = controller;
  dialog.close();
  resetWorkspace();
  form.reset();
  message($("#failure"));
  // Older links used #login. Keep those working, and read /login as well.
  const hash = location.hash.slice(1);
  const path = (hash || location.pathname.replace(/^\/|\/$/g, "") || "home");
  if (hash && location.pathname === "/") history.replaceState(null, "", hash === "home" ? "/" : "/" + hash);
  const job = /^job\/([a-f0-9]{32})$/.exec(path)?.[1];
  const page = job || path === "sample" ? "reading"
    : path === "workspace" ? "workspace"
    : ["login","signup"].includes(path) ? "account" : "landing";
  for (const node of all("main > :not(#failure)")) node.hidden = true;
  const reveal = () => {
    document.getElementById(page).hidden = false;
    const anchor = sections.find(s => s.id === path);
    if (page === "landing" && anchor) anchor.scrollIntoView();
    else scrollTo(0, 0);
    updateNav();
  };
  if (page === "landing") reveal();
  try {
    const {user} = await api("/api/auth/me", {signal});
    if (signal.aborted) return;
    $("#guest-actions").hidden = !!user;
    $("#user-actions").hidden = !user;
    if (page === "landing") return;
    if (!user && (page === "workspace" || job)) return location.replace("/login");
    if (user && page === "account") return location.replace("/workspace");
    reveal();
    if (page === "account") showAuth(path === "signup");
    if (page === "workspace") await workspace(user, signal);
    if (page === "reading") await reading(job, signal);
  } catch (err) {
    if (!signal.aborted) message($("#failure"), err.message);
  }
}
window.addEventListener("hashchange", route);
window.addEventListener("popstate", route);
window.addEventListener("pageshow", event => { if (event.persisted) route(); });
route();
