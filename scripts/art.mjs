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
function fall({ x0, x1, h, len, gap, r, width, y0 = -30 }) {
  const out = ['', '', ''];
  for (let y = y0; y < h; ) {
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

// ---- Drawings for the first week of daily posts ----
const LIGHT = '#ead6a4';
const plate = (w, h) => `<rect width="${w}" height="${h}" fill="${SKIN}"/>`;
/** One vertical strip of hair: solid down to `solid`, then strands shaped by len and gap. */
const strip = (x, pw, h, r, solid, len, gap) =>
  `<svg x="${x}" width="${pw}" height="${h}" viewBox="0 0 ${pw} ${h}">${plate(pw, h)}` +
  `<rect width="${pw}" height="${n(solid * h)}" fill="${HAIR}"/>` +
  fall({ x0: -5, x1: pw + 5, h, r, width: 3, len, gap, y0: solid * h - 50 }) + '</svg>';

// Taper and fade side by side: the taper keeps hair to the edge, the fade reaches skin.
{
  const r = rng(31), w = 1200, h = 800, pw = 588, sp = 24;
  const taper = strip(0, pw, h, r, 0.62,
    (t) => mix(74, 8, (t - 0.61) / 0.36), (t) => mix(3.4, 7.5, (t - 0.63) / 0.36));
  const fade = strip(pw + sp, pw, h, r, 0.275,
    (t) => mix(74, 3, (t - 0.26) / 0.34), (t) => (t > 0.62 ? Infinity : mix(3.4, 17, (t - 0.26) / 0.36)));
  writeFileSync('public/art/taper.svg', svg(w, h, taper + fade, 'xMidYMid meet'));
}

// Where hair meets beard at the sideburn: a hard step, and a blend.
{
  const r = rng(47), w = 1200, h = 800, pw = 588, sp = 24, half = h / 2;
  const seg = (y, hh, body) => `<svg y="${y}" width="${pw}" height="${hh}" viewBox="0 0 ${pw} ${hh}">${body}</svg>`;
  const panel = (x, top, bottom) => `<svg x="${x}" width="${pw}" height="${h}" viewBox="0 0 ${pw} ${h}">${plate(pw, h)}${top}${bottom}</svg>`;
  // Hard line: the haircut fades to skin, then a full beard starts at once.
  const hardTop = `<rect width="${pw}" height="${n(0.16 * h)}" fill="${HAIR}"/>` +
    fall({ x0: -5, x1: pw + 5, h, r, width: 3, y0: 0.16 * h - 50,
      len: (t) => mix(74, 3, (t - 0.15) / 0.2), gap: (t) => (t > 0.4 ? Infinity : mix(3.4, 17, (t - 0.15) / 0.24)) });
  const hardBottom = seg(n(0.6 * h), n(0.4 * h),
    fall({ x0: -5, x1: pw + 5, h: 0.4 * h, r, width: 3, y0: -30, len: () => 60, gap: (t) => (t > 0.3 ? Infinity : 3.4) }) +
    `<rect y="${n(0.1 * h)}" width="${pw}" height="${n(0.3 * h)}" fill="${HAIR}"/>`);
  // Blended: short at the sideburn, with length returning gradually into the beard.
  // The two halves overlap in the middle so no seam shows.
  const softTop = `<rect width="${pw}" height="${n(0.16 * h)}" fill="${HAIR}"/>` +
    seg(0, n(0.58 * h), fall({ x0: -5, x1: pw + 5, h: 0.58 * h, r, width: 3, y0: 0.16 * h - 50,
      len: (t) => mix(74, 7, (t - 0.26) / 0.5), gap: (t) => mix(3.4, 11, (t - 0.26) / 0.52) }));
  const softBottom = seg(n(0.44 * h), n(0.56 * h),
    fall({ x0: -5, x1: pw + 5, h: 0.56 * h, r, width: 3, y0: 4,
      len: (t) => mix(7, 66, (t - 0.1) / 0.5), gap: (t) => (t > 0.72 ? Infinity : mix(11, 3.4, (t - 0.1) / 0.5)) }) +
    `<rect y="${n(0.68 * 0.56 * h)}" width="${pw}" height="${n(0.32 * 0.56 * h + 1)}" fill="${HAIR}"/>`);
  writeFileSync('public/art/beard.svg', svg(w, h,
    panel(0, hardTop, hardBottom) + panel(pw + sp, softTop, softBottom), 'xMidYMid meet'));
}

// The four hair types as single strands: straight, wavy, curly, coily.
{
  const r = rng(21), w = 1200, h = 800, col = w / 4, top = 70, end = 730;
  const line = (pts) => 'M' + pts.map(([x, y]) => `${n(x)} ${n(y)}`).join('L');
  let d = '';
  for (let i = 0; i < 4; i++) {
    const count = [7, 6, 4, 6][i], a = i * col + col * 0.2, b = (i + 1) * col - col * 0.2;
    for (let s = 0; s < count; s++) {
      const x0 = a + ((b - a) * s) / (count - 1), ph = r() * 6.28, pts = [];
      if (i === 0) for (let y = top; y <= end; y += 30) pts.push([x0 + Math.sin(y / 260 + ph) * 5, y]);
      if (i === 1) for (let y = top; y <= end; y += 6) pts.push([x0 + Math.sin((y / 172) * 6.283 + ph) * 15, y]);
      if (i === 2) for (let q = 0; top + 22 + q * 8.4 <= end; q += 0.18) pts.push([x0 + Math.sin(q + ph) * 21, top + 22 + q * 8.4 - Math.cos(q + ph) * 21]);
      if (i === 3) for (let q = 0; top + 10 + q * 3.5 <= end; q += 0.28) pts.push([x0 + Math.sin(q + ph) * 10, top + 10 + q * 3.5 - Math.cos(q + ph) * 10]);
      d += line(pts);
    }
  }
  writeFileSync('public/art/types.svg', svg(w, h, plate(w, h) +
    `<path d="${d}" fill="none" stroke="${HAIR}" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>`, 'xMidYMid meet'));
}

// Seven face shapes in a row: oval, round, square, oblong, heart, diamond, triangle.
{
  const w = 1200, h = 430, col = w / 7;
  // Half-widths at the forehead, cheekbones, jaw and chin, then height and where the jaw corner sits.
  const shapes = [
    [50, 57, 45, 22, 250, 0.76], [57, 68, 56, 30, 222, 0.76], [61, 63, 61, 42, 230, 0.83], [50, 53, 49, 27, 286, 0.78],
    [66, 61, 36, 9, 246, 0.72], [38, 66, 37, 11, 258, 0.74], [39, 54, 66, 38, 238, 0.82],
  ];
  const smooth = (p) => {
    let out = `M${n(p[0][0])} ${n(p[0][1])}`;
    for (let i = 0; i < p.length; i++) {
      const a = p[(i - 1 + p.length) % p.length], b = p[i], c = p[(i + 1) % p.length], e = p[(i + 2) % p.length];
      out += `C${n(b[0] + (c[0] - a[0]) / 6)} ${n(b[1] + (c[1] - a[1]) / 6)} ${n(c[0] - (e[0] - b[0]) / 6)} ${n(c[1] - (e[1] - b[1]) / 6)} ${n(c[0])} ${n(c[1])}`;
    }
    return out + 'Z';
  };
  let body = plate(w, h);
  shapes.forEach(([f, c, j, chin, H, jy], i) => {
    const cx = (i + 0.5) * col, y0 = (h - H) / 2;
    const right = [[f * 0.6, 0.03], [f, 0.2], [c, 0.46], [j, jy], [chin, 0.955]];
    const pts = [[0, 0], ...right, [0, 1], ...right.slice().reverse().map(([x, y]) => [-x, y])]
      .map(([x, y]) => [cx + x, y0 + y * H]);
    const d = smooth(pts);
    body += `<path d="${d}" fill="${LIGHT}" stroke="${HAIR}" stroke-width="5" stroke-linejoin="round"/>` +
      `<clipPath id="cap${i}"><rect x="${n(cx - 80)}" y="${n(y0 - 6)}" width="160" height="${n(H * 0.2 + 6)}"/></clipPath>` +
      `<path d="${d}" fill="${HAIR}" clip-path="url(#cap${i})"/>`;
  });
  writeFileSync('public/art/faces.svg', svg(w, h, body, 'xMidYMid meet'));
}

// Four tins from above, from no shine to a wet look: clay, wax, pomade, gel.
{
  const r = rng(63), w = 1200, h = 800, col = w / 4, R = 132;
  let body = plate(w, h);
  for (let i = 0; i < 4; i++) {
    const cx = (i + 0.5) * col, cy = h / 2;
    body += `<circle cx="${cx}" cy="${cy}" r="${R}" fill="${HAIR}"/><circle cx="${cx}" cy="${cy}" r="${R - 16}" fill="#2a211c"/>`;
    if (i === 0) { // clay: matte, a rough surface
      let dots = '';
      for (let k = 0; k < 150; k++) { const a = r() * 6.283, q = Math.sqrt(r()) * (R - 26); dots += `<circle cx="${n(cx + Math.cos(a) * q)}" cy="${n(cy + Math.sin(a) * q)}" r="${n(1.2 + r() * 1.6)}"/>`; }
      body += `<g fill="${SKIN}" opacity="0.55">${dots}</g>`;
    } else { // wax, pomade, gel: a wider and brighter highlight each time
      const sweep = [0, 0.5, 0.95, 1.5][i], wd = [0, 7, 13, 20][i], op = [0, 0.55, 0.8, 1][i], rr = R - 40;
      const x1 = cx + Math.cos(-2.2) * rr, y1 = cy + Math.sin(-2.2) * rr, x2 = cx + Math.cos(-2.2 + sweep) * rr, y2 = cy + Math.sin(-2.2 + sweep) * rr;
      body += `<path d="M${n(x1)} ${n(y1)}A${rr} ${rr} 0 0 1 ${n(x2)} ${n(y2)}" fill="none" stroke="${LIGHT}" stroke-width="${wd}" stroke-linecap="round" opacity="${op}"/>`;
      if (i === 3) body += `<circle cx="${n(cx + 34)}" cy="${n(cy + 40)}" r="9" fill="${LIGHT}" opacity="0.9"/><circle cx="${n(cx + 10)}" cy="${n(cy + 62)}" r="5" fill="${LIGHT}" opacity="0.8"/>`;
    }
  }
  writeFileSync('public/art/products.svg', svg(w, h, body, 'xMidYMid meet'));
}
