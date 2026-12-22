// Prepares the body tracker for Power Punch (camera/): Google's MediaPipe Pose Landmarker (Apache 2.0), which runs on the device.
// The published package also sends usage metrics to Google every minute. This is a kids' app, so that is removed here; the script stops if it can't find the code to remove.
// Run: node tools/vendor_pose.mjs <unpacked @mediapipe/tasks-vision folder> <pose_landmarker_lite.task>
import fs from "fs"; import path from "path";
const [pkg, model] = process.argv.slice(2), out = path.resolve(import.meta.dirname, "..", "camera");
fs.mkdirSync(out, { recursive: true });
let js = fs.readFileSync(path.join(pkg, "vision_bundle.mjs"), "utf8"); const once = (from, to) => { if (js.split(from).length !== 2) throw new Error("Not found exactly once: " + from); js = js.replace(from, () => to); };
once("async send(t,e,r){", "async send(t,e,r){return void e?.();");
once("https://odml.pa.googleapis.com/v1/log", "about:blank");
once("https://www.gstatic.com/mediapipe/tasks-{task}/1.5.0", "camera");
js = js.replace(/\n?\/\/# sourceMappingURL=.*\s*$/, "\n");
if (/https?:\/\/[^"]*(google|gstatic)/.test(js)) throw new Error("The tracker still has a Google web address in it"); // ("type.googleapis.com/..." is only a name inside the file format)
const v = JSON.parse(fs.readFileSync(path.join(pkg, "package.json"), "utf8")).version;
fs.writeFileSync(path.join(out, "vision.mjs"), `/* MediaPipe Tasks Vision ${v}, Apache License 2.0 (see LICENSE). Changed for Little Taps by tools/vendor_pose.mjs: usage metrics are never sent. */\n` + js);
for (const f of ["vision_wasm_internal.js", "vision_wasm_internal.wasm"]) fs.copyFileSync(path.join(pkg, "wasm", f), path.join(out, f));
fs.copyFileSync(path.join(pkg, "LICENSE"), path.join(out, "LICENSE")); fs.copyFileSync(model, path.join(out, "pose_lite.task"));
console.log(fs.readdirSync(out).map(f => `${f} ${(fs.statSync(path.join(out, f)).size / 1e6).toFixed(2)} MB`).join("\n"));
