import assert from "node:assert/strict";
import { chromium } from "playwright";
const browser = await chromium.launch({ channel: "chrome" });
try {
  const page = await browser.newPage({ reducedMotion: "reduce" });
  page.setDefaultTimeout(8000);
  const click = (name) =>
    page.getByRole("button", { name, exact: true }).click();
  const see = (text) => page.getByText(text, { exact: true }).waitFor();
  const state = () =>
    page.evaluate(
      async () => (await (await fetch("/api/session")).json()).incident,
    );
  const review = async (button) => {
    await click("View approval");
    await page.getByLabel(/Reviewer passcode/).fill("review-85");
    await click(button);
  };
  await page.goto("http://localhost:8787/");
  await click("Start recall");
  await review("Approve credit");
  await see("Resolved");
  const original = await state();
  assert.equal(original.rows[2].state.credit, "issued");
  await click("Reset");
  await see("Start recall");
  assert.equal(await state(), null);
  await click("Start recall");
  await see("Needs review");
  const before = await state();
  assert.notEqual(before.id, original.id);
  await review("Decline");
  await see("Escalated");
  await click("View outcome");
  await see("Credit declined");
  await see("Draft cancelled");
  await see("Similar draft unchanged");
  await see("Shipment dispatched");
  await click("Refresh");
  await page
    .getByRole("button", { name: "Refresh", disabled: false })
    .waitFor();
  await page.reload();
  await click("Open incident");
  await see("Escalated");
  const after = await state();
  assert.equal(after.id, before.id);
  assert.equal(after.closed, false);
  assert.equal(after.rows[2].state.credit, "declined");
  assert.deepEqual(
    after.events.filter((x) => x.event.review).map((x) => x.event.review),
    ["declined"],
  );
  const receipts = (i) => i.rows.flatMap((row) => row.receipts);
  console.log(
    after.id.slice(0, 10),
    "declined, escalated, audit persisted",
    receipts(after).map((r) => [r.status, r.revision]),
  );
  assert.equal(receipts(after).length, 2);
  for (const [j, r] of receipts(after).entries()) {
    const previous = receipts(before)[j];
    assert.equal(r.status, "needs_human");
    assert.ok(
      r.revision > previous.revision,
      "decline must advance receipt revision",
    );
    assert.notEqual(r.evidence, previous.evidence);
    assert.notEqual(r.signature, previous.signature);
  }
  assert.equal(after.events.filter((x) => x.event.receipt).length, 2);
  await click("Audit log");
  await page.getByText(/logistics · Credit declined/i).waitFor();
  console.log("Both receipts updated once and decline visible in audit");
  await click("Command centre");
  await click("Start new recall");
  await see("Needs review");
  const fresh = await state();
  assert.notEqual(fresh.id, after.id);
  assert.equal(fresh.rows[2].state.credit, "pending");
  await click("View approval");
  await click("Decline");
  await page.getByText(/No decision recorded/).waitFor();
  assert.equal((await state()).rows[2].state.credit, "pending");
  await page.getByLabel(/Reviewer passcode/).fill("review-85");
  await click("Decline");
  await see("Escalated");
  assert.equal((await state()).rows[2].state.credit, "declined");
  console.log("New case, denied attempt and corrected reviewer retry passed");
} finally {
  await browser.close();
}
