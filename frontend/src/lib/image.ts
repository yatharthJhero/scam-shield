/** Everything here runs inside the browser. The image is never uploaded. */

export const MAX_IMAGE_BYTES = 10 * 1024 * 1024;
const MAX_SIDE = 2000;

export type ImageProblem = "not_image" | "too_big" | "unreadable" | "no_qr" | "no_text";

export class ImageError extends Error {
  constructor(readonly problem: ImageProblem) {
    super(problem);
  }
}

async function toCanvas(file: File, maxSide: number): Promise<HTMLCanvasElement> {
  if (!file.type.startsWith("image/")) throw new ImageError("not_image");
  if (file.size > MAX_IMAGE_BYTES) throw new ImageError("too_big");
  let bitmap: ImageBitmap;
  try {
    bitmap = await createImageBitmap(file);
  } catch {
    throw new ImageError("unreadable");
  }
  const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1, Math.round(bitmap.width * scale));
  canvas.height = Math.max(1, Math.round(bitmap.height * scale));
  const context = canvas.getContext("2d", { willReadFrequently: true });
  if (!context) throw new ImageError("unreadable");
  context.fillStyle = "#fff"; // transparent images would otherwise turn black
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  return canvas;
}

export async function readQr(file: File): Promise<string> {
  const { default: jsQR } = await import("jsqr");
  // A code in a big photo is sometimes found only after shrinking the photo.
  for (const side of [MAX_SIDE, 1000, 500]) {
    const canvas = await toCanvas(file, side);
    const pixels = canvas.getContext("2d")!.getImageData(0, 0, canvas.width, canvas.height);
    const found = jsQR(pixels.data, pixels.width, pixels.height);
    if (found?.data) return found.data;
  }
  throw new ImageError("no_qr");
}

export async function readText(file: File, onProgress: (fraction: number) => void): Promise<string> {
  const canvas = await toCanvas(file, MAX_SIDE);
  const { createWorker, OEM } = await import("tesseract.js");
  const worker = await createWorker(["eng", "hin"], OEM.LSTM_ONLY, {
    workerPath: "/ocr/worker.min.js",
    corePath: "/ocr",
    langPath: "/ocr",
    workerBlobURL: false,
    logger: (m) => {
      if (m.status === "recognizing text") onProgress(m.progress);
    },
  });
  try {
    const { data } = await worker.recognize(canvas);
    const text = data.text.replace(/[ \t]+/g, " ").replace(/\n{3,}/g, "\n\n").trim();
    if (!text) throw new ImageError("no_text");
    return text;
  } finally {
    await worker.terminate();
  }
}
