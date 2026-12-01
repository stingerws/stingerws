// usage: node scripts/render.mjs <out.mp4> [props.json]
// Renders the StoryCaptions composition with the system Chromium (Remotion's own
// Chrome download is not reachable from the cloud sandbox).
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";

const out = process.argv[2] ?? "out/story.mp4";
const props = process.argv[3];
const candidates = [
  process.env.BROWSER_EXECUTABLE,
  "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell",
  "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome",
].filter(Boolean);
const browser = candidates.find((p) => existsSync(p));

const args = ["remotion", "render", "src/index.ts", "StoryCaptions", out, "--concurrency=2"];
if (browser) args.push(`--browser-executable=${browser}`);
if (props) args.push(`--props=${props}`);
const r = spawnSync("npx", args, { stdio: "inherit" });
process.exit(r.status ?? 1);
