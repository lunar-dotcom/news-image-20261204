// Entry program for make.fun bounty news-image-20261204 (v2 re-entry).
//
// The image is rendered in advance (see render.py) and shipped in this
// repository as entry.png. This program only checks that the shipped file
// is a whole PNG inside the competition's limits and copies it to the
// output directory. It uses the Node 22 standard library only, touches
// no network, and writes the same bytes on every run.

import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

function fail(message: string): never {
  throw new Error(`entry.png rejected: ${message}`);
}

const here = dirname(fileURLToPath(import.meta.url));
const bytes = readFileSync(join(here, "entry.png"));

if (bytes.length === 0 || bytes.length > MAX_BYTES) {
  fail(`size ${bytes.length} bytes is outside 1..${MAX_BYTES}`);
}
if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  fail("not a PNG file");
}
// The IHDR chunk starts at byte 8: length (4), "IHDR" (4), then width
// and height as big-endian uint32 at offsets 16 and 20.
if (bytes.length < 24 || bytes.toString("latin1", 12, 16) !== "IHDR") {
  fail("missing IHDR chunk");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width === 0 || height === 0 || width > MAX_SIDE || height > MAX_SIDE) {
  fail(`dimensions ${width}x${height} exceed ${MAX_SIDE}x${MAX_SIDE}`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const outPath = join(outDir, "entry.png");
writeFileSync(outPath, bytes);

const sha = createHash("sha256").update(bytes).digest("hex");
console.log(`wrote ${outPath}: ${width}x${height}, ${bytes.length} bytes`);
console.log(`sha256: ${sha}`);
