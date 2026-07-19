#!/usr/bin/env node

import { spawn } from "node:child_process";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const SERVER_PORT = 8791;
const DEBUG_PORT = 9331;
const OUTPUT_DIR = "/tmp/ai4math-reader-verification";
const processes = [];

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function waitFor(url, attempts = 80) {
  let lastError;
  for (let attempt = 0; attempt < attempts; attempt += 1) {
    try {
      const response = await fetch(url);
      if (response.ok) return response;
    } catch (error) {
      lastError = error;
    }
    await delay(100);
  }
  throw lastError || new Error(`Timed out waiting for ${url}`);
}

function start(command, args, options = {}) {
  const child = spawn(command, args, {
    cwd: ROOT,
    stdio: ["ignore", "pipe", "pipe"],
    ...options,
  });
  processes.push(child);
  return child;
}

async function connectCdp(webSocketUrl) {
  const socket = new WebSocket(webSocketUrl);
  const pending = new Map();
  let nextId = 1;
  await new Promise((resolve, reject) => {
    socket.addEventListener("open", resolve, { once: true });
    socket.addEventListener("error", reject, { once: true });
  });
  socket.addEventListener("message", (event) => {
    const message = JSON.parse(event.data);
    if (!message.id || !pending.has(message.id)) return;
    const { resolve, reject } = pending.get(message.id);
    pending.delete(message.id);
    if (message.error) reject(new Error(message.error.message));
    else resolve(message.result);
  });
  return {
    call(method, params = {}) {
      const id = nextId;
      nextId += 1;
      socket.send(JSON.stringify({ id, method, params }));
      return new Promise((resolve, reject) => pending.set(id, { resolve, reject }));
    },
    close() {
      socket.close();
    },
  };
}

async function evaluate(cdp, expression) {
  const result = await cdp.call("Runtime.evaluate", {
    expression,
    awaitPromise: true,
    returnByValue: true,
  });
  if (result.exceptionDetails) throw new Error(result.exceptionDetails.text);
  return result.result.value;
}

async function waitForPage(cdp) {
  for (let attempt = 0; attempt < 80; attempt += 1) {
    const state = await evaluate(cdp, "document.readyState");
    if (state === "complete") {
      await delay(900);
      return;
    }
    await delay(100);
  }
  throw new Error("Page did not finish loading");
}

async function setViewport(cdp, width, height, mobile) {
  await cdp.call("Emulation.setDeviceMetricsOverride", {
    width,
    height,
    deviceScaleFactor: 1,
    mobile,
    screenWidth: width,
    screenHeight: height,
  });
  await cdp.call("Page.navigate", { url: `http://127.0.0.1:${SERVER_PORT}/chapter0-reader.html` });
  await waitForPage(cdp);
}

async function screenshot(cdp, filename) {
  const result = await cdp.call("Page.captureScreenshot", { format: "png", fromSurface: true });
  await writeFile(path.join(OUTPUT_DIR, filename), Buffer.from(result.data, "base64"));
}

async function inspectPage(cdp) {
  return evaluate(cdp, `(() => {
    const overflow = [...document.querySelectorAll("body *")]
      .map((element) => ({ element, box: element.getBoundingClientRect() }))
      .filter(({ element, box }) => !element.closest("pre") && (box.right > innerWidth + 1 || box.left < -1))
      .slice(0, 12)
      .map(({ element, box }) => ({
        tag: element.tagName.toLowerCase(),
        className: element.className || "",
        left: Math.round(box.left),
        right: Math.round(box.right),
      }));
    const token = [...document.querySelectorAll(".lean-hover")].find((item) => item.textContent === "judge");
    token.scrollIntoView({ block: "center" });
    token.dispatchEvent(new MouseEvent("mouseenter"));
    return new Promise((resolve) => requestAnimationFrame(() => {
      const tooltip = document.querySelector(".lean-inspector");
      const box = tooltip.getBoundingClientRect();
      resolve({
        innerWidth,
        scrollWidth: document.documentElement.scrollWidth,
        overflow,
        tokenCount: document.querySelectorAll(".lean-hover").length,
        focusableTokenCount: document.querySelectorAll(".lean-hover[tabindex='0']").length,
        tooltip: {
          hidden: tooltip.hidden,
          token: tooltip.querySelector(".lean-inspector-token").textContent,
          signature: tooltip.querySelector(".lean-inspector-signature").textContent,
          left: Math.round(box.left),
          right: Math.round(box.right),
        },
        notesState: document.querySelector("[data-notes-state]").textContent,
      });
    }));
  })()`);
}

async function inspectLab(cdp) {
  await cdp.call("Page.navigate", { url: `http://127.0.0.1:${SERVER_PORT}/lean-lab.html?example=number-guessing` });
  await waitForPage(cdp);
  const loaded = await evaluate(cdp, `({
    innerWidth,
    scrollWidth: document.documentElement.scrollWidth,
    compiler: document.querySelector("[data-compiler-state]").dataset.state,
    example: document.querySelector("[data-lab-example]").value,
    sourceLength: document.querySelector("[data-lean-editor]").value.length,
    lineCount: document.querySelector("[data-editor-lines]").textContent.split("\\n").length,
  })`);
  await evaluate(cdp, `document.querySelector("[data-lab-run]").click()`);
  for (let attempt = 0; attempt < 160; attempt += 1) {
    const state = await evaluate(cdp, `document.querySelector(".lab-output").dataset.state`);
    if (state === "success" || state === "error") break;
    await delay(100);
  }
  const compiled = await evaluate(cdp, `({
    state: document.querySelector(".lab-output").dataset.state,
    title: document.querySelector("[data-output-title]").textContent,
    output: document.querySelector("[data-lab-output]").textContent,
    duration: document.querySelector("[data-output-duration]").textContent,
  })`);
  return { ...loaded, compiled };
}

async function main() {
  await mkdir(OUTPUT_DIR, { recursive: true });
  start("python3", ["serve.py", "--port", String(SERVER_PORT)]);
  await waitFor(`http://127.0.0.1:${SERVER_PORT}/api/chapter-notes`);

  const currentNotes = await (await fetch(`http://127.0.0.1:${SERVER_PORT}/api/chapter-notes`)).json();
  const saveResponse = await fetch(`http://127.0.0.1:${SERVER_PORT}/api/chapter-notes`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(currentNotes),
  });
  if (!saveResponse.ok) throw new Error(`Notes API returned ${saveResponse.status}`);

  const leanStatus = await (await fetch(`http://127.0.0.1:${SERVER_PORT}/api/lean/status`)).json();
  if (!leanStatus.available) throw new Error(leanStatus.error || "Lean API is unavailable");
  const guessingCode = await (await fetch(
    `http://127.0.0.1:${SERVER_PORT}/lean-playground/Examples/NumberGuessingMain.lean`,
  )).text();
  const leanRun = await (await fetch(`http://127.0.0.1:${SERVER_PORT}/api/lean/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ code: guessingCode, stdin: "41\n42\n", mode: "run" }),
  })).json();
  if (!leanRun.ok || !leanRun.stdout.includes("Correct.")) {
    throw new Error(`Number guessing API run failed: ${leanRun.stderr || leanRun.stdout}`);
  }

  start(CHROME, [
    "--headless",
    "--no-sandbox",
    "--disable-gpu",
    "--disable-background-networking",
    "--disable-component-update",
    "--no-first-run",
    `--remote-debugging-port=${DEBUG_PORT}`,
    `--user-data-dir=${path.join(OUTPUT_DIR, `chrome-profile-${process.pid}`)}`,
    "about:blank",
  ]);
  const targetsResponse = await waitFor(`http://127.0.0.1:${DEBUG_PORT}/json/list`);
  const targets = await targetsResponse.json();
  const pageTarget = targets.find((target) => target.type === "page");
  if (!pageTarget) throw new Error("Chrome did not expose a page target");

  const cdp = await connectCdp(pageTarget.webSocketDebuggerUrl);
  await cdp.call("Page.enable");
  await cdp.call("Runtime.enable");

  await setViewport(cdp, 1440, 1000, false);
  const desktop = await inspectPage(cdp);
  await screenshot(cdp, "chapter0-desktop-hover.png");

  await setViewport(cdp, 390, 844, true);
  const mobile = await inspectPage(cdp);
  await screenshot(cdp, "chapter0-mobile-hover.png");

  await setViewport(cdp, 1440, 1000, false);
  const labDesktop = await inspectLab(cdp);
  await screenshot(cdp, "lean-lab-desktop.png");

  await cdp.call("Emulation.setDeviceMetricsOverride", {
    width: 390,
    height: 844,
    deviceScaleFactor: 1,
    mobile: true,
    screenWidth: 390,
    screenHeight: 844,
  });
  const labMobile = await inspectLab(cdp);
  await screenshot(cdp, "lean-lab-mobile.png");
  cdp.close();

  const result = {
    notesApi: "ok",
    leanApi: {
      version: leanStatus.version,
      numberGuessing: leanRun.stdout.trim(),
    },
    desktop,
    mobile,
    labDesktop,
    labMobile,
    screenshots: OUTPUT_DIR,
  };
  console.log(JSON.stringify(result, null, 2));
  if (desktop.overflow.length || mobile.overflow.length) process.exitCode = 1;
  if (desktop.tooltip.hidden || mobile.tooltip.hidden) process.exitCode = 1;
  if (labDesktop.scrollWidth !== 1440 || labMobile.scrollWidth !== 390) process.exitCode = 1;
  if (labDesktop.compiled.state !== "success" || labMobile.compiled.state !== "success") process.exitCode = 1;
}

try {
  await main();
} finally {
  processes.reverse().forEach((child) => child.kill("SIGTERM"));
}
