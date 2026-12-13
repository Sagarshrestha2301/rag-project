// Step 28, the owner's report: run the real page in the real Chrome with touch and a phone
// viewport, ask a question so messages and citation chips exist, and measure the geometry.
//
// The earlier audit (`scripts/ui-phone-audit.mjs`) measured the empty state through the
// DevTools protocol. This one uses Playwright, because the owner asked for it, and it measures
// the state they saw: a header with all three controls and a thread with an answer in it.
//
// What "broken" means here, in numbers:
//   - `innerWidth` vs `.app` width: the shell must fill the viewport
//   - any element whose right edge passes the viewport: that is the content sitting off-page
//   - a header button whose `scrollWidth` passes its `clientWidth`: a clipped label
//   - two header children whose boxes overlap: the "overlapped" case
//
// Playwright is installed outside this repo (`npm i playwright-core` has no browser download),
// and this script loads it from `PLAYWRIGHT_ROOT`. The browser is the installed Chrome:
//   mkdir %TEMP%\pwtest && cd %TEMP%\pwtest && npm i playwright-core
//   set PLAYWRIGHT_ROOT=%TEMP%\pwtest\node_modules\playwright-core
//
// Usage:
//   .venv\Scripts\python.exe -m ui.server            # in one window (UI_PORT, or 8000)
//   PLAYWRIGHT_ROOT=C:/tmp/pwtest node scripts/ui-phone-playwright.mjs [url] [width] [height]
//
// Example:
//   shell fills viewport yes   header clipped: none   overlap: none   off-page: none
//   verdict PASS

import { createRequire } from "node:module";
import { mkdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { CHROME } from "./ui-cdp.mjs";

// PLAYWRIGHT_ROOT is the installed playwright-core package folder, e.g.
// C:/Users/you/AppData/Local/Temp/pwtest/node_modules/playwright-core
const PACKAGE = process.env.PLAYWRIGHT_ROOT;
if (!PACKAGE) throw new Error("set PLAYWRIGHT_ROOT to the playwright-core package folder");
const { chromium } = createRequire(PACKAGE + "/package.json")("./");

const SERVER = process.argv[2] || "http://127.0.0.1:8300";
const WIDTH = Number(process.argv[3] || 390);
const HEIGHT = Number(process.argv[4] || 844);
const OUT_DIR = resolve("artifacts/step28");
const QUESTION = "What was the 24-hour rainfall at Tistung in July 1993?";

const MEASURE = () => {
  const rect = (node) => {
    const r = node.getBoundingClientRect();
    return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width),
             h: Math.round(r.height), right: Math.round(r.right), bottom: Math.round(r.bottom) };
  };
  const name = (node) => (node.getAttribute("aria-label") || node.textContent || node.className)
    .trim().slice(0, 24);
  const header = document.querySelector(".chat__header");
  const headKids = [...header.children].filter((n) => getComputedStyle(n).display !== "none");
  const boxes = headKids.map((n) => ({ name: name(n), ...rect(n) }));
  const overlaps = [];
  for (let i = 0; i < boxes.length; i += 1) {
    for (let j = i + 1; j < boxes.length; j += 1) {
      const a = boxes[i];
      const b = boxes[j];
      if (a.right > b.x + 1 && b.right > a.x + 1) overlaps.push(`${a.name} / ${b.name}`);
    }
  }
  const clipped = [...document.querySelectorAll(".chat__header button")].filter(
    (n) => n.scrollWidth > n.clientWidth + 1).map(name);
  const offPage = [...document.querySelectorAll(".app, .sidebar, .chat, .chat__thread, .composer, .message, .evidence")]
    .filter((n) => getComputedStyle(n).display !== "none")
    .map((n) => ({ name: name(n), ...rect(n) }))
    .filter((b) => b.right > window.innerWidth + 1);
  return {
    innerWidth: window.innerWidth,
    innerHeight: window.innerHeight,
    clientWidth: document.documentElement.clientWidth,
    scrollWidth: document.documentElement.scrollWidth,
    app: rect(document.querySelector(".app")),
    chat: rect(document.querySelector(".chat")),
    thread: rect(document.querySelector(".chat__thread")),
    composer: rect(document.querySelector(".composer")),
    header: boxes,
    overlaps,
    clipped,
    offPage,
    messages: document.querySelectorAll(".message").length,
    chips: document.querySelectorAll(".cite").length,
    hScroll: document.documentElement.scrollWidth > window.innerWidth + 1,
  };
};

mkdirSync(OUT_DIR, { recursive: true });
const browser = await chromium.launch({ executablePath: CHROME, headless: true });
const context = await browser.newContext({
  viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 3,
  isMobile: true, hasTouch: true,
});
const page = await context.newPage();
const errors = [];
page.on("console", (message) => { if (message.type() === "error") errors.push(message.text()); });
page.on("pageerror", (error) => errors.push(String(error)));

await page.goto(SERVER + "/", { waitUntil: "networkidle" });
await page.waitForSelector("#composer-input");
const tag = `${WIDTH}x${HEIGHT}`;
await page.screenshot({ path: join(OUT_DIR, `pw-${tag}-empty.png`) });
const first = await page.evaluate(MEASURE);

await page.fill("#composer-input", QUESTION);
await page.click("#send-button");
await page.waitForSelector('.message--assistant[data-state]', { timeout: 180000 });
await page.waitForFunction(
  () => {
    const all = [...document.querySelectorAll(".message--assistant")];
    const last = all[all.length - 1];
    return last && last.dataset.state && last.dataset.state !== "streaming";
  },
  { timeout: 180000 });
const state = await page.evaluate(
  () => [...document.querySelectorAll(".message--assistant")].pop().dataset.state);
await page.screenshot({ path: join(OUT_DIR, `pw-${tag}-answer.png`) });
const after = await page.evaluate(MEASURE);

const problems = [];
if (after.app && Math.abs(after.app.w - after.innerWidth) > 1) {
  problems.push(`shell is ${after.app.w}px wide in a ${after.innerWidth}px viewport`);
}
if (first.overlaps.length || after.overlaps.length) {
  problems.push(`header overlap: ${[...first.overlaps, ...after.overlaps].join(", ")}`);
}
if (first.clipped.length || after.clipped.length) {
  problems.push(`clipped button: ${[...new Set([...first.clipped, ...after.clipped])].join(", ")}`);
}
if (first.offPage.length || after.offPage.length) {
  problems.push(`off-page: ${[...first.offPage, ...after.offPage].map((b) => b.name).join(", ")}`);
}
if (first.hScroll || after.hScroll) problems.push("horizontal scroll");

console.log(`viewport     ${after.innerWidth}x${after.innerHeight} (client ${after.clientWidth})`);
console.log(`shell        app ${after.app.w}px, chat ${after.chat.w}px, thread ${after.thread.w}px`);
console.log(`header       ${after.header.map((b) => `${b.name} ${b.w}px`).join(" | ")}`);
console.log(`answer       ${state}, ${after.messages} message(s), ${after.chips} chip(s)`);
console.log(`console      ${errors.length} error(s)${errors.length ? ": " + errors.slice(0, 2).join(" / ") : ""}`);
console.log(`problems     ${problems.length ? problems.join("; ") : "none"}`);
console.log(`verdict      ${problems.length ? "FAIL" : "PASS"}`);

writeFileSync(join(OUT_DIR, `playwright-${tag}.json`),
  JSON.stringify({ server: SERVER, width: WIDTH, height: HEIGHT, state, errors,
                   empty: first, after, problems }, null, 2), "utf-8");
await browser.close();
process.exit(problems.length ? 1 : 0);
