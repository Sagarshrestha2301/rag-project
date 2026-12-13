// Step 28 audit: render the chat UI at six widths and measure the phone defects.
//
// Read-only measurement of the page the server actually serves. It drives the installed
// Chrome with the same DevTools plumbing as the Step 7 checks (`scripts/ui-cdp.mjs`): no new
// dependency, no network beyond 127.0.0.1 (rule 6).
//
// Per width and orientation it records: horizontal scroll, header overflow, whether the
// sidebar is on screen at first load, the composer above the fold, the composer font size,
// and every visible control smaller than 44x44 CSS px. The phone widths also get a functional
// pass: the menu button opens the overlay, the page scroll locks, a tap outside closes it.
//
// Usage:
//   .venv\Scripts\python.exe -m ui.server        # in one window (UI_PORT, or 8000)
//   node scripts/ui-phone-audit.mjs [http://127.0.0.1:8000]
//
// Example of the output:
//   390x844  h-scroll no  header no  sidebar hidden  composer yes  input 16px  open/close PASS
//   1440x900 h-scroll no  header no  sidebar shown  composer yes  input 15px  -
//
// Writes artifacts/step28/phone-audit.json, artifacts/step28/audit.md and one PNG per
// viewport. Exit 1 when a phone width scrolls sideways, loses the composer, shows the sidebar
// on first load, keeps a control under 44px (citation chips are reported, not failed), or the
// overlay does not open and close.

import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { CHROME, connect, dropProfile, freshProfile, sleep, waitForJson }
  from "./ui-cdp.mjs";

const SERVER = process.argv[2] || "http://127.0.0.1:8000";
const OUT_DIR = resolve("artifacts/step28");
const PORT = 9347;

// Phones in portrait, a small tablet, a laptop and a desktop. Landscape is added for the
// two narrowest widths, where the browser bars eat the most height.
const VIEWPORTS = [
  { name: "phone-360x740", width: 360, height: 740, mobile: true },
  { name: "phone-360-landscape", width: 740, height: 360, mobile: true },
  { name: "phone-390x844", width: 390, height: 844, mobile: true },
  { name: "phone-430x932", width: 430, height: 932, mobile: true },
  { name: "phone-430-landscape", width: 932, height: 430, mobile: true },
  { name: "tablet-768x1024", width: 768, height: 1024, mobile: true },
  { name: "laptop-1024x768", width: 1024, height: 768, mobile: false },
  { name: "desktop-1440x900", width: 1440, height: 900, mobile: false },
];

const MEASURE = `(() => {
  const box = (node) => {
    if (!node) return null;
    const r = node.getBoundingClientRect();
    return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width),
             h: Math.round(r.height), right: Math.round(r.right), bottom: Math.round(r.bottom) };
  };
  const chipInsets = (() => {
    const chip = document.querySelector('.cite');
    if (!chip) return null;
    const after = getComputedStyle(chip, '::after');
    const top = parseFloat(after.top) || 0;
    const bottom = parseFloat(after.bottom) || 0;
    const box2 = chip.getBoundingClientRect();
    return { w: Math.round(box2.width - top - top), h: Math.round(box2.height - top - top),
             note: after.content };
  })();
  const small = [];
  for (const node of document.querySelectorAll('button, [data-action]')) {
    const style = getComputedStyle(node);
    if (style.display === 'none' || style.visibility === 'hidden') continue;
    const r = node.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.width >= 44 && r.height >= 44) continue;
    if (node.classList.contains('cite')) continue;         // measured through ::after below
    small.push({ label: (node.getAttribute('aria-label') || node.textContent || '')
                   .trim().slice(0, 28), w: Math.round(r.width), h: Math.round(r.height) });
  }
  const sidebar = document.querySelector('.sidebar');
  const sideStyle = sidebar ? getComputedStyle(sidebar) : null;
  const sideBox = box(sidebar);
  const composer = box(document.querySelector('.composer'));
  const input = document.querySelector('.composer__input');
  const app = box(document.querySelector('.app'));
  const chat = box(document.querySelector('.chat'));
  return {
    viewport: { w: innerWidth, h: innerHeight },
    // The shell must fill the viewport. A later stylesheet can keep a sidebar column alive
    // under the breakpoint, which squeezes the chat into the left corner (step 28 defect).
    shellFills: Boolean(app && chat && Math.abs(chat.w - innerWidth) <= 1
                        && Math.abs(app.w - innerWidth) <= 1),
    appWidth: app ? app.w : null,
    chatWidth: chat ? chat.w : null,
    hScroll: document.documentElement.scrollWidth > innerWidth + 1,
    headerOverflow: (() => {
      const head = document.querySelector('.chat__header');
      return head ? head.scrollWidth > head.clientWidth + 1 : null;
    })(),
    sidebarVisible: Boolean(sideBox && sideStyle.display !== 'none' && sideBox.right > 0
                            && sideBox.x < innerWidth),
    composerAboveFold: Boolean(composer && composer.bottom <= innerHeight + 1),
    composerFont: input ? getComputedStyle(input).fontSize : null,
    bodyLocked: getComputedStyle(document.body).overflow === 'hidden',
    chipTap: chipInsets,
    small,
  };
})()`;

async function settle(session, tries = 120) {
  for (let i = 0; i < tries; i += 1) {
    await sleep(100);
    try {
      const ready = await session.evaluate(
        'document.readyState === "complete" && Boolean(document.getElementById("composer-input"))');
      if (ready) return true;
    } catch { /* navigation in flight */ }
  }
  return false;
}

async function reloadFresh(session) {
  // A document that is not the app yet (about:blank between navigations) denies storage.
  await session.evaluate("(() => { try { localStorage.clear(); } catch { /* not the app */ } return true; })()");
  await session.send("Page.navigate", { url: SERVER + "/" });
  if (!(await settle(session))) throw new Error("the page never finished loading");
  await sleep(300);
}

async function shoot(session, name) {
  const shot = await session.send("Page.captureScreenshot", { format: "png" });
  writeFileSync(join(OUT_DIR, `${name}.png`), Buffer.from(shot.data, "base64"));
}

async function overlayPass(session) {
  const opened = await session.evaluate(`(() => {
    const button = document.querySelector('[data-action="toggle-sidebar"]');
    if (!button) return null;
    button.click();
    return true;
  })()`);
  if (!opened) return { ok: false, reason: "no menu button" };
  await sleep(350);
  const open = await session.evaluate(MEASURE);
  await shoot(session, "phone-overlay-open");
  // A tap on the thread, away from the overlay, must close it.
  await session.evaluate(`(() => {
    const target = document.querySelector('.chat__thread') || document.querySelector('.chat');
    target.dispatchEvent(new MouseEvent('click', { bubbles: true, clientX: 320, clientY: 400 }));
    return true;
  })()`);
  await sleep(350);
  const closed = await session.evaluate(MEASURE);
  const ok = open.sidebarVisible && open.bodyLocked && !closed.sidebarVisible && !closed.bodyLocked;
  return { ok, open: { sidebarVisible: open.sidebarVisible, bodyLocked: open.bodyLocked },
           closed: { sidebarVisible: closed.sidebarVisible, bodyLocked: closed.bodyLocked } };
}

mkdirSync(OUT_DIR, { recursive: true });
const profile = freshProfile("step28-chrome-");
const chrome = spawn(CHROME, [
  ...profile.args,
  `--remote-debugging-port=${PORT}`,
  SERVER + "/",
], { stdio: "ignore" });

const rows = [];
let failures = 0;
let session;
try {
  await waitForJson(`http://127.0.0.1:${PORT}/json/version`);
  const targets = await waitForJson(`http://127.0.0.1:${PORT}/json/list`);
  const page = targets.find((target) => target.type === "page");
  if (!page) throw new Error("no page target");
  session = await connect(page.webSocketDebuggerUrl);
  await session.send("Runtime.enable");
  await session.send("Page.enable");

  for (const viewport of VIEWPORTS) {
    await session.send("Emulation.setDeviceMetricsOverride", {
      width: viewport.width, height: viewport.height, deviceScaleFactor: 1,
      mobile: viewport.mobile,
    });
    await reloadFresh(session);
    // A few empty-state cards so the page has the same content at every width.
    const first = await session.evaluate(MEASURE);
    await shoot(session, viewport.name);
    // 820 is the CSS breakpoint where the sidebar becomes an overlay, so every viewport at or
    // below it - portrait or landscape - carries the phone checks.
    const isPhoneWidth = viewport.width <= 820;
    const row = { ...viewport, first, phone: isPhoneWidth };
    if (isPhoneWidth) row.overlay = await overlayPass(session);
    rows.push(row);

    const problems = [];
    if (isPhoneWidth) {
      if (!first.shellFills) {
        problems.push(`chat ${first.chatWidth}px in a ${first.viewport.w}px viewport`);
      }
      if (first.hScroll) problems.push("horizontal scroll");
      if (first.sidebarVisible) problems.push("sidebar open on first load");
      if (!first.composerAboveFold) problems.push("composer below the fold");
      if (first.composerFont !== "16px") problems.push(`composer font ${first.composerFont}`);
      const tiny = first.small.filter((item) => !/^×$/.test(item.label));
      if (tiny.length) problems.push(`${tiny.length} control(s) under 44px`);
      if (!row.overlay.ok) problems.push("overlay open/close");
    }
    row.problems = problems;
    if (problems.length) failures += 1;
    console.log(
      `${(viewport.name + " ").padEnd(24)}h-scroll ${first.hScroll ? "YES" : "no ".padEnd(3)} ` +
      `header ${first.headerOverflow ? "OVER" : "ok  "} ` +
      `sidebar ${first.sidebarVisible ? "SHOWN" : "hidden"} ` +
      `composer ${first.composerAboveFold ? "ok " : "LOST"} ` +
      `input ${first.composerFont} ` +
      (isPhoneWidth ? `overlay ${row.overlay.ok ? "PASS" : "FAIL"}` : "-"));
    if (problems.length) console.log(`   -> ${problems.join(", ")}`);
  }
} finally {
  if (session) session.socket.close();
  chrome.kill();
  dropProfile(profile.dir);
}

const lines = [
  "# Step 28 phone audit (headless Chrome, served bytes)",
  "",
  `Server: ${SERVER}. Chrome viewports, device scale 1, fresh localStorage before each width.`,
  "",
  "| viewport | shell | h-scroll | header overflow | sidebar at first load | composer above fold | input | controls < 44px | overlay open/close |",
  "|---|---|---|---|---|---|---|---|---|",
  ...rows.map((row) => {
    const small = row.first.small.length
      ? row.first.small.map((item) => `${item.label} ${item.w}x${item.h}`).join("; ")
      : "-";
    const shell = !row.phone ? "&mdash;"
      : (row.first.shellFills ? "fills" : `**chat ${row.first.chatWidth}px**`);
    return `| ${row.name} | ${shell} ` +
      `| ${row.first.hScroll ? "**yes**" : "no"} ` +
      `| ${row.first.headerOverflow ? "**yes**" : "no"} ` +
      `| ${row.first.sidebarVisible ? "shown" : "hidden"} ` +
      `| ${row.first.composerAboveFold ? "yes" : "**no**"} ` +
      `| ${row.first.composerFont} | ${small} | ${row.overlay ? (row.overlay.ok ? "PASS" : "**FAIL**") : "-"} |`;
  }),
  "",
  `**${failures} of ${rows.filter((row) => row.phone).length} phone viewports have a problem.**`,
  "",
];
writeFileSync(join(OUT_DIR, "audit.md"), lines.join("\n"), "utf-8");
writeFileSync(join(OUT_DIR, "phone-audit.json"), JSON.stringify({ server: SERVER, rows }, null, 2));
console.log(`\n${failures} phone viewport(s) with a problem; wrote ${OUT_DIR}`);
process.exit(failures ? 1 : 0);
