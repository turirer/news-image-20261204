// news-image-20261204 entry (Node 22, standard library only).
// The picture is the entry.png beside this file. The program validates it
// against the gate limits (whole PNG, correct chunk CRCs, ending in IEND,
// at most 1 MiB, at most 1024x1024) and copies it byte-identical to
// $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png in the grader).
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const MAX_BYTES = 1048576;
const MAX_W = 1024;
const MAX_H = 1024;

// Standard CRC-32 (IEEE 802.3 polynomial), table built once.
const CRC_TABLE: number[] = (() => {
  const table: number[] = [];
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table.push(c >>> 0);
  }
  return table;
})();

function crc32(buf: Uint8Array): number {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    c = CRC_TABLE[(c ^ buf[i]!) & 0xff]! ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

const src = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const dest = join(outDir, 'entry.png');

const problems: string[] = [];

const data = readFileSync(src);
if (data.length > MAX_BYTES) {
  problems.push(`entry.png is ${data.length} bytes (max ${MAX_BYTES})`);
}

const PNG_SIG = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
if (data.length < PNG_SIG.length || !PNG_SIG.every((b, i) => data[i] === b)) {
  problems.push('entry.png does not start with the PNG signature');
} else {
  // Walk every chunk: length, type, data, CRC-32 of type+data.
  let off = PNG_SIG.length;
  let width = 0;
  let height = 0;
  let sawIend = false;
  while (off + 8 <= data.length) {
    const len = data.readUInt32BE(off);
    const type = data.toString('ascii', off + 4, off + 8);
    const end = off + 8 + len + 4;
    if (end > data.length) {
      problems.push(`chunk ${type} at ${off} runs past end of file`);
      break;
    }
    const storedCrc = data.readUInt32BE(off + 8 + len);
    const actualCrc = crc32(data.subarray(off + 4, off + 8 + len));
    if (storedCrc !== actualCrc) {
      problems.push(`chunk ${type} at ${off} has a bad CRC`);
    }
    if (type === 'IHDR') {
      width = data.readUInt32BE(off + 8);
      height = data.readUInt32BE(off + 12);
    }
    if (type === 'IEND') {
      sawIend = true;
      if (end !== data.length) {
        problems.push('bytes follow the IEND chunk');
      }
      break;
    }
    off = end;
  }
  if (!sawIend) problems.push('no IEND chunk found');
  if (width < 1 || height < 1) {
    problems.push(`bad dimensions ${width}x${height}`);
  } else if (width > MAX_W || height > MAX_H) {
    problems.push(`entry.png is ${width}x${height} (max ${MAX_W}x${MAX_H})`);
  }
}

if (problems.length > 0) {
  for (const p of problems) console.error(`main.ts: ${p}`);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dest);
console.log(`main.ts: copied entry.png (${data.length} bytes) to ${dest}`);
