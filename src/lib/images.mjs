import sharp from 'sharp';
const seen = new Map();
/** Pixel size of an image on disk, so that the page keeps its place while it loads. */
export async function imageSize(file) {
  if (!seen.has(file)) seen.set(file, sharp(file).metadata().then(({ width, height }) => ({ width, height })));
  return seen.get(file);
}
