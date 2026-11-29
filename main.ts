// News-image 29 November 2026 entry program.
//
// entry.png (the front page, drawn by render_page.py in this repo) is
// checked and copied to the grader's output directory:
//
//   MAKEFUN_OUTPUT_DIR=out node main.ts
//
// No network, no randomness: the same bytes go out every run.

import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;
const MIN_BYTES = 50000;
const PNG_MAGIC = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function die(msg: string): never {
  throw new Error(`entry.png rejected: ${msg}`);
}

function pngSize(buf: Buffer): { width: number; height: number } {
  if (buf.length < 33) die(`only ${buf.length} bytes`);
  if (!buf.subarray(0, 8).equals(PNG_MAGIC)) die("not a PNG (bad magic)");
  if (buf.toString("ascii", 12, 16) !== "IHDR") {
    die("first chunk is not IHDR");
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  const depth = buf[24];
  const colour = buf[25];
  if (depth !== 8) die(`bit depth ${depth}, want 8`);
  if (colour !== 2 && colour !== 6) die(`colour type ${colour}, want RGB(A)`);
  return { width, height };
}

// Walk every chunk and verify its CRC, so a truncated or corrupted PNG
// cannot slip through: the gate requires a whole image, every chunk with
// its checksum. PNG CRC is over the chunk type + data, polynomial
// 0xEDB88320, reflected.
const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let c = 0xffffffff;
  for (const b of buf) c = CRC_TABLE[(c ^ b) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

function walkChunks(png: Buffer): void {
  let off = 8;
  let seenIend = false;
  while (off + 8 <= png.length) {
    const len = png.readUInt32BE(off);
    const type = png.toString("ascii", off + 4, off + 8);
    const end = off + 12 + len;
    if (end > png.length) die(`chunk ${type} overruns the file`);
    const stored = png.readUInt32BE(off + 8 + len);
    const actual = crc32(png.subarray(off + 4, off + 8 + len));
    if (stored !== actual) die(`chunk ${type} has a bad CRC`);
    if (type === "IEND") {
      if (end !== png.length) die("bytes after IEND");
      seenIend = true;
      break;
    }
    off = end;
  }
  if (!seenIend) die("no IEND chunk (truncated?)");
}

async function main(): Promise<void> {
  const src = new URL("./entry.png", import.meta.url);
  const png = await readFile(src);
  if (png.length > MAX_BYTES) {
    die(`${png.length} bytes, over the 1 MiB cap`);
  }
  if (png.length < MIN_BYTES) {
    die(`${png.length} bytes, too small for a front page`);
  }
  const { width, height } = pngSize(png);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    die(`${width}x${height}, over 1024`);
  }
  if (width !== 1024 || height !== 1024) {
    die(`${width}x${height}, want 1024x1024`);
  }
  walkChunks(png);

  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  await mkdir(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  await writeFile(target, png);
  const back = await readFile(target);
  if (!back.equals(png)) die("round-trip mismatch after copy");
  const sum = createHash("sha256").update(png).digest("hex");
  console.log(
    `wrote ${target} (${width}x${height}, ${png.length} bytes, sha256 ${sum.slice(0, 16)}…)`,
  );
}

await main();
