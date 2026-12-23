// Browser test. Start e2e_server.py first, then: node web/tests/e2e.cjs [screenshot folder]
const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const shots = process.argv[2];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  page.setDefaultTimeout(5000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("dialog", (d) => { errors.push("alert ran"); d.dismiss(); });
  const shot = (name) => shots && page.screenshot({ path: `${shots}/${name}.png` });
  const noOverflow = async () =>
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "page is too wide");

  // Without the private link the page explains what to do.
  await page.goto("http://127.0.0.1:8801/");
  await page.locator("#problem").waitFor();

  await page.goto("about:blank");
  await page.goto("http://127.0.0.1:8801/#app.ui");
  assert.equal(new URL(page.url()).hash, "", "keys stay in the address bar");

  // The server may still hold settings from an earlier run.
  await page.click("#tab-set");
  await page.locator("[name=mode]:checked").waitFor();
  await page.check("[value=local_only]");
  await page.click("#tab-link");

  // Links
  await page.fill("#url", "http://sbi-kyc-update.xyz/verify");
  await page.click("#link-form [type=submit]");
  await page.locator(".card.suspicious").waitFor();
  await page.getByText("'sbi' ka naam use karta hai").waitFor();
  await noOverflow();
  const box = await page.locator("#lang").boundingBox();
  assert.ok(box.x + box.width <= 382, "language box is cut off");
  await shot("1-link");
  await page.click("#qr");
  await page.waitForFunction(() => document.querySelector("#result").textContent.includes("QR"));
  assert.equal(await page.locator(".qr").count(), 0, "QR made for a bad link");
  await page.fill("#url", "https://example.com");
  await page.click("#qr");
  await page.waitForFunction(() => document.querySelector(".qr")?.naturalWidth > 0);
  await shot("2-qr");

  // Documents
  await page.click("#tab-docs");
  await page.setInputFiles("#file", { name: "exam.txt", mimeType: "text/plain", buffer: Buffer.from("Exam date is 5 May") });
  await page.getByText("exam.txt").waitFor();
  await page.setInputFiles("#file", { name: "photo.txt", mimeType: "text/plain", buffer: Buffer.from([0xff, 0xd8, 0]) });
  await page.locator("#problem", { hasText: "photo.txt" }).waitFor();

  // Local chat with a source; model output must stay plain text.
  await page.click("#tab-ai");
  await page.check("#use-docs");
  await page.fill("#ask", "exam date?");
  await page.click("#send");
  await page.locator(".msg", { hasText: "local-test received: exam date?" }).waitFor();
  await page.locator(".meta", { hasText: "[1] exam.txt" }).waitFor();
  assert.equal(await page.locator("#chat img").count(), 0, "model output became HTML");
  assert.ok(await page.locator("#cloud-row").isHidden(), "cloud offered in local mode");
  await shot("3-ai");

  // Private document is refused for cloud
  await page.click("#tab-set");
  await page.check("[value=ask]");
  await shot("4-settings");
  await page.click("#tab-ai");
  await page.locator("#cloud").check();
  await page.fill("#ask", "exam date?");
  await page.click("#send");
  await page.locator(".msg.err", { hasText: "exam.txt" }).waitFor();

  // Approval: deny first, then allow
  await page.uncheck("#use-docs");
  await page.fill("#ask", "My number is 9876543210");
  await page.click("#send");
  await page.locator("#approval[open]").waitFor();
  const body = await page.locator("#ap-body").textContent();
  assert.ok(body.includes("[PHONE]") && !body.includes("9876543210"));
  await noOverflow();
  await shot("5-approval");
  await page.click("#ap-no");
  await page.waitForFunction(() => document.querySelectorAll(".msg.err").length === 2);
  assert.equal(await page.locator(".msg", { hasText: "cloud-test received" }).count(), 0);
  await page.click("#send");
  await page.locator("#approval[open]").waitFor();
  await page.click("#ap-yes");
  await page.locator(".msg", { hasText: "cloud-test received: My number is [PHONE]" }).waitFor();

  // Languages and desktop size
  await page.selectOption("#lang", "hi");
  await page.click("#tab-link");
  await page.getByRole("heading", { name: "लिंक खोलने से पहले जाँचें" }).waitFor();
  await page.setViewportSize({ width: 1200, height: 800 });
  await noOverflow();
  await shot("6-hindi-desktop");

  assert.deepEqual(errors, []);
  await browser.close();
  console.log("browser test passed");
})().catch((e) => { console.error(e); process.exit(1); });
