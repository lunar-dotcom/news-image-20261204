// news-image-20261204 entry program (Node 22, standard library only).
//
// The picture is a static asset shipped in this repository: the program
// copies it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR when set, for
// local runs). It needs no network and writes identical bytes every run.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const repoRoot = new URL(".", import.meta.url).pathname;
const picture = join(repoRoot, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

// Read the picture once and refuse to ship a broken one: it must be a
// whole PNG inside the gate's limits (at most 1 MiB, at most 1024x1024).
const data = readFileSync(picture);
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
if (data.length < 24 || !PNG_SIGNATURE.every((byte, i) => data[i] === byte)) {
  throw new Error("entry.png is not a PNG");
}
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (data.length > 1048576) {
  throw new Error(`entry.png is ${data.length} bytes (max 1048576)`);
}
if (width > 1024 || height > 1024) {
  throw new Error(`entry.png is ${width}x${height} (max 1024x1024)`);
}

if (!existsSync(outDir)) mkdirSync(outDir, { recursive: true });
copyFileSync(picture, target);
console.error(`wrote ${target} (${data.length} bytes, ${width}x${height})`);
