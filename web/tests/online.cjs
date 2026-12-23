// Drives the website in docs/ at computer and phone size. Run: node web/tests/online.cjs [screenshot folder]
const assert = require("node:assert");
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");
const { chromium } = require("playwright");

const root = path.join(__dirname, "../../docs"), shots = process.argv[2];
const types = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".png": "image/png" };
const server = http.createServer((req, res) => {
  const file = path.join(root, req.url === "/" ? "index.html" : path.normalize(req.url));
  if (!file.startsWith(root) || !fs.existsSync(file)) return res.writeHead(404).end();
  res.writeHead(200, { "Content-Type": types[path.extname(file)] || "application/json" }).end(fs.readFileSync(file));
});

(async () => {
  await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
  const base = `http://127.0.0.1:${server.address().port}/`;
  const browser = await chromium.launch();
  for (const [name, viewport] of [["computer", { width: 1280, height: 800 }], ["phone", { width: 375, height: 740 }]]) {
    const phone = name === "phone";
    const page = await browser.newPage({ viewport, deviceScaleFactor: 2, hasTouch: phone });
    const errors = [], outside = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
    page.on("request", (r) => r.url().startsWith(base) || r.url().startsWith("data:") || outside.push(r.url()));
    const shot = (what) => shots && page.screenshot({ path: path.join(shots, `web-${name}-${what}.png`) });
    const fits = async () => assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${name}: page is too wide`);
    await page.goto(base);
    await page.waitForSelector("#dock-link");
    await fits();
    await shot("start");

    if (phone) await page.click("#icon-link");
    assert.match(await page.textContent("#result"), /Udaharan[\s\S]*Shak hai/);
    await page.fill("#url", "https://www.sbi.co.in/");
    await page.press("#url", "Enter");
    assert.match(await page.textContent("#result"), /Koi jaani-pehchani dikkat nahi mili/);
    await page.click("#to-qr");
    assert.ok(await page.isVisible("#qr-result img"));
    await shot("qr");
    fs.writeFileSync(path.join(shots || require("node:os").tmpdir(), "qr.txt"), await page.getAttribute("#qr-result img", "src"));
    await page.goBack();
    assert.ok(await page.evaluate(() => location.hash !== "#qr"), "Back leaves the QR app");
    await page.click("#dock-qr");
    await page.fill("#qr-url", "https://g00gle.com/login");
    await page.press("#qr-url", "Enter");
    assert.match(await page.textContent("#qr-result"), /nahi banaya gaya/);
    assert.equal(await page.locator("#qr-result img").count(), 0);

    await page.click("#dock-notes");
    await page.fill("#note-text", "Doodh lana\n<b>x</b>");
    await page.click("#note-new");
    await page.fill("#note-text", "Doosra note");
    await shot("notes");
    await page.reload();
    await page.waitForSelector("#dock-link.app");
    if (!(await page.isVisible("#app-notes"))) await page.click("#dock-notes");
    assert.deepEqual(await page.locator("#note-list button").allTextContents(), ["Doodh lana", "Doosra note"]);
    await page.click("#note-del");
    assert.equal(await page.locator("#note-list button").count(), 2, "one tap must not delete a note");
    await page.click("#note-del");
    assert.deepEqual(await page.locator("#note-list button").allTextContents(), ["Doosra note"]);

    await page.click("#dock-calc");
    for (const key of ["7", "×", "8", "="]) await page.click(`#keys button:text-is("${key}")`);
    assert.equal(await page.textContent("#calc-out"), "= 56");
    await page.fill("#calc-in", "2+");
    await page.click('#keys button:text-is("=")');
    assert.match(await page.textContent("#calc-out"), /adhoora/);
    await shot("calc");

    for (const lang of ["hi", "en"]) {
      await page.selectOption("#lang", lang);
      await fits();
    }
    await page.click("#dock-about");
    assert.match(await page.textContent("#app-about"), /not the full system/);
    await shot("about");
    if (!phone) {
      const before = await page.locator("#app-about").boundingBox();
      await page.mouse.move(before.x + 60, before.y + 20);
      await page.mouse.down();
      await page.mouse.move(before.x - 100, before.y + 60, { steps: 4 });
      await page.mouse.up();
      assert.equal(Math.round((await page.locator("#app-about").boundingBox()).x), Math.round(before.x - 160));
    }
    await page.click("#app-about .shut");
    assert.ok(!(await page.isVisible("#app-about")));
    assert.deepEqual(errors, []);
    assert.deepEqual(outside, [], "the page must not contact other sites");
    await page.close();
    console.log(`${name}: ok`);
  }
  await browser.close();
  server.close();
})().catch((e) => { console.error(e); process.exit(1); });
