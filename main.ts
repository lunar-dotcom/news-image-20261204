// Validates the bundled entry.png and copies it, byte for byte, into the
// output directory named by MAKEFUN_OUTPUT_DIR (default "/output").
//
// The checks are deliberately strict but self-contained: PNG signature,
// a full chunk walk with CRC-32 verification for every chunk, a leading
// IHDR carrying sane dimensions, and an IEND that ends exactly at EOF.
// Any problem raises an Error with a message naming the failed check, so
// a bad image can never be copied silently. No network access is used and
// the output depends only on the input bytes, so runs are deterministic.

import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1_048_576;
const MAX_DIMENSION = 1024;
const PNG_SIGNATURE: readonly number[] = [
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
];

// CRC-32 (IEEE 802.3 polynomial, as used by PNG) lookup table, built once
// at startup so each chunk checksum is a simple table-driven pass.
const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n += 1) {
    let c = n;
    for (let k = 0; k < 8; k += 1) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(bytes: Buffer, start: number, end: number): number {
  let crc = 0xffffffff;
  for (let i = start; i < end; i += 1) {
    crc = CRC_TABLE[(crc ^ bytes[i]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function fail(reason: string): never {
  throw new Error(`entry.png validation failed: ${reason}`);
}

interface PngInfo {
  width: number;
  height: number;
}

function validatePng(bytes: Buffer): PngInfo {
  if (bytes.length < 1 || bytes.length > MAX_BYTES) {
    fail(`size ${bytes.length} bytes is outside 1..${MAX_BYTES}`);
  }
  if (bytes.length < PNG_SIGNATURE.length) {
    fail("file is shorter than the 8-byte PNG signature");
  }
  for (let i = 0; i < PNG_SIGNATURE.length; i += 1) {
    if (bytes[i] !== PNG_SIGNATURE[i]) {
      fail(`bad PNG signature at byte ${i}`);
    }
  }

  let offset = PNG_SIGNATURE.length;
  let chunkIndex = 0;
  let width = 0;
  let height = 0;
  let sawIend = false;

  while (offset < bytes.length) {
    // Every chunk is: 4-byte length, 4-byte type, data, 4-byte CRC.
    if (offset + 8 > bytes.length) {
      fail(`truncated chunk header at offset ${offset}`);
    }
    const dataLength = bytes.readUInt32BE(offset);
    const typeStart = offset + 4;
    const dataStart = offset + 8;
    const dataEnd = dataStart + dataLength;
    const chunkEnd = dataEnd + 4;
    if (dataEnd < dataStart || chunkEnd > bytes.length) {
      fail(`chunk at offset ${offset} overruns end of file`);
    }
    const type = bytes.toString("ascii", typeStart, dataStart);
    if (!/^[A-Za-z]{4}$/.test(type)) {
      fail(`chunk type at offset ${offset} is not four ASCII letters`);
    }

    const storedCrc = bytes.readUInt32BE(dataEnd);
    const computedCrc = crc32(bytes, typeStart, dataEnd);
    if (storedCrc !== computedCrc) {
      fail(
        `CRC mismatch in ${type} chunk at offset ${offset}: ` +
          `stored ${storedCrc.toString(16)}, computed ${computedCrc.toString(16)}`,
      );
    }

    if (chunkIndex === 0 && type !== "IHDR") {
      fail(`first chunk must be IHDR, found ${type}`);
    }

    if (type === "IHDR") {
      if (chunkIndex !== 0) {
        fail("duplicate IHDR chunk");
      }
      if (dataLength !== 13) {
        fail(`IHDR length must be 13, found ${dataLength}`);
      }
      width = bytes.readUInt32BE(dataStart);
      height = bytes.readUInt32BE(dataStart + 4);
      if (width < 1 || width > MAX_DIMENSION) {
        fail(`width ${width} is outside 1..${MAX_DIMENSION}`);
      }
      if (height < 1 || height > MAX_DIMENSION) {
        fail(`height ${height} is outside 1..${MAX_DIMENSION}`);
      }
      const bitDepth = bytes[dataStart + 8];
      const colorType = bytes[dataStart + 9];
      const compression = bytes[dataStart + 10];
      const filter = bytes[dataStart + 11];
      const interlace = bytes[dataStart + 12];
      if (![1, 2, 4, 8, 16].includes(bitDepth)) {
        fail(`invalid IHDR bit depth ${bitDepth}`);
      }
      if (![0, 2, 3, 4, 6].includes(colorType)) {
        fail(`invalid IHDR color type ${colorType}`);
      }
      if (compression !== 0 || filter !== 0) {
        fail("IHDR compression and filter methods must both be 0");
      }
      if (interlace !== 0 && interlace !== 1) {
        fail(`invalid IHDR interlace method ${interlace}`);
      }
    }

    if (type === "IEND") {
      if (dataLength !== 0) {
        fail(`IEND length must be 0, found ${dataLength}`);
      }
      if (chunkEnd !== bytes.length) {
        fail(
          `IEND ends at ${chunkEnd}, but file is ${bytes.length} bytes ` +
            "(trailing data after IEND)",
        );
      }
      sawIend = true;
    }

    offset = chunkEnd;
    chunkIndex += 1;
  }

  if (width === 0 || height === 0) {
    fail("missing IHDR chunk with width and height");
  }
  if (!sawIend) {
    fail("missing IEND chunk at exact end of file");
  }
  return { width, height };
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(here, "entry.png");

  let bytes: Buffer;
  try {
    bytes = readFileSync(sourcePath);
  } catch (error) {
    const detail = error instanceof Error ? error.message : String(error);
    throw new Error(`cannot read entry.png beside main.ts (${sourcePath}): ${detail}`);
  }

  const { width, height } = validatePng(bytes);
  const sha256 = createHash("sha256").update(bytes).digest("hex");

  const outputDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(outputDir, { recursive: true });
  const outputPath = join(outputDir, "entry.png");
  writeFileSync(outputPath, bytes);

  console.log(`output: ${outputPath}`);
  console.log(`dimensions: ${width}x${height}`);
  console.log(`bytes: ${bytes.length}`);
  console.log(`sha256: ${sha256}`);
}

main();
