// Live official Army acceptance runner. Uses the existing frontend Playwright dependency.
// Run from any directory; default input/output paths are relative to InfinityListBuilder.
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { createInterface } from "node:readline/promises";
import assert from "node:assert/strict";

const project = fileURLToPath(new URL("../../", import.meta.url));
const { values: opt } = parseArgs({ options: {
  input: { type: "string", default: path.join(project, ".snapshot", "army-its-audit.json") },
  output: { type: "string", default: path.join(project, ".snapshot", "official-its") },
  config: { type: "string" }, army: { type: "string", multiple: true },
  headless: { type: "boolean" }, review: { type: "boolean" },
  resume: { type: "boolean" }, timeout: { type: "string", default: "20000" },
  "self-test": { type: "boolean" }, help: { type: "boolean" }
}});
const defaults = {
  checkText: "(?:I\\.?\\s*T\\.?\\s*S\\.?\\s*Check|Check\\s+(?:I\\.?T\\.?S\\.?|Army|List))",
  generateText: "(?:Generate\\s+(?:Army\\s+)?Code|Army\\s+Code|Export\\s+Army\\s+Code)",
  passText: "^(?:your |the |this )?(?:army )?list is (?:a )?valid(?: I\\.?T\\.?S\\.? (?:army )?list| for I\\.?T\\.?S\\.?)?[.!]?$|^I\\.?T\\.?S\\.? check (?:passed|successful)[.!]?$",
  failText: "^(?:your |the |this )?(?:army )?list is (?:not valid|invalid)(?: for I\\.?T\\.?S\\.?)?[.!]?$|^I\\.?T\\.?S\\.? check failed[.!]?$",
  resultSelector: '[role="dialog"], [role="alert"], [aria-modal="true"], dialog[open]',
  versionSelector: null, pointsSelector: null, swcSelector: null, slotsSelector: null,
  checkSelector: null, generateSelector: null, codeSelector: null, dismissSelector: null,
  readySelector: null
};
const norm = s => String(s ?? "").replace(/\s+/g, " ").trim();
const rx = s => new RegExp(s, "i");
function official(url, requireList = false) {
  const u = new URL(url);
  return u.protocol === "https:" &&
    ["infinitytheuniverse.com", "www.infinitytheuniverse.com", "infinityuniverse.com", "www.infinityuniverse.com"].includes(u.hostname) &&
    (!requireList || u.pathname.startsWith("/army/list/")) &&
    !u.username && !u.password;
}
function codeValue(value) {
  let s = String(value ?? "").trim();
  try {
    if (s.includes("://")) {
      if (!official(s, true)) return null;
      s = new URL(s).pathname.slice("/army/list/".length);
    }
    s = decodeURIComponent(s);
    if (s.length < 12 || s.length > 32768 || s.length % 4 ||
        !/^[A-Za-z0-9+/]+={0,2}$/.test(s)) return null;
    const bytes = Buffer.from(s, "base64");
    return bytes.toString("base64") === s ? s : null;
  } catch { return null; }
}
function classify(text, cfg) {
  const lines = String(text).split(/\r?\n/).map(norm).filter(Boolean);
  const pass = lines.some(s => rx(cfg.passText).test(s));
  const fail = lines.some(s => rx(cfg.failText).test(s));
  return pass === fail ? null : pass ? "passed" : "failed";
}
function numberValue(s) {
  // Selector should point to a single total, e.g. "295", "295 / 300", "SWC: 5.5 / 6".
  const m = norm(s).match(/^(?:(?:points?|pts?|swc|slots?|troopers?|models?)\s*:?\s*)?(-?\d+(?:[.,]\d+)?)(?:\s*\/\s*\d+(?:[.,]\d+)?)?$/i);
  return m ? Number(m[1].replace(",", ".")) : null;
}
function matchingTotals(observed, row) {
  return observed.points !== null && observed.swc !== null && observed.slots !== null &&
    observed.points === Number(row.points) && observed.swc === Number(row.swc_spent) &&
    observed.slots === Number(row.slots);
}
function identity(row, saved) {
  return row.army_id === saved.army_id && row.code === saved.candidate_code && row.snapshot === saved.snapshot;
}
async function readJSON(file) { return JSON.parse(await fs.readFile(file, "utf8")); }
async function saveJSON(file, data) {
  const tmp = file + ".tmp";
  await fs.writeFile(tmp, JSON.stringify(data, null, 2) + "\n", "utf8");
  await fs.rename(tmp, file);
}
async function visibleText(locator) {
  const values = [];
  for (const el of await locator.all()) {
    if (await el.isVisible()) {
      const text = await el.evaluate(e => {
        if (e instanceof HTMLInputElement || e instanceof HTMLTextAreaElement) return e.value;
        return e.innerText ?? e.textContent ?? "";
      });
      if (norm(text)) values.push(text);
    }
  }
  return values;
}
async function singleText(page, selector) {
  if (!selector) return null;
  const vals = await visibleText(page.locator(selector));
  return vals.length === 1 ? norm(vals[0]) : null;
}
async function waitFor(fn, timeout) {
  const deadline = Date.now() + timeout;
  do {
    const value = await fn();
    if (value) return value;
    await new Promise(r => setTimeout(r, 250));
  } while (Date.now() < deadline);
  return null;
}
async function uniqueVisible(locator) {
  const visible = [];
  for (const el of await locator.all()) if (await el.isVisible()) visible.push(el);
  return visible.length === 1 ? visible[0] : null;
}
async function control(page, selector, label, timeout) {
  return waitFor(async () => {
    if (selector) return uniqueVisible(page.locator(selector));
    const re = rx("^(?:" + label + ")$");
    const found = await uniqueVisible(page.getByRole("button", { name: re }));
    if (found) return found;
    // Tooltip/icon buttons sometimes expose only title or aria-label.
    const candidates = page.locator("[title], [aria-label], [data-tooltip], [data-tooltip-content], [data-original-title], [mattooltip]").filter({ visible: true });
    const matches = [];
    for (const el of await candidates.all()) {
      const attrs = await el.evaluate(e => ["title", "aria-label", "data-tooltip", "data-tooltip-content", "data-original-title", "mattooltip"].map(a => e.getAttribute(a)));
      if (attrs.some(a => a && re.test(norm(a)))) matches.push(el);
    }
    if (matches.length === 1) return matches[0];
    const textControl = await uniqueVisible(page.getByText(re, { exact: true }));
    if (textControl) return textControl;
    return null;
  }, timeout);
}
async function assertOfficial(page) {
  if (!official(page.url())) throw Error("Unexpected navigation: " + page.url());
}
async function capture(page, dir, name) {
  // Preserve DOM and a compact control inventory for automatic-run diagnostics.
  const html = await page.content().catch(() => "");
  await fs.writeFile(path.join(dir, name + ".html"), html, "utf8");
  const controls = await page.locator('button, a, [role="button"], [title], [aria-label], [data-tooltip], input, textarea').evaluateAll(elements =>
    elements.filter(e => e.getClientRects().length && getComputedStyle(e).visibility !== "hidden").map(e => ({
      tag: e.tagName, text: (e.innerText || "").trim().slice(0, 300),
      title: e.getAttribute("title"), ariaLabel: e.getAttribute("aria-label"),
      tooltip: e.getAttribute("data-tooltip"), id: e.id, className: e.getAttribute("class"),
      placeholder: e.getAttribute("placeholder"), role: e.getAttribute("role")
    }))).catch(() => []);
  await saveJSON(path.join(dir, name + "-controls.json"), controls);
  await page.screenshot({ path: path.join(dir, name + ".png"), fullPage: true }).catch(() => {});
  const text = await page.locator("body").innerText({ timeout: 3000 }).catch(() => "");
  await fs.writeFile(path.join(dir, name + ".txt"), text, "utf8");
  return text;
}
async function ready(page, row, cfg, timeout) {
  return waitFor(async () => {
    if (!official(page.url())) return null;
    if (cfg.readySelector) {
      const v = await singleText(page, cfg.readySelector);
      return v === row.name;
    }
    // The candidate name must be visible, not merely contained in the URL.
    const visible = await page.getByText(row.name, { exact: true }).all();
    for (const el of visible) if (await el.isVisible()) return true;
    for (const el of await page.locator("input, textarea").all())
      if (await el.isVisible() && await el.inputValue() === row.name) return true;
    return null;
  }, timeout);
}
// Only explicit, unambiguous labeled values are accepted; expected values
// are never used to choose a matching number from the page.
function inferTotal(lines, label) {
  const matches = [];
  for (let i = 0; i < lines.length; i++) {
    const line = norm(lines[i]);
    const forward = line.match(new RegExp("^(?:" + label + ")\\s*:?\\s*(.+)$", "i"));
    const reverse = line.match(new RegExp("^(-?\\d+(?:[.,]\\d+)?(?:\\s*/\\s*\\d+(?:[.,]\\d+)?)?)\\s+(?:" + label + ")$", "i"));
    let value = forward ? numberValue(forward[1]) : reverse ? numberValue(reverse[1]) : null;
    if (value === null && new RegExp("^(?:" + label + ")\\s*:?$", "i").test(line))
      value = numberValue(lines[i + 1]);
    if (value !== null) matches.push(value);
  }
  const unique = [...new Set(matches)];
  return unique.length === 1 ? unique[0] : null;
}
async function observedTotals(page, cfg) {
  const lines = (await page.locator("body").innerText()).split(/\r?\n/).map(norm).filter(Boolean);
  const labels = await page.locator("[title], [aria-label]").evaluateAll(elements =>
    elements.filter(e => e.getClientRects().length).flatMap(e => {
      const text = (e.innerText || "").trim();
      return ["title", "aria-label"].map(a => e.getAttribute(a)).filter(Boolean).map(a => a + " " + text);
    }));
  const source = [...lines, ...labels];
  const read = async (selector, label) => selector
    ? numberValue(await singleText(page, selector)) : inferTotal(source, label);
  return {
    points: await read(cfg.pointsSelector, "total points|army points|points|pts"),
    swc: await read(cfg.swcSelector, "total swc|swc"),
    slots: await read(cfg.slotsSelector, "total (?:slots|troopers|models)|army (?:slots|troopers)|slots|troopers")
  };
}
function freshLines(before, after) {
  const old = new Set(String(before).split(/\r?\n/).map(norm).filter(Boolean));
  return String(after).split(/\r?\n/).map(norm).filter(s => s && !old.has(s)).join("\n");
}
async function clipboard(page, action, value) {
  try {
    return await page.evaluate(async ({ action, value }) => {
      if (action === "clear") { await navigator.clipboard.writeText(value); return true; }
      return navigator.clipboard.readText();
    }, { action, value });
  } catch { return null; }
}
async function generatedCode(page, cfg, timeout) {
  const button = await control(page, cfg.generateSelector, cfg.generateText, timeout);
  if (!button) return null;
  const fields = cfg.codeSelector || 'input, textarea, [contenteditable="true"], code, pre';
  const before = new Set(await visibleText(page.locator(fields)));
  // Never consume stale clipboard data: require successful clearing before reading.
  const cleared = await clipboard(page, "clear", "");
  await button.click({ timeout });
  await assertOfficial(page);
  let copied = false;
  return waitFor(async () => {
    const fresh = (await visibleText(page.locator(fields))).filter(v => !before.has(v));
    if (cleared) fresh.push(await clipboard(page, "read"));
    const codes = [...new Set(fresh.map(codeValue).filter(Boolean))];
    if (codes.length === 1) return codes[0];
    if (cleared && !copied) {
      const copy = await uniqueVisible(page.getByRole("button", { name: /^(copy|copy code|copy army code|copy to clipboard)$/i }));
      if (copy) { copied = true; await copy.click({ timeout: 3000 }); }
    }
    return null;
  }, timeout);
}
async function reviewResult(rl, page, row, auto, version, totals, resultText, returned) {
  console.log("\nExpected " + row.name + ": " + row.points + " points / " + row.swc_spent + " SWC / " + row.slots + " slots");
  console.log("Inspect the official browser. If necessary run I.T.S. Check manually; compare the roster and totals.");
  console.log("Detected result: " + (auto || "unknown") + "; totals: " + JSON.stringify(totals));
  if (resultText) console.log("Official result text: " + resultText);
  const answer = norm(await rl.question("Observed I.T.S. result [p=pass, f=fail, d=discrepancy, s=skip]: ")).toLowerCase();
  if (answer === "d") throw Error("Operator reported official roster/totals discrepancy.");
  if (!["p", "f"].includes(answer)) return null;
  if (norm(await rl.question("Candidate roster/name and totals match the audit JSON? [y/N]: ")).toLowerCase() !== "y")
    throw Error("Official roster/totals not confirmed.");
  version = norm(await rl.question("Observed Army version" + (version ? " [" + version + "]" : "") + ": ")) || version;
  if (!version) return null;
  if (answer === "p" && !returned) {
    console.log("Generate a NEW Army code in the official interface (do not reuse the candidate).");
    returned = codeValue(await rl.question("Paste the newly generated code or link: "));
    if (!returned) return null;
  }
  const notes = norm(await rl.question("Observed result / warnings (optional): "));
  return { result: answer === "p" ? "passed" : "failed", version, returned,
    notes: [resultText, notes, "Operator confirmed displayed roster and totals."].filter(Boolean).join(" | ") };
}
async function runOne(browser, row, cfg, timeout, dir, rl) {
  const context = await browser.newContext({ locale: "en-US", viewport: { width: 1600, height: 1000 } });
  for (const host of ["https://infinitytheuniverse.com", "https://infinityuniverse.com", "https://www.infinitytheuniverse.com", "https://www.infinityuniverse.com"])
    await context.grantPermissions(["clipboard-read", "clipboard-write"], { origin: host }).catch(() => {});
  const page = await context.newPage();
  try {
    if (!official(row.url, true) || codeValue(row.url) !== codeValue(row.code) || !codeValue(row.code))
      throw Error("Candidate URL and code do not match.");
    await page.goto(row.url, { waitUntil: "domcontentloaded", timeout });
    await assertOfficial(page);
    if (!await ready(page, row, cfg, timeout)) {
      if (!rl || norm(await rl.question("Candidate name not detected. Load exact " + row.name + " in browser; continue? [y/N]: ")).toLowerCase() !== "y")
        throw Error("Candidate name not confirmed.");
    }
    const rosterText = await capture(page, dir, "01-roster");
    const totals = await observedTotals(page, cfg);
    let version = await singleText(page, cfg.versionSelector);
    if (!version) version = rosterText.match(/(?:\bArmy\s+version|\bVersion)\s*:?\s*(v?\d+\.\d+\.\d+(?:\.\d+)?)/i)?.[1] || null;
    let auto = null, resultText = "", returned = null;
    let dialogText = "";
    page.on("dialog", async dialog => { dialogText = dialog.message(); await dialog.dismiss().catch(() => {}); });
    const before = new Set(await visibleText(page.locator(cfg.resultSelector)));
    const check = await control(page, cfg.checkSelector, cfg.checkText, timeout);
    if (check) {
      await check.click({ timeout });
      await assertOfficial(page);
      const fresh = await waitFor(async () => {
        const texts = (await visibleText(page.locator(cfg.resultSelector))).filter(t => !before.has(t));
        // Some Army builds use custom overlays or a native browser alert.
        const delta = freshLines(rosterText, await page.locator("body").innerText());
        const candidates = [...texts, delta, dialogText].filter(t => classify(t, cfg));
        const outcomes = [...new Set(candidates.map(t => classify(t, cfg)))];
        return outcomes.length === 1 ? candidates.join("\n") : null;
      }, timeout);
      resultText = fresh || [...(await visibleText(page.locator(cfg.resultSelector))).filter(t => !before.has(t)),
        freshLines(rosterText, await page.locator("body").innerText()), dialogText].filter(Boolean).join("\n");
      auto = classify(fresh || "", cfg);
    }
    await capture(page, dir, "02-its");
    if (auto === "passed") {
      if (cfg.dismissSelector) {
        const close = await uniqueVisible(page.locator(cfg.dismissSelector));
        if (close) await close.click({ timeout });
      } else {
        const close = await uniqueVisible(page.getByRole("button", { name: /^(close|ok|accept)$/i }));
        if (close) await close.click({ timeout });
      }
      returned = await generatedCode(page, cfg, timeout);
      await capture(page, dir, "03-generated-code");
    }
    let observed;
    if (auto && version && matchingTotals(totals, row) && (auto === "failed" || returned)) {
      observed = { result: auto, version, returned,
        notes: "Official result: " + norm(resultText) + " | Observed totals: " + JSON.stringify(totals) };
    } else if (rl) {
      observed = await reviewResult(rl, page, row, auto, version, totals, resultText, returned);
      await capture(page, dir, "04-review");
    }
    if (!observed) return { status: "unresolved",
      reason: !check ? "I.T.S. control not detected" : !auto ? "Explicit I.T.S. outcome not detected" :
        !version ? "Official version not detected" : !matchingTotals(totals, row) ? "Displayed totals missing or different" : "Fresh generated Army code not detected",
      official_result: auto, resultText, totals, version, returned_code: returned,
      expected_totals: { points: row.points, swc: row.swc_spent, slots: row.slots } };
    await assertOfficial(page);
    return { status: "observed", evidence: {
      army_id: row.army_id, candidate_code: row.code, snapshot: row.snapshot,
      result: observed.result, checked_on: new Date().toISOString().slice(0, 10),
      army_version: observed.version, notes: observed.notes,
      ...(observed.returned ? { returned_code: observed.returned } : {})
    }};
  } catch (err) {
    await capture(page, dir, "99-error").catch(() => {});
    return { status: "unresolved", reason: String(err.message || err) };
  } finally { await context.close(); }
}
function selfTest() {
  assert.equal(classify("I.T.S. Check passed.", defaults), "passed");
  assert.equal(classify("Your list is not valid.", defaults), "failed");
  assert.equal(classify("I.T.S. Check", defaults), null);
  assert.equal(classify("List is valid.\nList is invalid.", defaults), null);
  assert.equal(classify("List is valid if you add a Lieutenant.", defaults), null);
  assert.equal(numberValue("SWC: 5,5 / 6"), 5.5);
  assert.equal(numberValue("295 300"), null);
  assert.equal(inferTotal(["Points", "295 / 300"], "points"), 295);
  assert.equal(inferTotal(["SWC: 5.5 / 6"], "swc"), 5.5);
  assert.equal(inferTotal(["Points: 295", "Points: 23"], "points"), null);
  assert.equal(inferTotal(["13 troopers"], "troopers"), 13);
  assert.equal(freshLines("old\nI.T.S. Check", "old\nI.T.S. Check\nList is valid."), "List is valid.");
  const c = Buffer.from("example test code").toString("base64");
  assert.equal(codeValue("https://infinitytheuniverse.com/army/list/" + encodeURIComponent(c)), c);
  assert.equal(codeValue("https://example.com/army/list/" + c), null);
  assert.equal(matchingTotals({points: 295, swc: 5.5, slots: 13}, {points: 295, swc_spent: "5.5", slots: 13}), true);
  assert.equal(matchingTotals({points: 295, swc: 5.5, slots: null}, {points: 295, swc_spent: "5.5", slots: 13}), false);
  assert.equal(identity({army_id: 101, code: "x", snapshot: "a"}, {army_id: 101, candidate_code: "x", snapshot: "b"}), false);
  console.log("Official ITS runner helper tests passed.");
}
async function main() {
  if (opt["self-test"]) { selfTest(); return; }
  if (opt.help) {
    console.log("node frontend/scripts/official-its-audit.mjs [--army 103] [--review | --headless] [--resume] [--config selectors.json] [--input file] [--output dir] [--timeout ms] [--self-test]");
    return;
  }
  if (opt.review && (opt.headless || !process.stdin.isTTY)) throw Error("--review needs a visible browser and interactive terminal.");
  const timeout = Number(opt.timeout);
  if (!Number.isFinite(timeout) || timeout < 1000) throw Error("Invalid --timeout.");
  const cfg = { ...defaults, ...(opt.config ? await readJSON(opt.config) : {}) };
  for (const name of ["checkText", "generateText", "passText", "failText"]) rx(cfg[name]);
  const all = await readJSON(opt.input);
  if (!Array.isArray(all) || !all.length || new Set(all.map(r => r.army_id)).size !== all.length)
    throw Error("Expected a nonempty audit queue with unique army IDs.");
  const rows = all.filter(r => !opt.army || opt.army.includes(String(r.army_id)));
  if (!rows.length || (opt.army && opt.army.some(id => !rows.some(r => String(r.army_id) === id))))
    throw Error("Unknown army ID.");
  await fs.mkdir(opt.output, { recursive: true });
  const evidenceFile = path.join(opt.output, "evidence.json");
  const reportFile = path.join(opt.output, "results.json");
  let previous = [];
  try { previous = await readJSON(evidenceFile); } catch (err) { if (err.code !== "ENOENT") throw err; }
  if (previous.length && !opt.resume) throw Error("Evidence already exists. Use --resume or a new --output directory.");
  const evidence = previous.filter(e => all.some(row => row.local_roundtrip === "passed" && identity(row, e)));
  let priorReport = [];
  if (opt.resume) { try { priorReport = await readJSON(reportFile); } catch (err) { if (err.code !== "ENOENT") throw err; } }
  const report = [];
  // Use the dependency already installed by frontend npm ci.
  const { chromium } = await import("@playwright/test");
  const browser = await chromium.launch({ headless: Boolean(opt.headless) });
  const rl = opt.review ? createInterface({ input: process.stdin, output: process.stdout }) : null;
  try {
    for (const row of rows) {
      let result;
      if (row.local_roundtrip !== "passed") result = { status: "local-failure", reason: row.error };
      else if (opt.resume && evidence.some(e => identity(row, e))) result = { status: "resumed", evidence: evidence.find(e => identity(row, e)) };
      else {
        const dir = path.join(opt.output, String(row.army_id));
        await fs.mkdir(dir, { recursive: true });
        console.log("Checking " + row.army_id + " " + row.army);
        result = await runOne(browser, row, cfg, timeout, dir, rl);
        if (result.evidence) evidence.push(result.evidence);
        await new Promise(r => setTimeout(r, 750));
      }
      report.push({ army_id: row.army_id, army: row.army, snapshot: row.snapshot, candidate_code: row.code, ...result });
      await saveJSON(evidenceFile, evidence);
      await saveJSON(reportFile, [...priorReport.filter(old => !report.some(current => current.army_id === old.army_id) && all.some(candidate => identity(candidate, old))), ...report].sort((a,b) => a.army_id - b.army_id));
      console.log(row.army + ": " + result.status + (result.evidence ? " / " + result.evidence.result : " / " + (result.reason || "")));
    }
  } finally { rl?.close(); await browser.close(); }
  const passed = report.filter(r => r.evidence?.result === "passed").length;
  const failed = report.filter(r => r.evidence?.result === "failed").length;
  console.log("Observed " + passed + " pass, " + failed + " fail, " + (report.length - passed - failed) + " unresolved/local failures of " + report.length);
  console.log("Run backend.army_audit --evidence " + evidenceFile + " to reconcile regenerated codes. No observed pass is final until reconciliation.");
  if (passed !== report.length) process.exitCode = 1;
}
main().catch(err => { console.error(err); process.exitCode = 1; });
