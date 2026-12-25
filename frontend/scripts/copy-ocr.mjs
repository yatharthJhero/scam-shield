// Copies the text-reading engine and its English and Hindi data into public/ocr, so the
// browser downloads them from our own site and no image or request goes to a third party.
import { cpSync, mkdirSync, readdirSync } from "node:fs";
import { join } from "node:path";

const modules = join(import.meta.dirname, "..", "node_modules");
const target = join(import.meta.dirname, "..", "public", "ocr");
mkdirSync(target, { recursive: true });

cpSync(join(modules, "tesseract.js", "dist", "worker.min.js"), join(target, "worker.min.js"));
const core = join(modules, "tesseract.js-core");
for (const file of readdirSync(core)) {
  if (/lstm.*\.wasm\.js$/.test(file)) cpSync(join(core, file), join(target, file));
}
for (const lang of ["eng", "hin"]) {
  const folder = join(modules, "@tesseract.js-data", lang, "4.0.0_best_int");
  cpSync(join(folder, `${lang}.traineddata.gz`), join(target, `${lang}.traineddata.gz`));
}
console.log("OCR files copied to public/ocr");
