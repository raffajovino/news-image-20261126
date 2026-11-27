// main.ts — entrypoint for news-image-20261126 ("THE WORLD IN ONE DAY").
//
// The entry is the image beside this file: entry.png, a 1024x1024 newspaper
// front page (3 leads, 12 grid, 18 briefs, DATE CHECK) for Thu 26 Nov 2026.
// This program only copies it to the grader's output directory, so both runs
// write byte-identical output. (draw.py rendered entry.png locally with
// Python/Pillow; the grader image has no Python/Pillow, so the program does
// not re-render at runtime — it copies the committed image.)
//
//   Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
//   /output:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1024 * 1024;

const src = join(here, "entry.png");
const head = readFileSync(src);
if (!head.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png is not a PNG (bad magic bytes)");
}
const width = head.readUInt32BE(16);
const height = head.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
}
const size = statSync(src).size;
if (size > MAX_BYTES) {
  throw new Error(`entry.png is ${size} bytes, over the 1 MiB gate`);
}
const tail = head.subarray(size - 12);
if (tail.subarray(4, 8).toString("latin1") !== "IEND") {
  throw new Error("entry.png is truncated (no IEND chunk)");
}
console.log(`entry.png OK: ${width}x${height}, ${size} bytes, PNG magic verified`);

const dest = join(process.env.MAKEFUN_OUTPUT_DIR || "/output", "entry.png");
if (dest !== src) {
  mkdirSync(dirname(dest), { recursive: true });
  copyFileSync(src, dest);
}
