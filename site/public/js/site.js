// The page works without JavaScript, as every selection is a page of its own;
// this script swaps <main> instead of loading the page, and draws the links
// between the selected feature and role
document.documentElement.classList.add("js");

const SVG = "http://www.w3.org/2000/svg";
const ECHO = "wss://pyjoyment.dev/echo";
let drawn = new Set();

function center(box, rect, edge) {
  return [rect.left + rect.width / 2 - box.left, rect[edge] - box.top];
}

function curve(svg, key, d) {
  const path = document.createElementNS(SVG, "path");
  path.setAttribute("d", d);
  path.setAttribute("pathLength", "1");
  if (!drawn.has(key)) {
    path.classList.add("draw");
  }
  path.dataset.key = key;
  svg.append(path);
}

function drawLinks() {
  const cloud = document.querySelector(".cloud");
  const svg = cloud?.querySelector(".links");
  if (!svg) {
    return;
  }
  const box = cloud.getBoundingClientRect();
  svg.setAttribute("viewBox", `0 0 ${box.width} ${box.height}`);
  svg.replaceChildren();

  const features = cloud.querySelectorAll(".feature[aria-current]");
  const roles = cloud.querySelectorAll(".role[aria-current]");
  for (const feature of features) {
    const [x1, y1] = center(box, feature.getBoundingClientRect(), "bottom");
    for (const role of roles) {
      const [x2, y2] = center(box, role.getBoundingClientRect(), "top");
      const y = (y1 + y2) / 2;
      curve(
        svg,
        `${feature.dataset.id} ${role.dataset.id}`,
        `M${x1},${y1} C${x1},${y} ${x2},${y} ${x2},${y2}`,
      );
    }
  }

  drawn = new Set([...svg.children].map((path) => path.dataset.key));
}

function select(tab) {
  const tablist = tab.closest("[role=tablist]");
  for (const other of tablist.querySelectorAll("[role=tab]")) {
    const selected = other === tab;
    other.setAttribute("aria-selected", String(selected));
    other.tabIndex = selected ? 0 : -1;
    document.getElementById(other.getAttribute("aria-controls")).hidden =
      !selected;
  }
}

function enhance() {
  // Not on a page that the browser has kept from before the joystick
  document.querySelector(".joystick")?.removeAttribute("hidden");
  for (const code of document.querySelectorAll("main pre code:not(.hljs)")) {
    window.hljs?.highlightElement(code);
  }
  for (const tablist of document.querySelectorAll("[role=tablist]")) {
    select(tablist.querySelector("[aria-selected=true]"));
  }
  drawLinks();
}

async function navigate(url, push, focus) {
  let doc;
  try {
    const res = await fetch(url, { headers: { Accept: "text/html" } });
    if (!res.ok) {
      throw new Error(res.statusText);
    }
    doc = new DOMParser().parseFromString(await res.text(), "text/html");
  } catch {
    window.location.assign(url);
    return;
  }

  const hadExample = document.querySelector(".example");
  document.title = doc.title;
  document
    .querySelector("link[rel=canonical]")
    ?.replaceWith(doc.querySelector("link[rel=canonical]"));
  // The logo stays, with its joystick on the side where it is
  const logo = document.querySelector(".logo");
  if (logo) {
    doc.querySelector(".logo")?.replaceWith(logo);
  }
  document.querySelector("main").replaceWith(doc.querySelector("main"));
  if (push) {
    window.history.pushState(null, "", url);
  }
  enhance();

  if (focus) {
    document.querySelector(`[data-id="${focus}"]`)?.focus();
  }
  const example = document.querySelector(".example");
  if (example && !hadExample) {
    example.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

let socket;
let idle;

// The message that the echo sends back; the first one after a while waits for
// the start of an instance. The connection stays for the next click, but not
// for long, as the service is billed as long as one is open
function echo(message) {
  if (!socket || socket.readyState > WebSocket.OPEN) {
    socket = new WebSocket(ECHO);
  }
  const ws = socket;
  clearTimeout(idle);
  return new Promise((resolve, reject) => {
    const listeners = new AbortController();
    const { signal } = listeners;
    const fail = () => {
      listeners.abort();
      ws.close();
      reject(new Error("No echo"));
    };
    const timeout = setTimeout(fail, 15000);
    signal.addEventListener("abort", () => clearTimeout(timeout));
    ws.addEventListener("open", () => ws.send(message), { signal });
    ws.addEventListener(
      "message",
      (event) => {
        listeners.abort();
        idle = setTimeout(() => ws.close(), 10000);
        resolve(event.data);
      },
      { signal },
    );
    // A connection that the browser blocks has an error without a close
    ws.addEventListener("error", fail, { signal });
    ws.addEventListener("close", fail, { signal });
    if (ws.readyState === WebSocket.OPEN) {
      ws.send(message);
    }
  });
}

// The joystick of the logo in the button, whose stick, in groups of the class
// "stick", the style leans; an <img> would not take the style
async function drawJoystick(button) {
  const res = await fetch(button.dataset.src);
  if (!res.ok) {
    throw new Error(res.statusText);
  }
  const doc = new DOMParser().parseFromString(
    await res.text(),
    "image/svg+xml",
  );
  const svg = document.importNode(doc.documentElement, true);
  svg.setAttribute("aria-hidden", "true");
  button.append(svg);
  // The style of the side where the stick is, before the one it moves to
  svg.getBoundingClientRect();
}

// The stick stands upright until the echo comes back, which names the side it
// leans to, or goes back without an echo
async function play(button) {
  if (button.ariaBusy === "true") {
    return;
  }
  button.ariaBusy = "true";
  const side = button.dataset.side ?? "right";
  try {
    if (!button.firstElementChild) {
      await drawJoystick(button);
    }
    button.dataset.side = "middle";
    button.dataset.side = await echo(side === "right" ? "left" : "right");
  } catch {
    button.dataset.side = side;
  } finally {
    button.ariaBusy = "false";
  }
}

// The code of a file to the clipboard, or selected, for Ctrl-C, where the
// page has no clipboard, as one of HTTP that is not on localhost
async function copy(button) {
  const code = button.closest("figure").querySelector("pre code");
  try {
    await navigator.clipboard.writeText(code.textContent);
  } catch {
    window.getSelection().selectAllChildren(code);
    return;
  }
  button.textContent = "Copied";
  button.classList.add("copied");
  setTimeout(() => {
    button.textContent = "Copy";
    button.classList.remove("copied");
  }, 2000);
}

document.addEventListener("click", (event) => {
  const tab = event.target.closest("[role=tab]");
  if (tab) {
    select(tab);
    return;
  }

  const button = event.target.closest(".copy");
  if (button) {
    copy(button);
    return;
  }

  const joystick = event.target.closest(".joystick");
  if (joystick) {
    play(joystick);
    return;
  }

  const link = event.target.closest("a[data-nav]");
  if (
    !link ||
    event.defaultPrevented ||
    event.button !== 0 ||
    event.metaKey ||
    event.ctrlKey ||
    event.shiftKey ||
    event.altKey
  ) {
    return;
  }
  event.preventDefault();
  navigate(link.href, true, link.dataset.id);
});

document.addEventListener("keydown", (event) => {
  const tab = event.target.closest?.("[role=tab]");
  if (!tab || !["ArrowLeft", "ArrowRight"].includes(event.key)) {
    return;
  }
  const tabs = [
    ...tab.closest("[role=tablist]").querySelectorAll("[role=tab]"),
  ];
  const step = event.key === "ArrowRight" ? 1 : -1;
  const next = tabs[(tabs.indexOf(tab) + step + tabs.length) % tabs.length];
  select(next);
  next.focus();
});

window.addEventListener("popstate", () => {
  navigate(window.location.href, false);
});

window.addEventListener("resize", () => {
  drawLinks();
});

document.addEventListener("DOMContentLoaded", enhance);
