// Capture the README screenshots from a running chat UI (docs/img/*.png).
//
// The images in `docs/img/` are real states of this app, taken with the same headless
// Chrome plumbing the Step 7 checks use (`scripts/ui-cdp.mjs`): no mock, no design tool,
// no network beyond 127.0.0.1 (rule 6). Re-run it whenever the UI changes, so a reader is
// never shown a picture of a layout that no longer exists.
//
// Usage:
//   .venv\Scripts\python.exe -m ui.server        # in one window (UI_PORT, or 8000)
//   node scripts/capture-screenshots.mjs [http://127.0.0.1:8000]
//
// Example of the output:
//   answer       verified        docs/img/ui-answer.png
//   citation     viewer open     docs/img/ui-citation.png
//   not-found    not_found       docs/img/ui-not-found.png
//
// Writes docs/img/{ui-answer,ui-citation,ui-not-found}.png. Exit 1 when a shot could not
// be taken, so a stale picture is never silently kept.
//
// The questions are borrowed from the app's own starter cards and from the unanswerable
// case `scripts/ui-browser-check.mjs` uses, so the three pictures describe the same
// documents the eval does.

import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { CHROME, connect, dropProfile, freshProfile, sleep, waitForJson, waitForViewer }
  from "./ui-cdp.mjs";

const SERVER = process.argv[2] || "http://127.0.0.1:8000";
const OUT_DIR = resolve("docs/img");
const PORT = 9345;
const TIMEOUT_MS = Number(process.env.UI_TIMEOUT_MS || 300000);

// 1440x900 at 2x: a README renders at ~700px wide, so the picture stays sharp when the
// reader zooms it instead of going soft the way a 1x capture does.
const VIEWPORT = { width: 1440, height: 900, deviceScaleFactor: 2, mobile: false };

const QUESTION = "What was the 24-hour rainfall at Tistung in July 1993?";
// Questions no page of the corpus answers (`eval/questions.jsonl`, type "notfound"). The
// list is tried in order: the model occasionally explains why it cannot answer while still
// citing something, which is not the state this picture is for.
const UNANSWERABLE = [
  "What was the total economic loss caused by the July 1993 floods?",
  "What was the peak discharge of the Koshi River during the 2008 flood?",
  "What is the elevation of the Tistung rainfall station in metres?",
];

async function waitForComposer(session) {
  const ready = await session.evaluate(`(async () => {
    for (let i = 0; i < 300; i += 1) {
      if (document.getElementById("composer-input")) return true;
      await new Promise((done) => setTimeout(done, 100));
    }
    return false;
  })()`, true);
  if (!ready) throw new Error("the composer never rendered");
}

async function load(session) {
  // The app keeps its conversation in localStorage, so a reload would otherwise reopen the
  // previous shot's answer and every picture would show the same growing thread.
  try { await session.evaluate("localStorage.clear()"); } catch { /* first load */ }
  await session.send("Page.navigate", { url: SERVER + "/" });
  for (let i = 0; i < 120; i += 1) {
    await sleep(250);
    try {
      if (await session.evaluate('document.readyState === "complete"')) break;
    } catch { /* the navigation is still replacing the context */ }
  }
  await waitForComposer(session);
}

async function ask(session, question) {
  await session.evaluate(`(() => {
    const input = document.getElementById("composer-input");
    input.value = ${JSON.stringify(question)};
    input.dispatchEvent(new Event("input", { bubbles: true }));
    document.getElementById("composer-form")
      .dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
    return true;
  })()`);
  const state = await session.evaluate(`(async () => {
    const started = Date.now();
    while (Date.now() - started < ${TIMEOUT_MS}) {
      const messages = [...document.querySelectorAll(".message--assistant")];
      const last = messages[messages.length - 1];
      if (last && last.dataset.state && last.dataset.state !== "streaming") {
        return last.dataset.state;
      }
      await new Promise((done) => setTimeout(done, 250));
    }
    return "timeout";
  })()`, true);
  if (state === "timeout") throw new Error(`the answer never settled: ${question}`);
  return state;
}

async function shot(session, file) {
  // A short settle so a fade or a scroll animation is never caught mid-frame.
  await sleep(700);
  const result = await session.send("Page.captureScreenshot", { format: "png" });
  const path = join(OUT_DIR, file);
  writeFileSync(path, Buffer.from(result.data, "base64"));
  return path;
}

mkdirSync(OUT_DIR, { recursive: true });

const profile = freshProfile("rag-showcase-");
const chrome = spawn(CHROME, [
  ...profile.args,
  `--window-size=${VIEWPORT.width},${VIEWPORT.height}`,
  `--remote-debugging-port=${PORT}`,
  SERVER + "/",
], { stdio: "ignore" });

const captured = {};
let session;
try {
  const targets = await waitForJson(`http://127.0.0.1:${PORT}/json/list`);
  const page = targets.find((target) => target.type === "page");
  if (!page) throw new Error("no page target");
  session = await connect(page.webSocketDebuggerUrl);
  await session.send("Runtime.enable");
  await session.send("Page.enable");
  await session.send("Emulation.setDeviceMetricsOverride", VIEWPORT);

  // 1. An answer that passed the verifier, with its citation chips.
  await load(session);
  captured.answer = await ask(session, QUESTION);
  captured.answerFile = await shot(session, "ui-answer.png");

  // 2. The same answer with the cited PDF page open and the quoted sentence highlighted.
  const clicked = await session.evaluate(`(() => {
    const chip = [...document.querySelectorAll(".message--assistant .cite")].pop();
    if (!chip) return false;
    chip.click();
    return true;
  })()`);
  if (!clicked) throw new Error("the answer carries no citation chip to open");
  const viewer = await waitForViewer(session,
    (state) => state.canvas && state.canvas.w > 0 && state.hits > 0);
  if (!viewer) throw new Error("the viewer never showed a highlighted page");
  captured.citation = viewer.hits;
  captured.citationPage = viewer.page;
  captured.citationFile = await shot(session, "ui-citation.png");

  // 3. A question no page answers: the refusal line plus the unreadable-pages warning.
  // The state is asserted before the file is written, because a verified answer saved under
  // `ui-not-found.png` is a lie the README would carry.
  for (const question of UNANSWERABLE) {
    await load(session);
    captured.notFound = await ask(session, question);
    if (captured.notFound === "not_found") {
      captured.notFoundQuestion = question;
      break;
    }
    console.log(`skipped      "${question}" answered ${captured.notFound}`);
  }
  if (captured.notFound !== "not_found") {
    throw new Error("no unanswerable question produced the not-found state");
  }
  captured.notFoundFile = await shot(session, "ui-not-found.png");
} finally {
  try { if (session) session.socket.close(); } catch { /* already closed */ }
  chrome.kill();
  await sleep(300);
  dropProfile(profile.dir);
}

console.log(`answer       ${captured.answer}        ${captured.answerFile}`);
console.log(`citation     ${captured.citation} highlights on page ${captured.citationPage}  `
  + `${captured.citationFile}`);
console.log(`not-found    ${captured.notFound}        ${captured.notFoundFile}`);
console.log(`not-found Q  ${captured.notFoundQuestion}`);
