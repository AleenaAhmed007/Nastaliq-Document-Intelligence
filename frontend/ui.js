export const $ = selector => document.querySelector(selector);
export const all = selector => document.querySelectorAll(selector);

export function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (className) node.className = className;
  return node;
}

export function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const use = document.createElementNS(svg.namespaceURI, "use");
  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  use.setAttribute("href", `/assets/icons.svg#${name}`);
  svg.append(use);
  return svg;
}

export async function api(url, options) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => null);
  if (!response.ok || data === null) {
    if (response.status === 401 && !url.startsWith("/api/auth/")) {
      location.replace("/login");
    }
    throw new Error(data?.detail || "Could not reach the service. Please try again.");
  }
  return data;
}

export function message(node, text = "") {
  node.textContent = text;
  node.hidden = !text;
}
