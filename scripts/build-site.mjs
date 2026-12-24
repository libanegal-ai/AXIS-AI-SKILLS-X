// Builds the deployable static site (the universal mobility prototype) into dist/.
// The build gets no environment variables and needs none: it only copies static files.
import { cp, mkdir, stat } from "node:fs/promises";
import path from "node:path";

const root = new URL("..", import.meta.url).pathname;
const source = path.join(root, "apps", "axis-universal-mobility-prototype");
const output = path.join(root, "dist");

const sourceStat = await stat(path.join(source, "index.html"));
if (!sourceStat.isFile()) {
  throw new Error("apps/axis-universal-mobility-prototype/index.html not found");
}

await mkdir(output, { recursive: true });
await cp(path.join(source, "index.html"), path.join(output, "index.html"));
console.log("Built static site into dist/");
