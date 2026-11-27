// main.ts — entrypoint for news-image-20261126 ("THE WORLD IN ONE DAY").
//
// Regenerates entry.png from draw.py (deterministic: fixed fonts, fixed
// coordinates, no clock, no randomness, so two runs are byte-identical)
// and copies it to the output directory the grader reads. Before copying,
// it verifies the file is a real PNG and within the gate's 1 MiB limit,
// so a broken or oversized render fails loudly here instead of silently
// submitting bad bytes.
//
// Fonts are bundled in fonts/ inside the repo (DejaVu, same files as the
// system copies) — draw.py loads them from there, so the render does not
// depend on system fonts being installed in the grader's image. That was
// the round-1 run_completes failure: draw.py read DejaVu from the absolute
// system path /usr/share/fonts/truetype/dejavu, which the grader image
// does not have, so ImageFont.truetype raised and the run exited 1.
//
//   Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
//   /output:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { execFileSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1024 * 1024;

execFileSync('python3', [join(here, 'draw.py')], { stdio: 'inherit' });

// draw.py writes entry.png to MAKEFUN_OUTPUT_DIR when set (the grader's
// repo is read-only), else to /output when it exists, else next to this
// file. Read from the same place draw.py wrote to.
const outDir = process.env.MAKEFUN_OUTPUT_DIR || (existsSync('/output') ? '/output' : here);
const src = join(outDir, 'entry.png');
const head = readFileSync(src);
if (!head.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error('entry.png is not a PNG (bad magic bytes)');
}
// IHDR: width at bytes 16-19, height at bytes 20-23 (big-endian).
const width = head.readUInt32BE(16);
const height = head.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
}
const size = statSync(src).size;
if (size > MAX_BYTES) {
  throw new Error(`entry.png is ${size} bytes, over the 1 MiB gate`);
}
// Whole-image check (RULES): a PNG must run through to its IEND chunk;
// a truncated render must fail loudly instead of submitting bad bytes.
const tail = head.subarray(size - 12);
if (tail.subarray(4, 8).toString('latin1') !== 'IEND') {
  throw new Error('entry.png is truncated (no IEND chunk)');
}
console.log(`entry.png OK: ${width}x${height}, ${size} bytes, PNG magic verified`);

const dest = join(process.env.MAKEFUN_OUTPUT_DIR || '/output', 'entry.png');
if (dest !== src) {
  mkdirSync(dirname(dest), { recursive: true });
  copyFileSync(src, dest);
}
