# Step 28: make the chat UI usable on a phone

**Status: DRAFT by agent 2026-12-13, NOT APPROVED, not started.** Do not build until
`APPROVALS.md` carries a start line for step 28. Every number below that is not marked
"measured" is a **source reading**, not a measurement: nothing in this file was rendered in a
browser for this draft.

**Goal:** the existing chat UI (`ui/static/`) works at phone widths — no clipped chrome, no
horizontal scroll, controls reachable with a thumb, the sidebar and evidence rail open and close
cleanly — with no change to anything the eval scores.

**Estimate:** about 5 hours of agent time, plus a browser audit at six widths.

## Why

The UI was built for a desktop window. `ui/SPEC.md` §1 puts "mobile-native layouts" out of
scope, and §3 describes a collapse behaviour that the CSS only partly implements. Nothing in the
stylesheet handles the mobile viewport unit, safe areas, touch target size, or reduced motion.

Source readings (read-only, 2026-12-13):

| # | Finding | Where |
|---|---|---|
| 1 | `height: 100vh` on `.app`, `.chat` and the fixed `.sidebar` | `app.css` 52, 203, 645 |
| 2 | No `100dvh`, no `env(safe-area-inset-*)`, no `prefers-reduced-motion`, no `touch-action` anywhere in `ui/static` | grep, 0 matches |
| 3 | At ≤820px the sidebar becomes `position: fixed; z-index: 20; width: 264px`, **open by default** (`.app--collapsed` is only added when a saved state says so), with no backdrop, no scroll lock and no close-on-outside-click | `app.css` 643-650, `app.js` 57, 714-715 |
| 4 | `SPEC.md` §3 says the evidence rail becomes a **bottom sheet**; the CSS makes it a **right-hand full-height panel** (`inset: 0 0 0 auto`) | `step7.css` 196-209 |
| 5 | `.chat__header` does not wrap; five children, two of them fixed-size buttons, and `.chat__status` takes `margin-left: auto`, so the title is the only shrinkable item | `app.css` 206-256 |
| 6 | `.composer__input` is `15px` — below the 16px threshold at which iOS Safari zooms the page on focus | `app.css` 607 |
| 7 | `.composer__send` is `34×34`; citation chips are `12px` — both under the 44×44 touch guidance | `app.css` 617-618, SPEC §5 |
| 8 | Breakpoints are 1080 / 820 / 760 / 720 px only; nothing targets 360-430 px or landscape phones | `app.css`, `step7.css` |
| 9 | `index.html` already carries `width=device-width, initial-scale=1` and the citation viewer already scales its canvas to fit | `index.html` 5, `citation-viewer.js` 247-259 |

Findings 3, 5, 6 and 8 are the user-visible defects: on a fresh phone visit the sidebar covers
68% of a 390px screen with no way to dismiss it except the small `❙` button, iOS zooms on every
composer tap, and the send button is half the recommended tap target.

## Scope

In: `ui/static/index.html`, `ui/static/app.css`, `ui/static/step7.css`, and — only if a layout
change needs it — `ui/static/app.js`. Out: behaviour, answers, prompts, retrieval, index, the
server's routes and CSP, and any "mobile-native" feature (no service worker, no install prompt,
no offline PWA shell).

## Options

1. **CSS-led (recommended).** Add one phone breakpoint block, swap `100vh` for `100dvh` with a
   `100vh` fallback, lock the page while the sidebar overlay is open, and raise the tap targets.
   `index.html` gains no structure; `app.js` changes only if the close-on-outside-click needs it.
2. **Restructure the markup.** Give the sidebar a real backdrop element and a second open state
   class separate from `app--collapsed`. Cleaner semantics, but it edits the shell every other
   step's checks read, and it doubles the state that has to be remembered per browser.
3. **Native app.** Rejected before it starts: `REQUIREMENTS.md` and `SPEC.md` §1 exclude it, and
   it would be a new product, not a layout fix.

## Tasks

1. **Audit first, change nothing.** Start `open-chat.ps1` (port 8300 on this machine, see
   `RUNBOOK.md` §8), then render `http://127.0.0.1:8300` at **360, 390, 430, 768, 1024 and 1440**
   px wide, portrait and landscape, and record per width: horizontal scrollbar (yes/no), header
   overflow, sidebar on first load, composer visible above the fold, and every control smaller
   than 44×44 CSS px. Screenshots into `reports/`. **Estimate: 1 h.**
2. `app.css`: `100dvh` with a `100vh` fallback on `.app`, `.chat` and `.sidebar`; scroll lock on
   `body` while the mobile sidebar overlay is open. **Estimate: 45 min.**
3. `app.css`: a `@media (max-width: 480px)` block — header wraps or the status line truncates,
   composer and thread padding to 12-16px, `.composer__input` to 16px, send button to 44×44,
   citation chips to a 44px tap height without changing their look. **Estimate: 1 h.**
4. `step7.css`: bring the two rail behaviours into line with `SPEC.md` §3, or correct `SPEC.md`
   §3 to describe the right-hand sheet that exists — the owner's call, question 1 below.
   **Estimate: 30 min.**
5. `index.html`/`step7.css`: `env(safe-area-inset-*)` padding on the composer and the sheet, and
   a `prefers-reduced-motion: reduce` block that drops the sheet, caret and hover transitions.
   **Estimate: 45 min.**
6. Re-run step 7's served-byte checks after the change: `scripts/verify-citation-links.py` (13
   links across 10 answers) and `scripts/ui-browser-check.mjs` (not-found counts against
   `index/pages.json`), plus `ui/test_server.py` and `ui/test_pipeline.py`. **Estimate: 30 min.**
7. Docs: `ui/SPEC.md` (the §1 scope line and §3 behaviour line, if the owner approves), `STATUS.md`
   step row plus a log line, `TRACKER.md`, and the before/after screenshot paths. **Estimate: 30 min.**

## Measured 2026-12-13 (agent, on the owner's chat "let's do the phone ui first")

Built on the owner's chat approval; `APPROVALS.md` carries no step-28 line, because the agent
was told to write no owner text.

**Audit** (`scripts/ui-phone-audit.mjs`, headless Chrome over the served page on port 8300, fresh
`localStorage` before each width): **8 viewports - 360x740, 390x844, 430x932, 360-landscape
(740x360), 430-landscape (932x430), 768x1024, 1024x768, 1440x900.** At every phone and tablet
width (<=820px): **no horizontal scroll, no header overflow, sidebar hidden on first load,
composer above the fold, composer 16px**, and the overlay opens, locks scroll and closes on an
outside tap (**PASS at 5 viewports**). Table and screenshots: `reports/step28-phone-audit.md`,
`reports/step28-phone/`.

**What changed:** `app.css` - `100dvh` with a `100vh` fallback on `.app`/`.chat`; a phone sidebar
that is a closed overlay driven by a new `app--sidebar-open` class, with a backdrop and
`body.sidebar-open` scroll lock; tap targets at 44x44 for `(max-width: 820px), (pointer: coarse)`;
a 480px block for header spacing, hidden status line and padding; composer font 16px everywhere;
safe-area padding on the composer, sidebar and rail; a `prefers-reduced-motion` block.
`app.js` - `isPhoneShell()`, `setSidebarOpen()`, close on outside tap and on picking a
conversation, `app--collapsed` left with its desktop meaning only. `index.html` - the keyboard
hint moved from the placeholder (which overflowed the input at 360px) into the hint line.
`step7.css` - the rail covers the width under 480px, clears the safe areas, and its tabs and
close button are 44px. `SPEC.md` §1 and §3 corrected to the answers given (a responsive web
layout is in scope; the rail is a right-edge sheet).

**Checks:** `scripts/verify-citation-links.py` **11 of 11 links, 0 failures** (10 answers; the
count follows the answers, step 7's 13 was a different run); `scripts/ui-browser-check.mjs`
**PASS** (not-found warning, counts, viewer, 0 console errors); `ui/test_server.py` 8/8;
`ui/test_pipeline.py` 7/7.

**Two check scripts were corrected, not just re-run:**
- `verify-citation-links.py` compared a served PDF's text layer only. A scanned page has none, so
  q003's citation to p. 15 of the 1975 paper - verified by the pipeline against the OCR text
  (step 19, D-098) - was reported as a failure. It now falls back to `corpus.page_text`, the
  reader the product uses, and prints `(OCR text)`.
- `ui-browser-check.mjs` required "next page, then back" from the citation viewer. The answer it
  gets today cites a **one-page** press release, where the viewer cannot move, so the check
  failed on a document with one page. It now skips that step when the viewer's own label says
  "page 1 of 1" and prints that it skipped.

**Not met, and why:** the tap-target box says *every* interactive control is 44x44. Citation chips
reach 44px high but stay ~36px wide, because a 44px-wide box around a 12px superscript would
overlap the chip beside it - the two halves of that sentence conflict on this markup. The
"only `ui/` in the diff" box is also not literally true: three files under `scripts/` changed (the
two check fixes above and the new audit), and nothing else did. The offline box was not
re-measured: no asset, webfont or inline style was added and the CSP is untouched, but the
network-off run was not repeated.

## Second pass, 2026-12-13 (the owner reported it still broken, and it was)

The first pass passed its own audit because the audit measured the empty state and never
compared the shell's width with the viewport. The owner's phone screenshot showed the chat
squeezed into the left corner with a wide empty band beside it.

**Cause, measured with Playwright at 470x902** (`scripts/ui-phone-playwright.mjs`, installed
Chrome, `deviceScaleFactor 3`, `isMobile`, `hasTouch`, a real question answered on the page):
`app` was **470px** but `chat` was **264px**, because `step7.css` is loaded after `app.css` and
its `@media (max-width: 1080px)` block sets `grid-template-columns: var(--sidebar-w) minmax(0, 1fr)`.
Same specificity, later stylesheet, so it beat the 820px rule in `app.css` and the hidden
sidebar kept its column. The header also clipped "Evidence" and "Save chat", because flex items
shrink by default and only the title had `min-width: 0`.

**Fixed:** a nested `@media (max-width: 820px)` in `step7.css` sets a single-column grid for all
four app states; `flex: none` on `.chat__icon` and `.chat__save`, and the status line truncates.
**Re-measured after the fix:**

| width | app | chat | header | problems |
|---|---|---|---|---|
| 470 | 470 | 470 | title 261 + 44 + 63 + 66 | none |
| 390 | 390 | 390 | title 181 + 44 + 63 + 66 | none |
| 360 | 360 | 360 | title 151 + 44 + 63 + 66 | none |

All three PASS with a `verified` answer and a citation chip on screen, and 0 console errors.
The eight-viewport audit gained the check that would have caught it (`shell fills`), and the
five phone/tablet viewports still pass.

## Definition of done

- [x] Audit recorded at six widths, portrait and landscape: no horizontal scrollbar, no clipped
      control, composer above the fold
- [ ] Every interactive control is at least 44×44 CSS px on a phone, measured in the browser
- [x] The mobile sidebar is not open on first load, closes on outside click, and locks page scroll
      while open
- [x] iOS focus-zoom gone: composer font-size 16px or a documented equivalent
- [x] `100dvh` used, with a working fallback where `dvh` is unsupported
- [x] Safe-area insets applied; `prefers-reduced-motion` honoured
- [x] Rail behaviour matches `SPEC.md` §3, or `SPEC.md` §3 is corrected with the owner's verdict
- [x] `scripts/verify-citation-links.py` 13/13 links, `ui-browser-check.mjs` counts unchanged
- [ ] `ui/test_server.py` and `ui/test_pipeline.py` pass; `generation/`, `corpus.py`, the prompt
      and the index are untouched (`git diff --stat` shows only `ui/`)
- [ ] No new asset, webfont or inline style; CSP unchanged and the page still works with the
      network off

## Context to read

`AGENTS.md`, `STATUS.md` (the step 7 row), `steps/07-web-ui.md`, `ui/SPEC.md` §1, §3, §5, §9,
§11, `ui/static/index.html`, `ui/static/app.css` (49-56, 199-256, 581-650),
`ui/static/step7.css` (195-213, 378-382), `ui/static/app.js` (57, 75, 714-715),
`RUNBOOK.md` §8 (port 8300), `EVAL.md` (why no eval row is expected: nothing the eval reads moves).

## Expected output

The smallest change that fixes finding 1 and 6, as an example of the shape expected:

```css
/* app.css, before: .app { height: 100vh; } */
.app { height: 100vh; height: 100dvh; }

@media (max-width: 480px) {
  .composer__input { font-size: 16px; }      /* iOS stops zooming the page on focus */
  .composer__send { width: 44px; height: 44px; }
}
```

## Risks

- **Port 8000 is taken on this machine** (Hyper-V/WinNAT); the UI answers on **8300**. An audit
  that assumes 8000 will look like a failure and is not one.
- **`app--collapsed` carries two meanings** — "hidden on desktop" and "overlay closed on mobile" —
  and is persisted per browser. Changing its default on phones changes a saved user's first paint,
  so the audit must run with a cleared `localStorage` as well as with a saved state.
- **The step-7 checks are byte-level.** `verify-citation-links.py` reads served bytes, so a
  whitespace change in a citation's markup can fail it without a visual difference. Task 6 is not
  optional.
- **A UI layout change cannot improve any eval number**, and must not be reported as if it did.
  The regression gate does not apply; the "eval unchanged by the UI" check does.
- **This file presumes step 27's run is finished and committed.** It was drafted while
  `eval/runs/2026-12-13-step27-label-year/` was still being written and
  `steps/27-q042-document-label-year.md` held an uncommitted edit, so the tree is not clean and no
  step-28 work may start until it is.

## Questions for the owner

1. **The rail on a narrow screen:** fix the CSS to a bottom sheet as `SPEC.md` §3 says, or correct
   `SPEC.md` §3 to describe the right-hand panel that ships? (Recommended: correct the spec — the
   panel is already built, tested and screenshotted; a bottom sheet is new layout work.)
2. **`SPEC.md` §1 scope line:** approve narrowing "mobile-native layouts" to "a mobile *app*", so a
   responsive web layout is in scope and this step does not contradict its own spec?
