// news-image-20261125 — the front page of THE WORLD TODAY, Wednesday 25 November 2026.
//
// The finished front page lives in this repository as entry.png. This program's
// only job is to put a copy of it where the grader looks for it:
// MAKEFUN_OUTPUT_DIR when that is set, /output otherwise. Node 22, standard
// library only, no network access, no image work — the copy is byte-exact.
//
// Local check:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const repoDir = dirname(fileURLToPath(import.meta.url));
const sourceImage = join(repoDir, "entry.png");

function deliver() {
  // Default target is the grader's /output; MAKEFUN_OUTPUT_DIR overrides it
  // for local runs. The copy is byte-exact, so every run lands the same file.
  const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outputDir, { recursive: true });
  copyFileSync(sourceImage, join(outputDir, "entry.png"));
}

deliver();
