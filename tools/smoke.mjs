#!/usr/bin/env node
/* Prueba de humo del museo: sirve la carpeta, abre Chrome headless por CDP,
   comprueba que las cuatro fichas se rendericen y que el filtro funcione.
   Uso: node tools/smoke.mjs [--no-shots] */
"use strict";

import { spawn } from "node:child_process";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SHOTS = process.argv.includes("--no-shots") ? null : path.join(ROOT, "docs", "screenshots");
const PORT = 8124;
const CDP_PORT = 9334;

const CHROME = [
  process.env.CHROME_PATH || "",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
  "/usr/bin/chromium-browser",
  path.join(process.env.ProgramFiles || "C:\\Program Files", "Google\\Chrome\\Application\\chrome.exe"),
  path.join(process.env["ProgramFiles(x86)"] || "C:\\Program Files (x86)", "Google\\Chrome\\Application\\chrome.exe"),
  path.join(process.env.LOCALAPPDATA || "", "Google\\Chrome\\Application\\chrome.exe"),
  "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
].find((p) => p && fs.existsSync(p));

if (!CHROME) {
  console.error("✗ No se encontró Chrome ni Edge");
  process.exit(1);
}

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".webp": "image/webp",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".glb": "model/gltf-binary"
};

const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split("?")[0]);
  let file = path.join(ROOT, url === "/" ? "index.html" : url);
  if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
    res.writeHead(404);
    res.end("not found");
    return;
  }
  res.writeHead(200, { "Content-Type": MIME[path.extname(file)] || "application/octet-stream" });
  fs.createReadStream(file).pipe(res);
});

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let chrome = null;

class CDP {
  constructor(ws) {
    this.ws = ws;
    this.id = 0;
    this.pending = new Map();
    this.listeners = [];
    ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result);
      } else if (msg.method) {
        for (const listener of this.listeners) listener(msg);
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  on(fn) {
    this.listeners.push(fn);
  }
  async eval(expression) {
    const result = await this.send("Runtime.evaluate", {
      expression,
      returnByValue: true,
      awaitPromise: true
    });
    if (result.exceptionDetails) {
      throw new Error(result.exceptionDetails.text + " " + (result.exceptionDetails.exception?.description || ""));
    }
    return result.result.value;
  }
}

async function main() {
  await new Promise((r) => server.listen(PORT, "127.0.0.1", r));
  const userData = fs.mkdtempSync(path.join(os.tmpdir(), "museo-chrome-"));
  chrome = spawn(CHROME, [
    "--headless=new",
    "--disable-gpu",
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-extensions",
    "--hide-scrollbars",
    "--mute-audio",
    "--enable-unsafe-swiftshader",
    "--window-size=1280,900",
    `--remote-debugging-port=${CDP_PORT}`,
    `--user-data-dir=${userData}`,
    "about:blank"
  ], { stdio: "ignore" });

  let ws;
  for (let i = 0; i < 80; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${CDP_PORT}/json/list`);
      const pages = await res.json();
      const page = pages.find((p) => p.type === "page");
      if (page) {
        ws = new WebSocket(page.webSocketDebuggerUrl);
        break;
      }
    } catch {}
    await sleep(150);
  }
  if (!ws) throw new Error("No se pudo conectar a Chrome");
  await new Promise((r) => ws.addEventListener("open", r, { once: true }));

  const cdp = new CDP(ws);
  const errors = [];
  const warnings = [];
  const failedRequests = [];
  cdp.on((msg) => {
    if (msg.method === "Runtime.exceptionThrown") {
      errors.push(msg.params.exceptionDetails?.exception?.description || msg.params.exceptionDetails?.text || "excepción");
    }
    if (msg.method === "Log.entryAdded") {
      const e = msg.params.entry;
      if (e.level === "error") errors.push(`[${e.source || "log"}] ${e.text}`);
      if (e.level === "warning") warnings.push(`[${e.source || "log"}] ${e.text}`);
    }
    if (msg.method === "Network.loadingFailed" && !msg.params.canceled) {
      failedRequests.push(`${msg.params.errorText} (${msg.params.type})`);
    }
  });

  await cdp.send("Runtime.enable");
  await cdp.send("Log.enable");
  await cdp.send("Network.enable");
  await cdp.send("Page.enable");

  const results = [];
  const check = (name, pass, detail = "") => {
    results.push({ name, pass, detail });
    console.log(`${pass ? "✓" : "✗"} ${name}${detail ? `  ${detail}` : ""}`);
  };

  try {
    await cdp.send("Page.navigate", { url: `http://127.0.0.1:${PORT}/` });
    let ready = false;
    for (let i = 0; i < 80; i++) {
      await sleep(150);
      const state = await cdp.eval(`(() => ({
        cards: document.querySelectorAll('.card').length,
        busyR: document.querySelector('#grid')?.getAttribute('aria-busy'),
        busyT: document.querySelector('#grid-tools')?.getAttribute('aria-busy'),
        count: document.querySelector('#filter-count')?.textContent,
        error: document.querySelector('#error')?.hidden === false
      }))()`);
      if (state.cards === 11 && state.busyR === "false" && state.busyT === "false") {
        ready = true;
        break;
      }
      if (state.error) break;
    }
    check("Renderiza 11 fichas", ready);
    check("Contador inicial", (await cdp.eval("document.querySelector('#filter-count')?.textContent")) === "11 piezas");

    await cdp.eval("document.querySelector('[data-filter=\"maya\"]')?.click()");
    await sleep(150);
    const maya = await cdp.eval(`(() => ({
      visible: [...document.querySelectorAll('.card')].filter(c => !c.hidden).length,
      titles: [...document.querySelectorAll('.card')].filter(c => !c.hidden).map(c => c.querySelector('h3')?.textContent),
      pressed: document.querySelector('[data-filter="maya"]')?.getAttribute('aria-pressed'),
      count: document.querySelector('#filter-count')?.textContent
    }))()`);
    check("Filtro Maya", maya.visible === 2 && maya.titles.includes("Caucho maya") && maya.titles.includes("Metate y mano") && maya.pressed === "true", JSON.stringify(maya));
    check("Contador Maya", maya.count === "2 piezas", maya.count);

    await cdp.eval("document.querySelector('[data-filter=\"china\"]')?.click()");
    await sleep(150);
    const china = await cdp.eval(`(() => ({
      visible: [...document.querySelectorAll('.card')].filter(c => !c.hidden).length,
      title: [...document.querySelectorAll('.card')].find(c => !c.hidden)?.querySelector('h3')?.textContent,
      pressed: document.querySelector('[data-filter="china"]')?.getAttribute('aria-pressed'),
      count: document.querySelector('#filter-count')?.textContent
    }))()`);
    check("Filtro China", china.visible === 1 && china.title === "Olla de riego enterrada" && china.pressed === "true", JSON.stringify(china));
    check("Contador China", china.count === "1 pieza", china.count);

    await cdp.eval("document.querySelector('[data-filter=\"all\"]')?.click()");
    await sleep(150);
    check("Volver a Todas", (await cdp.eval("[...document.querySelectorAll('.card')].filter(c => !c.hidden).length")) === 11);

    const models = await cdp.eval(`(() => ({
      viewers: document.querySelectorAll('model-viewer').length,
      srcs: [...document.querySelectorAll('model-viewer')].map(v => v.getAttribute('src')),
      posters: [...document.querySelectorAll('model-viewer')].every(v => !!v.getAttribute('poster'))
    }))()`);
    check("Once visores 3D", models.viewers === 11 && models.srcs.every(Boolean) && models.posters, JSON.stringify(models));

    for (const width of [320, 768, 1440]) {
      await cdp.send("Emulation.setDeviceMetricsOverride", {
        width,
        height: 900,
        deviceScaleFactor: 1,
        mobile: width < 768
      });
      await sleep(200);
      const layout = await cdp.eval(`(() => ({
        inner: window.innerWidth,
        scroll: document.documentElement.scrollWidth,
        cards: [...document.querySelectorAll('.card')].filter(c => !c.hidden).length
      }))()`);
      check(`Sin desbordamiento horizontal a ${width}px`, layout.scroll <= layout.inner && layout.cards === 11, JSON.stringify(layout));
      if (SHOTS && width === 320) {
        const shot = await cdp.send("Page.captureScreenshot", { format: "png", captureBeyondViewport: false });
        fs.writeFileSync(path.join(SHOTS, "museo-mobile.png"), Buffer.from(shot.data, "base64"));
      }
    }
    await cdp.send("Emulation.clearDeviceMetricsOverride");

    if (SHOTS) {
      fs.mkdirSync(SHOTS, { recursive: true });
      const shot = await cdp.send("Page.captureScreenshot", { format: "png", captureBeyondViewport: false });
      fs.writeFileSync(path.join(SHOTS, "museo-desktop.png"), Buffer.from(shot.data, "base64"));
    }

    check("Sin errores de consola", errors.length === 0, errors.join(" | "));
    if (warnings.length) console.log(`Avisos: ${warnings.join(" | ")}`);
    if (failedRequests.length) console.log(`Peticiones fallidas: ${failedRequests.join(" | ")}`);
    console.log(`\n${results.filter((r) => r.pass).length}/${results.length} comprobaciones OK`);
    if (results.some((r) => !r.pass)) process.exitCode = 1;
  } finally {
    try { ws.close(); } catch {}
    chrome.kill();
    await new Promise((r) => server.close(r));
  }
}

main().catch((e) => {
  console.error(e.stack || e.message || String(e));
  if (chrome) chrome.kill();
  server.close();
  process.exit(1);
});