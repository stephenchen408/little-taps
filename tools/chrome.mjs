// Runs code in headless Chrome (used to paint and pack art). const c = await openChrome([extra Chrome flags]); await c.run("js expression"); c.close();
import fs from "fs"; import os from "os"; import path from "path"; import { spawn } from "child_process";
export async function openChrome(flags = []) {
  const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "/usr/bin/google-chrome", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"].find(f => fs.existsSync(f));
  if (!exe) throw new Error("Chrome or Edge is needed to build the art");
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "tdart-")), chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--no-first-run", "--disable-extensions", "--allow-file-access-from-files", ...flags, "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  const ws = await new Promise((res, rej) => { let b = ""; chrome.stderr.on("data", d => { b += d; const m = b.match(/ws:\/\/[^\s]+/); if (m) res(m[0]); }); setTimeout(() => rej(new Error("Chrome did not start")), 20000); });
  const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r);
  let id = 0; const wait = new Map(); sock.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { const w = wait.get(m.id); wait.delete(m.id); m.error ? w[1](new Error(m.error.message)) : w[0](m.result); } };
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const i = ++id; wait.set(i, [res, rej]); sock.send(JSON.stringify({ id: i, method, params, sessionId })); });
  const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  return {
    cdp: (method, params) => send(method, params, sessionId),
    run: async expression => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }, sessionId); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; },
    image: async (name, file) => { const b = fs.readFileSync(file).toString("base64"), t = /\.webp$/.test(file) ? "webp" : /\.jpe?g$/.test(file) ? "jpeg" : "png"; await send("Runtime.evaluate", { expression: `(async () => { window.IM = window.IM || {}; const r = await fetch("data:image/${t};base64,${b}"); IM[${JSON.stringify(name)}] = await createImageBitmap(await r.blob()); return 1; })()`, awaitPromise: true }, sessionId); },
    close: () => { sock.close(); chrome.kill(); setTimeout(() => { try { fs.rmSync(dir, { recursive: true, force: true }); } catch (e) {} process.exit(0); }, 600); },
  };
}
