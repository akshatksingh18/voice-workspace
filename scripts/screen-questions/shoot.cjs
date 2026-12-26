// Draws every section of screens.html to a PNG.
// node shoot.cjs <folder with playwright-core> <output folder> [display scale, 1]
const path = require("path");
const { chromium } = require(path.resolve(process.argv[2], "playwright-core"));
(async () => {
  const browser = await chromium.launch({ channel: "msedge" });
  const page = await browser.newPage({ viewport: { width: 800, height: 900 }, deviceScaleFactor: Number(process.argv[4] ?? 1) });
  await page.goto("file:///" + path.resolve(__dirname, "screens.html").replaceAll("\\", "/"));
  for (const part of await page.locator("section").all())
    await part.screenshot({
      path: path.join(process.argv[3], (await part.getAttribute("data-name")) + ".png"),
    });
  await browser.close();
})();
