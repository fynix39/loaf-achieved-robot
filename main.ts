// Loaf Achieved — entrypoint (revised).
// Copies the pre-rendered entry.png (drawn entirely in code by draw.py,
// committed alongside as provenance) to /output/entry.png, after checking
// the gate's own rules locally: whole PNG, 1024x1024, at most 1 MiB.
// A readback comparison then proves the written file is byte-identical.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1_048_576; // 1 MiB gate cap
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

function checkPng(buf: Buffer, label: string): void {
  if (buf.length === 0 || buf.length > MAX_BYTES) {
    throw new Error(`${label}: ${buf.length} bytes, outside 1..${MAX_BYTES}`);
  }
  for (let i = 0; i < PNG_MAGIC.length; i++) {
    if (buf[i] !== PNG_MAGIC[i]) {
      throw new Error(`${label}: bad PNG magic at byte ${i}`);
    }
  }
  // IHDR is the first chunk: width/height are big-endian uint32 at 16/20.
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  if (width !== 1024 || height !== 1024) {
    throw new Error(`${label}: ${width}x${height}, gate wants 1024x1024`);
  }
}

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const target = "/output/entry.png";

const image = readFileSync(source);
checkPng(image, "entry.png");

mkdirSync("/output", { recursive: true });
writeFileSync(target, image);

const written = readFileSync(target);
checkPng(written, "/output/entry.png");
if (!written.equals(image)) {
  throw new Error("/output/entry.png readback differs from entry.png");
}
console.log(`wrote ${target} (${written.length} bytes, 1024x1024 PNG)`);
