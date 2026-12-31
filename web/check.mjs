import { chromium } from "playwright";
import axe from "axe-core";
import assert from "node:assert/strict";
import fs from "node:fs";
fs.mkdirSync("reports", { recursive: true });
const browser = await chromium.launch({ channel: "chrome" });
const issues = [];
try {
  for (const width of [1280, 360, 768, 1920]) {
    const page = await browser.newPage({
      viewport: { width, height: 900 },
      reducedMotion: "reduce",
    });
    page.setDefaultTimeout(12000);
    page.on("pageerror", (e) => issues.push(e.message));
    const click = (name) =>
      page.getByRole("button", { name, exact: true }).click();
    const check = async (view) => {
      await page.evaluate(() => document.fonts.ready);
      if (
        await page.evaluate(
          () => document.documentElement.scrollWidth > innerWidth,
        )
      )
        issues.push([width, view, "overflow"]);
      await page.screenshot({
        path: "reports/" + view + width + ".png",
        fullPage: true,
      });
      const bad = await page.evaluate(() =>
        window.axe
          .run()
          .then((r) =>
            r.violations
              .filter((v) => ["serious", "critical"].includes(v.impact))
              .map((v) => [v.id, v.nodes[0].target]),
          ),
      );
      if (bad.length) issues.push([width, view, bad]);
    };
    await page.goto("http://localhost:8787/");
    await page.evaluate(axe.source);
    await page.waitForSelector("button.primary:enabled");
    await check("home");
    await click("Start recall");
    await page.getByText("View approval").waitFor();
    await page.getByText("5 / 5", { exact: true }).waitFor();
    await check("graph");
    await click("View approval");
    await check("approve");
    await page.getByLabel(/Reviewer passcode/).fill("review-85");
    await click("Approve credit");
    await page.getByText("Resolved", { exact: true }).waitFor();
    await click("View outcome");
    await check("closed");
    if (width === 1280) {
      for (const p of [
        "Timeline",
        "Evidence",
        "Audit log",
        "Guided demo",
        "Experiments",
        "Attack lab",
      ]) {
        await click(p);
        await page.waitForTimeout(450);
        await check(p.replace(" ", ""));
      }
      for (const kind of ["forged", "replayed", "injected"]) {
        await click("Test " + kind);
        await page.getByText(new RegExp(kind + " .*Blocked")).waitFor();
      }
    }
    await click("Reset");
    await page.getByText("Start recall").waitFor();
    await page.close();
    console.log("complete", width);
  }
  assert.deepEqual(issues, []);
} finally {
  console.log(JSON.stringify(issues));
  await browser.close();
}
