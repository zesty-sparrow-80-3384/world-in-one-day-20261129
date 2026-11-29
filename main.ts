/**
 * Entry point for the news-image 29 Nov entry.
 *
 * Verifies the rendered front page (entry.png, next to this file)
 * and copies it to the output directory as entry.png:
 *   - PNG signature must be the standard 8 bytes
 *   - IHDR must say 1024 x 1024, 8-bit depth, truecolour
 *   - every chunk's CRC32 must match its stored value
 *   - file must be under 2 MiB
 * The copy is re-read and compared byte for byte with the source.
 *
 * Output directory: $MAKEFUN_OUTPUT_DIR, or /output when unset.
 */

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const EXPECTED_W = 1024;
const EXPECTED_H = 1024;
const MAX_BYTES = 2 * 1024 * 1024;
const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const CRC_TABLE: number[] = (() => {
  const table: number[] = [];
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table.push(c >>> 0);
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let crc = 0xffffffff;
  for (const byte of buf) {
    crc = CRC_TABLE[(crc ^ byte) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function sha256(buf: Buffer): string {
  return createHash("sha256").update(buf).digest("hex");
}

/** Walk the chunk list, checking each stored CRC against a fresh one. */
function checkChunks(buf: Buffer): { ok: boolean; chunks: number } {
  let pos = 8;
  let count = 0;
  while (pos + 8 <= buf.length) {
    const len = buf.readUInt32BE(pos);
    const type = buf.toString("latin1", pos + 4, pos + 8);
    if (pos + 12 + len > buf.length) {
      return { ok: false, chunks: count };
    }
    const stored = buf.readUInt32BE(pos + 8 + len);
    const fresh = crc32(Buffer.concat([buf.subarray(pos + 4, pos + 8),
      buf.subarray(pos + 8, pos + 8 + len)]));
    if (stored !== fresh) {
      throw new Error(`chunk ${type} CRC mismatch`);
    }
    count += 1;
    pos += 12 + len;
    if (type === "IEND") break;
  }
  return { ok: true, chunks: count };
}

function verifyPng(buf: Buffer): void {
  if (buf.length < 8 || !buf.subarray(0, 8).equals(PNG_SIG)) {
    throw new Error("not a PNG (bad signature)");
  }
  if (buf.length > MAX_BYTES) {
    throw new Error(`PNG too large: ${buf.length} bytes`);
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  const depth = buf[24];
  const colour = buf[25];
  if (width !== EXPECTED_W || height !== EXPECTED_H) {
    throw new Error(`wrong size: ${width}x${height}`);
  }
  if (depth !== 8 || (colour !== 2 && colour !== 6)) {
    throw new Error(`unsupported PNG format: depth ${depth} colour ${colour}`);
  }
  const walked = checkChunks(buf);
  if (!walked.ok) {
    throw new Error("truncated chunk list");
  }
  console.log(`verified PNG ${width}x${height}, ${walked.chunks} chunks, CRC ok`);
}


function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  const target = join(outDir, "entry.png");

  const bytes = readFileSync(source);
  console.log(`source ${source}: ${bytes.length} bytes`);
  verifyPng(bytes);

  mkdirSync(outDir, { recursive: true });
  copyFileSync(source, target);

  const copied = readFileSync(target);
  if (!copied.equals(bytes)) {
    throw new Error("copy differs from source");
  }
  const size = statSync(target).size;
  console.log(`wrote ${target} (${size} bytes) sha256=${sha256(copied)}`);
}

main();
