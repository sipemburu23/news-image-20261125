// main.ts — copy-only entry point for the news-image-20261125 submission.
// The graded artifact is the pre-rendered entry.png in this repo. This
// program never runs draw.py (the grader's filesystem is read-only) and
// never reaches the network. It only copies entry.png into $OUTPUT_DIR.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
