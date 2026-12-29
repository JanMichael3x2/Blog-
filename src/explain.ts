// The animated explainers: one man's profile, drawn in lines, that changes with each rule of a post.
// Each scene names a case (headline), changes the head to show it, then changes the hair to the cut that
// balances it, with a mark (arrow, tick or cross) that points at what changed, and one line of advice.
// Everything is one SVG with SMIL animation, so it needs no script and plays in an ordinary <img> too;
// the post page puts it inline so the words can use the page's own fonts, in the post's language.
//
// Scene parameters live in src/data/explain.json; the words in src/i18n/text/<lang>.json under "explain".

export type Nose = 'neutral' | 'big' | 'small' | 'long' | 'bump';
export interface Head { nose?: Nose; ear?: number; chin?: number; forehead?: number; brow?: number }
export interface Hair { top?: number; fringe?: number; sides?: number; nape?: number }
export type Cue = 'up' | 'tick' | 'forward' | 'cross-fringe' | 'ear' | 'none';
export interface Scene { head?: Head; hair?: Hair; cue?: Cue }
export interface Explainer { view: 'profile'; scenes: Scene[] }

const n = (v: number) => +v.toFixed(1);
type Pt = [number, number];

/** A closed, smooth path through the points (Catmull-Rom as cubic Béziers). Same point count in → same command count out, so paths morph. */
function smooth(p: Pt[]): string {
  let out = `M${n(p[0][0])} ${n(p[0][1])}`;
  for (let i = 0; i < p.length; i++) {
    const a = p[(i - 1 + p.length) % p.length], b = p[i], c = p[(i + 1) % p.length], e = p[(i + 2) % p.length];
    out += `C${n(b[0] + (c[0] - a[0]) / 6)} ${n(b[1] + (c[1] - a[1]) / 6)} ${n(c[0] - (e[0] - b[0]) / 6)} ${n(c[1] - (e[1] - b[1]) / 6)} ${n(c[0])} ${n(c[1])}`;
  }
  return out + 'Z';
}

/** The head in profile, facing right, in its own 820-high box. Only the nose, chin, forehead and ear change. */
export function headPath(h: Head = {}): string {
  const nose = h.nose ?? 'neutral', chin = h.chin ?? 0, fh = h.forehead ?? 0;
  const out = { neutral: 0, big: 1, small: -0.6, long: 0.1, bump: 0.1 }[nose];    // how far the nose comes out
  const down = { neutral: 0, big: 0.1, small: -0.3, long: 1, bump: 0 }[nose];     // how far it comes down
  const bulb = { neutral: 0, big: 1, small: -0.3, long: 0.2, bump: 0 }[nose];     // how round the tip is
  const bump = nose === 'bump' ? 1 : 0;
  const pts: Pt[] = [
    [520, 150],                                  // crown
    [655, 205 + 18 * fh],                        // where hair meets the forehead
    [698, 275 + 10 * fh],                        // forehead
    [712, 322],                                  // brow ridge
    [702, 344],                                  // root of the nose
    [718 + 8 * out + 20 * bump, 372 + 12 * down], // bridge (the bump sits here)
    [748 + 26 * out, 396 + 24 * down - 8 * bulb], // top of the tip
    [760 + 36 * out, 414 + 34 * down + 2 * bulb],  // the tip
    [746 + 30 * out, 430 + 36 * down + 10 * bulb], // under the tip
    [722 + 6 * out, 438 + 16 * down + 8 * bulb],   // columella
    [732, 462 + 8 * down],                       // upper lip
    [720, 482 + 6 * down],                       // mouth
    [732, 504 + 4 * down],                       // lower lip
    [712 + 14 * chin, 548 + 6 * chin],           // chin
    [682 + 8 * chin, 588 + 8 * chin],            // under the chin
    [616, 612],                                  // jaw
    [598, 690],                                  // neck
    [604, 840], [462, 840],                      // the neck runs out of the box
    [468, 600],                                  // nape
    [392, 480], [380, 350], [420, 215],          // back of the head
  ];
  return smooth(pts);
}

/** The eye, the brow and the mouth line: they do not change, apart from the brow's weight. */
export function facePath(h: Head = {}): string {
  const brow = 7 + 10 * (h.brow ?? 0);
  return `<path d="M640 332q22 -12 44 0" fill="none" stroke="#f2f2f2" stroke-width="${n(brow)}" stroke-linecap="round"/>` + // brow
    `<path d="M646 348q18 -11 36 2" fill="none" stroke="#f2f2f2" stroke-width="6" stroke-linecap="round"/>` +           // eye
    `<path d="M698 484h20" fill="none" stroke="#f2f2f2" stroke-width="6" stroke-linecap="round"/>`;                   // mouth
}

/** The ear: centre, radii. `ear` 1 is average, 1.4 big, 0.7 small. */
export function earOf(h: Head = {}): { cx: number; cy: number; rx: number; ry: number } {
  const s = h.ear ?? 1;
  return { cx: 575, cy: 400, rx: n(28 * s), ry: n(52 * s) };
}

/** The hair: a closed shape over the skull. top 0–1 is height, fringe 0–1 how far it falls over the forehead,
 *  sides 0–1 how low the sides reach (0 = skin fade, 0.5 = a usual cut, 1 = over the tops of the ears). */
export function hairPath(r: Hair = {}, head: Head = {}): string {
  const top = r.top ?? 0.3, fringe = r.fringe ?? 0, sides = r.sides ?? 0.5, nape = r.nape ?? 0.3, fh = head.forehead ?? 0;
  const bare = 1 - sides, th = 0.3 + 0.7 * top; // a short cut is thin all round, a tall one thick all round
  const pts: Pt[] = [
    [655 + 58 * fringe, 205 + 18 * fh + 112 * fringe],     // front edge, on the forehead or falling over it
    [658 + 50 * fringe, 196 + 14 * fh + 70 * fringe - 50 * top - 10 * th],
    [622 + 12 * fringe, 172 - 20 * th - 100 * top],        // front top
    [520, 144 - 26 * th - 110 * top],                      // top
    [430, 150 - 24 * th - 60 * top],                       // top back
    [392 - 22 * th, 226 - 14 * th],
    [376 - 26 * th, 340],                                  // back
    [386 - 20 * th, 470],
    [430 - 12 * th + 14 * nape, 578 + 36 * nape],          // nape, outside
    [470, 590 + 8 * nape],                                 // nape, on the neck
    [512, 500 - 48 * bare],                                // behind the ear
    [560, 374 - 74 * bare],                                // above the ear (the ear's top is at 348)
    [614, 346 - 64 * bare],                                // in front of the ear
    [642, 262 - 12 * bare],                                // temple
  ];
  return smooth(pts);
}

/** The marks that point at the change, in the head's own coordinates. */
export function cueMarkup(cue: Cue, hair: Hair = {}): string {
  const stroke = 'stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" fill="none"';
  const t = hair.top ?? 0.3, top = 144 - 26 * (0.3 + 0.7 * t) - 110 * t;
  switch (cue) {
    case 'up': // an arrow standing on the hair, pointing up
      return `<path d="M520 ${n(top - 26)}V${n(top - 100)}M488 ${n(top - 70)}L520 ${n(top - 102)}L552 ${n(top - 70)}" ${stroke}/>`;
    case 'forward': // from the top of the head, down over the forehead
      return `<path d="M596 ${n(top - 16)}Q708 ${n(top + 4)} 718 ${n(top + 190)}M690 ${n(top + 160)}L720 ${n(top + 200)}L746 ${n(top + 156)}" ${stroke}/>`;
    case 'tick': // above the forehead
      return `<path d="M664 86L702 128L780 36" ${stroke}/>`;
    case 'cross-fringe': // over hair that sits on the brows
      return `<path d="M680 230L760 310M760 230L680 310" ${stroke}/>`;
    case 'ear': // two arrows closing in on the top of the ear
      return `<path d="M520 300L555 335M522 335L555 335L555 302M632 300L597 335M630 335L597 335L597 302" ${stroke}/>`;
    default:
      return '';
  }
}

interface Key { t: number; v: string }
const SCENE = 4;          // seconds per scene
const IN = 0.6;           // the head takes this long to change at the start of a scene
const CHANGE = [1.2, 1.9]; // when the hair changes to the cut that suits the case

/** One SMIL animation over the whole loop, from (time, value) pairs. */
function anim(attr: string, keys: Key[], total: number, spline = true): string {
  const times = keys.map((k) => +(k.t / total).toFixed(4));
  const splines = spline ? ` calcMode="spline" keySplines="${keys.slice(1).map(() => '0.4 0 0.2 1').join(';')}"` : '';
  return `<animate attributeName="${attr}" dur="${total}s" repeatCount="indefinite" keyTimes="${times.join(';')}" values="${keys.map((k) => k.v).join(';')}"${splines}/>`;
}

/** Fade: 0 before `from`, 1 between, 0 after `to`, within a loop of `total` seconds. */
function fade(from: number, to: number, total: number, rise = 0.35): Key[] {
  const keys: Key[] = [];
  if (from > 0) keys.push({ t: 0, v: '0' });
  keys.push({ t: from, v: '0' }, { t: Math.min(from + rise, to), v: '1' });
  if (to < total) keys.push({ t: to, v: '1' }, { t: Math.min(to + rise, total), v: '0' });
  if (keys[keys.length - 1].t < total) keys.push({ t: total, v: keys[keys.length - 1].v });
  return dedupe(keys);
}
function dedupe(keys: Key[]): Key[] {
  const out: Key[] = [];
  for (const k of keys) { const last = out[out.length - 1]; if (last && k.t <= last.t) { if (k.t === last.t) out[out.length - 1] = k; continue; } out.push(k); }
  return out;
}

export interface Words { headline: string; advice: string }
export interface Options {
  scenes: Scene[]; words: Words[]; dir?: 'ltr' | 'rtl'; label: string;
  /** About how many characters fit on one line of the headline and of the advice, for this language's script. */
  fit?: [number, number];
}

/** Break a line into lines of about `max` characters, on spaces. */
export function wrap(text: string, max: number): string[] {
  const lines: string[] = []; let line = '';
  for (const word of text.split(/\s+/)) {
    if (line && (line + ' ' + word).length > max) { lines.push(line); line = word; } else line = line ? line + ' ' + word : word;
  }
  if (line) lines.push(line);
  return lines;
}

/** The whole figure as an SVG string: the head on the left, the words on the right (mirrored for right-to-left languages). */
export function explainerSvg(o: Options): string {
  const count = o.scenes.length, total = count * SCENE, rtl = o.dir === 'rtl';
  const [fitHead, fitSay] = o.fit ?? [15, 28];
  const neutral: Hair = { top: 0.3, fringe: 0, sides: 0.5, nape: 0.3 };
  const heads = o.scenes.map((s) => headPath(s.head));
  const afters = o.scenes.map((s) => hairPath({ ...neutral, ...s.hair }, s.head));
  const ears = o.scenes.map((s) => earOf(s.head));
  // The head changes at the start of each scene; the hair goes back to a usual cut, then to the cut that suits the case.
  const headKeys: Key[] = [], hairKeys: Key[] = [], earKeys: Record<'cx' | 'cy' | 'rx' | 'ry', Key[]> = { cx: [], cy: [], rx: [], ry: [] };
  o.scenes.forEach((s, i) => {
    const t0 = i * SCENE, prev = (i + count - 1) % count;
    headKeys.push({ t: t0, v: heads[prev] }, { t: t0 + IN, v: heads[i] });
    hairKeys.push({ t: t0, v: afters[prev] }, { t: t0 + IN, v: hairPath(neutral, s.head) }, { t: t0 + CHANGE[0], v: hairPath(neutral, s.head) }, { t: t0 + CHANGE[1], v: afters[i] });
    for (const k of ['cx', 'cy', 'rx', 'ry'] as const) earKeys[k].push({ t: t0, v: String(ears[prev][k]) }, { t: t0 + IN, v: String(ears[i][k]) });
  });
  headKeys.push({ t: total, v: heads[count - 1] });
  hairKeys.push({ t: total, v: afters[count - 1] });
  for (const k of ['cx', 'cy', 'rx', 'ry'] as const) earKeys[k].push({ t: total, v: String(ears[count - 1][k]) });
  const last = ears[count - 1];

  const cues = o.scenes.map((s, i) => {
    const mark = cueMarkup(s.cue ?? 'none', { ...neutral, ...s.hair });
    if (!mark) return '';
    const t0 = i * SCENE;
    return `<g opacity="0">${mark}${anim('opacity', fade(t0 + CHANGE[0] + 0.2, t0 + SCENE - 0.35, total, 0.3), total, false)}</g>`;
  }).join('');
  // Each scene's words appear per scene, in a column beside the head.
  const x = rtl ? 1140 : 640, anchor = 'start'; // in a right-to-left SVG, "start" is the right-hand side
  const texts = o.words.map((w, i) => {
    const t0 = i * SCENE;
    const head = wrap(w.headline, fitHead).map((l, k) => `<tspan x="${x}" dy="${k ? 76 : 0}">${esc(l)}</tspan>`).join('');
    const headLines = wrap(w.headline, fitHead).length;
    const sayY = 248 + 76 * headLines;
    const say = wrap(w.advice, fitSay).map((l, k) => `<tspan x="${x}" dy="${k ? 50 : 0}">${esc(l)}</tspan>`).join('');
    return `<text class="head" x="${x}" y="236" text-anchor="${anchor}" opacity="0">${head}${anim('opacity', fade(t0 + 0.2, t0 + SCENE - 0.35, total), total, false)}</text>` +
      `<text class="say" x="${x}" y="${sayY}" text-anchor="${anchor}" opacity="0">${say}${anim('opacity', fade(t0 + CHANGE[0], t0 + SCENE - 0.35, total), total, false)}</text>`;
  }).join('');
  const dots = o.scenes.map((_, i) => {
    const t0 = i * SCENE, cx = rtl ? 1140 - 10 - i * 30 : 640 + 10 + i * 30;
    return `<circle cx="${cx}" cy="700" r="7" fill="#fff" opacity="0.25">${anim('opacity', fade(t0, t0 + SCENE, total, 0.2).map((k) => ({ t: k.t, v: k.v === '1' ? '1' : '0.25' })), total, false)}</circle>`;
  }).join('');
  const line = 'stroke="#f2f2f2" stroke-width="7" stroke-linejoin="round"';

  return `<svg class="explain" viewBox="0 0 1200 800" direction="${rtl ? 'rtl' : 'ltr'}" role="img" aria-label="${esc(o.label)}" xmlns="http://www.w3.org/2000/svg">` +
    `<title>${esc(o.label)}</title>` +
    `<rect width="1200" height="800" rx="12" fill="#0d0d0d"/>` +
    `<g transform="translate(${rtl ? -60 : 20} 112) scale(0.8)">` +
    `<path fill="#2a2a2a" ${line} d="${heads[count - 1]}">${anim('d', headKeys, total)}</path>` +
    facePath(o.scenes[0].head) +
    `<ellipse fill="#2a2a2a" ${line} cx="${last.cx}" cy="${last.cy}" rx="${last.rx}" ry="${last.ry}">` +
    (['cx', 'cy', 'rx', 'ry'] as const).map((k) => anim(k, earKeys[k], total)).join('') + `</ellipse>` +
    `<path fill="none" stroke="#f2f2f2" stroke-width="5" stroke-linecap="round" d="M${n(last.cx + last.rx * 0.45)} ${n(last.cy - last.ry * 0.5)}q${n(-last.rx * 0.9)} ${n(last.ry * 0.3)} ${n(-last.rx * 0.1)} ${n(last.ry * 1.05)}"/>` +
    `<path fill="#f2f2f2" stroke="#0d0d0d" stroke-width="5" stroke-linejoin="round" d="${afters[count - 1]}">${anim('d', hairKeys, total)}</path>` +
    cues + `</g>` + texts + dots +
    `<rect x="0.5" y="0.5" width="1199" height="799" rx="12" fill="none" stroke="rgba(255,255,255,0.12)"/></svg>`;
}

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
