// Lifts the pencil line of every portrait off its grey paper, at build time:
// public/portraits/<id>.webp (the archive, drawn by scripts/portraits.mjs)
// becomes ink on a transparent ground, so that a drawing lies on the page, or
// on a wash, as it does in the films. Two sizes, both generated, never
// committed: public/portraits/ink/<id>.webp and public/portraits/ink/s/<id>.webp.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import sharp from 'sharp';

const SRC = path.join(process.cwd(), 'public/portraits');
const OUT = path.join(SRC, 'ink');
const INK = [42, 34, 25]; // ink, Day theme (design/tokens.json)
fs.mkdirSync(path.join(OUT, 's'), { recursive: true });

const self = fs.statSync(new URL(import.meta.url)).mtimeMs;
const files = fs.readdirSync(SRC).filter((f) => f.endsWith('.webp'));
const stale = files.filter((f) => {
  const to = path.join(OUT, 's', f);
  return !fs.existsSync(to) || fs.statSync(to).mtimeMs < Math.max(self, fs.statSync(path.join(SRC, f)).mtimeMs);
});

async function lift(file) {
  const { data, info } = await sharp(path.join(SRC, file)).resize(960, 640).greyscale().raw().toBuffer({ resolveWithObject: true });
  const { width: w, height: h } = info;
  // The paper is the tone of the upper margins; anything lighter than its
  // darker grain is ground, anything below it is pencil.
  const edge = [];
  for (let y = 0; y < h * 0.6; y += 3) for (let x = 0; x < w; x += 3) if (y < 40 || x < 60 || x > w - 60) edge.push(data[y * w + x]);
  edge.sort((a, b) => a - b);
  const ground = edge[Math.floor(edge.length * 0.04)] - 10;
  const rgba = Buffer.alloc(w * h * 4);
  for (let i = 0; i < w * h; i++) {
    const x = i % w;
    const y = Math.floor(i / w);
    // soft edges: a drawing never ends on a straight cut
    const fade = Math.min(1, x / 40, (w - 1 - x) / 40, (h - 1 - y) / 56);
    const a = Math.max(0, Math.min(1, (ground - data[i]) / (ground - 24)));
    rgba[i * 4] = INK[0];
    rgba[i * 4 + 1] = INK[1];
    rgba[i * 4 + 2] = INK[2];
    rgba[i * 4 + 3] = Math.round(255 * Math.pow(a, 0.82) * fade);
  }
  const ink = sharp(rgba, { raw: { width: w, height: h, channels: 4 } });
  await ink.clone().webp({ quality: 60, alphaQuality: 72 }).toFile(path.join(OUT, file));
  await ink
    .clone()
    .extract({ left: 210, top: 24, width: 540, height: 540 })
    .resize(192, 192)
    .webp({ quality: 60, alphaQuality: 70 })
    .toFile(path.join(OUT, 's', file));
}

const queue = [...stale];
await Promise.all(Array.from({ length: Math.min(4, os.cpus().length) }, async () => { while (queue.length) await lift(queue.shift()); }));
console.log(`portraits: ${stale.length} lifted off their paper, ${files.length - stale.length} up to date`);
