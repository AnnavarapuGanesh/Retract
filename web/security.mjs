import assert from "node:assert/strict";
import { chromium } from "playwright";
const browser = await chromium.launch({ channel: "chrome" });
try {
  const [a, b] = await Promise.all([browser.newPage(), browser.newPage()]);
  for (const page of [a, b]) await page.goto("http://localhost:8787/");
  const state = (p) =>
    p.evaluate(async () => (await fetch("/api/session")).json());
  const send = (p, body, csrf) =>
    p.evaluate(
      async ([body, csrf]) => {
        const response = await fetch("/api/command", {
          method: "POST",
          headers: { "content-type": "application/json", "x-csrf": csrf },
          body: JSON.stringify(body),
        });
        return response.status;
      },
      [body, csrf],
    );
  const user = await state(a),
    other = await state(b);
  assert.notEqual(user.csrf, other.csrf);
  assert.equal(await send(b, { action: "start" }, user.csrf), 403);
  assert.equal(
    await send(
      a,
      { action: "start", url: "https://example.invalid" },
      user.csrf,
    ),
    422,
  );
  assert.equal(await send(a, { action: "start" }, user.csrf), 200);
  assert.equal((await state(b)).incident, null);
  const plan = (await state(a)).incident.rows[2].plan;
  assert.equal(await send(a, { action: "approve", plan }, user.csrf), 403);
  assert.equal(
    await send(
      b,
      { action: "approve", plan, passcode: "review-85" },
      other.csrf,
    ),
    409,
  );
  assert.equal(
    await send(
      a,
      { action: "decline", plan, passcode: "review-85" },
      user.csrf,
    ),
    200,
  );
  assert.equal((await state(a)).incident.closed, false);
  console.log(
    "Session, CSRF, role, fixed destinations and rejection checks passed",
  );
} finally {
  await browser.close();
}
