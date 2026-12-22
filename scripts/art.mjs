// Draws the hair illustrations in public/art. Run with: npm run art
// Every strand is a real stroke, so lengths can follow real clipper guard sizes.
import { writeFileSync } from 'node:fs';

const HAIR = '#1c1613', SKIN = '#c7a86b';
const rng = (s) => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32);
const n = (v) => +v.toFixed(1);

const svg = (w, h, body, fit = 'xMidYMin slice') =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" preserveAspectRatio="${fit}">${body}</svg>\n`;
const strokes = (d, width) =>
  `<path d="${d}" fill="none" stroke="${HAIR}" stroke-width="${width}" stroke-linecap="round"/>`;

/** Hair falling down a panel. len(t) and gap(t) take 0 (top) to 1 (bottom). */
function fall({ x0, x1, h, len, gap, r, width }) {
  const out = ['', '', ''];
  for (let y = -30; y < h; ) {
    const t = Math.max(0, y / h), g = gap(t), l = len(t);
    if (!isFinite(g)) break;
    for (let x = x0 + r() * g; x < x1; x += g * (0.6 + r() * 0.8)) {
      const s = l * (0.7 + r() * 0.6), lean = (r() - 0.42) * s * 0.35;
      const yy = y + r() * g * 1.6;
      out[(r() * 3) | 0] += `M${n(x)} ${n(yy)}q${n(-lean * 0.4)} ${n(s * 0.55)} ${n(lean)} ${n(s)}`;
    }
    y += Math.max(4, Math.min(l * 0.42, g * 2.2));
  }
  return out.map((d, i) => strokes(d, n(width * (0.75 + i * 0.25)))).join('');
}
const mix = (a, b, t) => a + (b - a) * Math.min(1, Math.max(0, t));

// Home page: one long fade, from scissor length at the top to skin at the bottom.
{
  const r = rng(1973), w = 2600, h = 900;
  writeFileSync('public/art/hero.svg', svg(w, h,
    `<rect width="${w}" height="${h}" fill="${SKIN}"/>` +
    fall({ x0: -10, x1: w + 10, h, r, width: 2.6,
      len: (t) => mix(120, 3, (t / 0.46) ** 0.62),
      gap: (t) => (t > 0.52 ? Infinity : mix(7, 21, (t / 0.52) ** 1.7)) })));
}

// Low, mid and high fade side by side: same cut, different starting height.
{
  const r = rng(7), w = 1200, h = 800, pw = 384, sp = 24;
  const panels = [0.86, 0.62, 0.38].map((end, i) => {
    const x = i * (pw + sp);
    return `<svg x="${x}" width="${pw}" height="${h}" viewBox="0 0 ${pw} ${h}"><rect width="${pw}" height="${h}" fill="${SKIN}"/>` +
      `<rect width="${pw}" height="${n((end - 0.345) * h)}" fill="${HAIR}"/>` +
      fall({ x0: -5, x1: pw + 5, h, r, width: 3,
        len: (t) => mix(74, 3, (t - (end - 0.36)) / 0.34),
        gap: (t) => (t > end ? Infinity : mix(3.4, 17, (t - (end - 0.36)) / 0.36)) }) + '</svg>';
  });
  writeFileSync('public/art/fades.svg', svg(w, h, panels.join(''), 'xMidYMid meet'));
}

/** Hair standing up from the skin, one patch per length in mm, all at one scale. */
function stand(file, mms, seed, scale) {
  const r = rng(seed), w = 1200, h = 800, base = 720, col = w / mms.length;
  let d = '';
  mms.forEach((mm, i) => {
    const a = i * col + col * 0.13, b = (i + 1) * col - col * 0.13, l = mm * scale;
    for (let x = a; x <= b; x += 4.6 + r() * 2.4) {
      const s = l * (0.95 + r() * 0.05), lean = (r() - 0.5) * Math.min(16, l * 0.12);
      d += `M${n(x)} ${base + 6}q${n(-lean * 0.3)} ${n(-s * 0.6)} ${n(lean)} ${n(-s - 6)}`;
    }
  });
  writeFileSync(`public/art/${file}.svg`, svg(w, h,
    strokes(d, 3) + `<rect y="${base}" width="${w}" height="${h - base}" fill="${SKIN}"/>`, 'xMidYMax meet'));
}
stand('guards', [1.5, 3, 4.5, 6, 10, 13, 16, 19, 22, 25], 3, 26);
stand('growth', [6, 11, 16, 21], 4, 31);

// Fallback for posts with no photo and no drawing of their own.
{
  const r = rng(12), w = 1200, h = 800;
  writeFileSync('public/art/plain.svg', svg(w, h, `<rect width="${w}" height="${h}" fill="${SKIN}"/>` +
    fall({ x0: -10, x1: w + 10, h, r, width: 3, len: (t) => mix(110, 3, t / 0.8), gap: (t) => (t > 0.85 ? Infinity : mix(8, 20, t)) })));
}
