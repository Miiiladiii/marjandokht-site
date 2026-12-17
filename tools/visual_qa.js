// Visual QA: drives headless Chrome over CDP, takes screenshots of key screens on desktop + mobile.
// Usage: node tools/visual_qa.js <outDir> [siteUrl]
const { spawn } = require("child_process"), fs = require("fs"), path = require("path");
const out = process.argv[2], SITE = process.argv[3] || "https://atremashadi.ir/";
fs.mkdirSync(out, { recursive: true });
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", PORT = 9333 + Math.floor(Math.random() * 500);
const prof = fs.mkdtempSync(path.join(require("os").tmpdir(), "vqa-"));
const ch = spawn(CHROME, ["--headless=new", "--disable-gpu", `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, "--no-first-run", "about:blank"], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function ws() {
  for (let i = 0; i < 50; i++) { try { const t = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json(); const p = t.find(x => x.type === "page"); if (p) return p.webSocketDebuggerUrl; } catch (_) {} await sleep(200); }
  throw new Error("no chrome");
}
(async () => {
  const sock = new WebSocket(await ws()); await new Promise(r => sock.onopen = r);
  let id = 0; const pend = {}; sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend[d.id]) pend[d.id](d); };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pend[i] = r; sock.send(JSON.stringify({ id: i, method, params })); });
  const ev = async js => (await send("Runtime.evaluate", { expression: js, awaitPromise: true, returnByValue: true })).result.result.value;
  const shot = async name => { const r = await send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(path.join(out, name + ".png"), Buffer.from(r.result.data, "base64")); };
  const report = {}; await send("Network.enable"); const failed=[]; sock.addEventListener("message",m=>{const d=JSON.parse(m.data);if(d.method==="Network.loadingFailed")failed.push(d.params.errorText);if(d.method==="Network.responseReceived"&&d.params.response.status>=400)failed.push(d.params.response.status+" "+d.params.response.url)});
  for (const dev of [{ n: "m", w: 390, h: 844, mob: true }, { n: "d", w: 1440, h: 800, mob: false }]) {
    await send("Emulation.setDeviceMetricsOverride", { width: dev.w, height: dev.h, deviceScaleFactor: 1, mobile: dev.mob });
    await send("Page.enable");
    await send("Page.navigate", { url: SITE + "?q=" + Date.now() }); await sleep(6000);
    report[dev.n + "_overflowX"] = await ev("document.documentElement.scrollWidth - document.documentElement.clientWidth");
    report[dev.n + "_cards"] = await ev("document.querySelectorAll('.card').length");
    report[dev.n + "_aboutP"] = await ev("document.querySelectorAll('#about p').length");
    await shot(dev.n + "1-top");
    for (const [k, y] of [["2", 800], ["3", 1800]]) { await ev(`window.scrollTo(0,${y})`); await sleep(1500); await shot(dev.n + k + "-scroll"); }
    await ev("window.scrollTo(0,document.body.scrollHeight)"); await sleep(1500); await shot(dev.n + "4-bottom");
    report[dev.n + "_brokenImgs"] = await ev("[...document.images].filter(i=>i.complete&&i.naturalWidth===0).length");
    await ev("document.querySelector('.card').click()"); await sleep(1500); await shot(dev.n + "5-modal");
  }
  report.failed=failed; console.log(JSON.stringify(report,null,1)); sock.close(); ch.kill("SIGKILL"); process.exit(0);
})().catch(e=>{console.error(e);ch.kill("SIGKILL");process.exit(1)});
