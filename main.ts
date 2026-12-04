// news-image-20261203 entry 3 — Thursday 3 December 2026 digest.
//
// paint.py (Pillow, DejaVu faces) draws the broadsheet and freezes it as
// entry.png beside this file. This program is the entrypoint the grader
// runs: it copies that frozen picture to the output directory and proves
// the copy before anyone judges it. The proof walks every PNG chunk,
// verifies each stored CRC, inflates the image data to confirm the pixels
// are intact, measures the picture against the gate caps, and compares the
// copied bytes with the frozen file by sha256. It reads no network, no
// clock, and no file outside this repository.
//
// Run it outside the grader with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { closeSync, copyFileSync, fstatSync, mkdirSync, openSync, readSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { inflateSync } from 'node:zlib';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const BYTE_CAP = 1048576;
const EDGE_CAP = 1024;
const PNG_SIG = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

// A CRC-32 table computed once at startup, so the chunk walk can check
// every stored checksum without a literal table in the source.
function crcTableFor(): Uint32Array {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n += 1) {
    let cell = n;
    for (let k = 0; k < 8; k += 1) {
      const odd = (cell & 1) === 1;
      cell = odd ? 0xedb88320 ^ (cell >>> 1) : cell >>> 1;
    }
    table[n] = cell;
  }
  return table;
}

const CRC_TABLE = crcTableFor();

function crc32Over(bytes: Uint8Array, start: number, end: number): number {
  let running = 0xffffffff;
  for (let i = start; i < end; i += 1) {
    const octet = bytes[i] as number;
    running = CRC_TABLE[(running ^ octet) & 0xff] as number ^ (running >>> 8);
  }
  return (running ^ 0xffffffff) >>> 0;
}

function u32At(bytes: Uint8Array, at: number): number {
  const b0 = bytes[at] as number;
  const b1 = bytes[at + 1] as number;
  const b2 = bytes[at + 2] as number;
  const b3 = bytes[at + 3] as number;
  return ((b0 << 24) | (b1 << 16) | (b2 << 8) | b3) >>> 0;
}

function asciiAt(bytes: Uint8Array, at: number, length: number): string {
  let text = '';
  for (let i = 0; i < length; i += 1) text += String.fromCharCode(bytes[at + i] as number);
  return text;
}

function hexDigest(bytes: Uint8Array): string {
  return createHash('sha256').update(bytes).digest('hex');
}

function grouped(n: number): string {
  return n.toLocaleString('en-US');
}

// One PNG chunk: its four-letter kind, where its payload sits, and whether
// the CRC stored after the payload matches the payload itself.
type PngChunk = { kind: string; payloadAt: number; payloadLen: number; crcOk: boolean };

type ChunkWalk = { chunks: PngChunk[]; problems: string[] };

function walkPngChunks(picture: Uint8Array): ChunkWalk {
  const chunks: PngChunk[] = [];
  const problems: string[] = [];
  for (let i = 0; i < PNG_SIG.length; i += 1) {
    const mismatch = picture[i] !== PNG_SIG[i];
    if (mismatch) {
      problems.push('picture: not a PNG (its first bytes are not the PNG signature)');
      return { chunks, problems };
    }
  }
  let at = 8;
  let sawHeader = false;
  let sawEnd = false;
  while (at + 8 <= picture.length) {
    const payloadLen = u32At(picture, at);
    const kind = asciiAt(picture, at + 4, 4);
    const payloadAt = at + 8;
    const crcAt = payloadAt + payloadLen;
    const cutShort = crcAt + 4 > picture.length;
    if (cutShort) {
      problems.push(`picture: chunk ${kind} is cut short (its payload runs past the file)`);
      return { chunks, problems };
    }
    const stored = u32At(picture, crcAt);
    const computed = crc32Over(picture, at + 4, crcAt);
    const crcOk = stored === computed;
    if (crcOk === false) problems.push(`picture: chunk ${kind} fails its CRC`);
    chunks.push({ kind, payloadAt, payloadLen, crcOk });
    if (kind === 'IHDR') sawHeader = true;
    if (kind === 'IEND') {
      sawEnd = true;
      const trailing = picture.length - (crcAt + 4);
      if (trailing > 0) problems.push(`picture: ${grouped(trailing)} trailing bytes after IEND`);
      break;
    }
    at = crcAt + 4;
  }
  if (sawHeader === false) problems.push('picture: no IHDR chunk found');
  if (sawEnd === false) problems.push('picture: no IEND chunk found');
  return { chunks, problems };
}

// The picture's pixel size from its IHDR chunk, carried in a named result
// so the caller never has to guess whether a size was found.
function ihdrSize(chunks: PngChunk[], picture: Uint8Array): { width: number; height: number } | null {
  const header = chunks.find((chunk) => chunk.kind === 'IHDR');
  let found: { width: number; height: number } | null = null;
  if (header !== undefined) {
    found = { width: u32At(picture, header.payloadAt), height: u32At(picture, header.payloadAt + 4) };
  }
  return found;
}

// Inflate every IDAT payload in order and check the raw scanlines come out
// at the length the IHDR promises: height rows of (1 filter byte + 3 bytes
// per pixel per column). A corrupt deflate stream is reported as a refusal
// string, never thrown out of this function.
function checkInflated(chunks: PngChunk[], picture: Uint8Array, size: { width: number; height: number }): string | null {
  const idatParts: Uint8Array[] = [];
  let idatBytes = 0;
  for (const chunk of chunks) {
    const isIdat = chunk.kind === 'IDAT';
    if (isIdat) {
      idatParts.push(picture.subarray(chunk.payloadAt, chunk.payloadAt + chunk.payloadLen));
      idatBytes += chunk.payloadLen;
    }
  }
  let problem: string | null = null;
  if (idatParts.length === 0) {
    problem = 'picture: no IDAT chunk found';
    return problem;
  }
  const joined = new Uint8Array(idatBytes);
  let filled = 0;
  for (const part of idatParts) {
    joined.set(part, filled);
    filled += part.length;
  }
  const expected = size.height * (1 + size.width * 3);
  try { const inflated = inflateSync(joined);
    if (inflated.length !== expected) {
      problem = `picture: inflated pixels are ${grouped(inflated.length)} bytes, expected ${grouped(expected)}`;
    }
  } catch (caught) {
    const reason = caught instanceof Error ? caught.message : 'unknown inflate failure';
    problem = `picture: IDAT payload does not inflate (${reason})`;
  }
  return problem;
}

type GateVerdict = { refusals: string[]; size: { width: number; height: number } | null };

// Every gate limit the frozen picture breaks, one line each, plus its pixel
// size for the report. An empty refusals list means the picture is whole,
// within the caps, and its pixels inflate.
function gateVerdict(picture: Uint8Array): GateVerdict {
  const refusals: string[] = [];
  if (picture.length > BYTE_CAP) {
    refusals.push(`picture cap: entry.png is ${grouped(picture.length)} bytes (max ${grouped(BYTE_CAP)})`);
  }
  const { chunks, problems } = walkPngChunks(picture);
  for (const problem of problems) refusals.push(problem);
  const size = ihdrSize(chunks, picture);
  if (size === null) {
    refusals.push('picture: no IHDR chunk, so its pixel size cannot be read');
    return { refusals, size };
  }
  if (size.width > EDGE_CAP || size.height > EDGE_CAP) {
    refusals.push(`picture cap: entry.png is ${size.width}x${size.height} pixels (max ${EDGE_CAP}x${EDGE_CAP})`);
  }
  if (size.width < 1 || size.height < 1) {
    refusals.push(`picture cap: entry.png is ${size.width}x${size.height} pixels (min 1x1)`);
  }
  const inflateProblem = checkInflated(chunks, picture, size);
  if (inflateProblem !== null) refusals.push(inflateProblem);
  return { refusals, size };
}

// Read a whole file through one descriptor, closed on every path out.
function readWholeFile(path: string): Uint8Array {
  const fd = openSync(path, 'r');
  const total = fstatSync(fd).size;
  const buffer = Buffer.alloc(total);
  let readSoFar = 0;
  while (readSoFar < total) {
    const got = readSync(fd, buffer, readSoFar, total - readSoFar, readSoFar);
    if (got === 0) break;
    readSoFar += got;
  }
  closeSync(fd);
  return buffer.subarray(0, readSoFar);
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(here, 'entry.png');
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
  mkdirSync(outDir, { recursive: true });
  const targetPath = join(outDir, 'entry.png');
  const frozen = readWholeFile(sourcePath);
  const verdict = gateVerdict(frozen);
  for (const refusal of verdict.refusals) console.error(`main.ts: ${refusal}`);
  copyFileSync(sourcePath, targetPath);
  const copied = readWholeFile(targetPath);
  const sourceHash = hexDigest(frozen);
  const copiedHash = hexDigest(copied);
  const hashesMatch = sourceHash === copiedHash;
  if (hashesMatch === false) {
    console.error(`main.ts: copy mismatch (source ${sourceHash}, copied ${copiedHash})`);
    process.exitCode = 1;
    return;
  }
  const sizeText = verdict.size === null ? 'unknown size' : `${verdict.size.width}x${verdict.size.height}`;
  const checkText = verdict.refusals.length === 0 ? 'gate checks: OK' : `gate checks: ${verdict.refusals.length} refusal(s) (see stderr)`;
  console.error(
    `main.ts: copied entry.png (${grouped(frozen.length)} bytes, ${sizeText}, sha256 ${sourceHash}) -> ${targetPath}; ${checkText}`,
  );
}

main();
