// The animated explainers: which post has one, its scenes, and the words in a language.
// Scenes come from src/data/explain.json; the words from src/i18n/text/<lang>.json ("explain"), English when a
// language has none yet; the frames from public/explain (made by tools/frames.py). A scene whose frame is not
// made yet is left out, and a post whose frames are all missing has no explainer yet (its drawing stays).
import explainers from './data/explain.json';
import { text, type Lang } from './site';

export type Cue = 'up' | 'down' | 'forward' | 'back' | 'tick' | 'cross' | 'oval' | 'round' | 'square' | 'oblong' | 'heart' | 'diamond' | 'triangle';
interface Scene { frame: string; cue?: Cue; at?: [number, number]; size?: number; text?: number }
interface One { frames: string; scenes: Scene[] }
export interface Shown extends Scene { headline: string; advice: string; src: string }
type Lines = Record<string, [string, string][]>;

const made = new Set(Object.keys(import.meta.glob('/public/explain/*-1280.webp')).map((f) => f.replace('/public', '')));

export const scenesOf = (slug: string, lang: Lang): Shown[] => {
  const one = (explainers as Record<string, One>)[slug];
  const words = (text[lang] as { explain?: Lines }).explain?.[slug] ?? (text.en as { explain?: Lines }).explain?.[slug] ?? [];
  if (!one || words.length !== one.scenes.length) return [];
  return one.scenes
    .map((s, i) => ({ ...s, headline: words[i][0], advice: words[i][1], src: `/explain/${one.frames}-${s.frame}` }))
    .filter((s) => made.has(`${s.src}-1280.webp`));
};

// The arrow, tick or face-shape outline drawn beside the man, in a 100 x 100 box.
export const shapes: Record<Cue, string> = {
  up: 'M50 88 V18 M28 40 L50 18 L72 40',
  down: 'M50 12 V82 M28 60 L50 82 L72 60',
  forward: 'M12 50 H82 M60 28 L82 50 L60 72',
  back: 'M88 50 H18 M40 28 L18 50 L40 72',
  tick: 'M18 54 L42 76 L84 26',
  cross: 'M26 26 L74 74 M74 26 L26 74',
  oval: 'M50 12 C68 12 76 34 76 50 C76 68 68 88 50 88 C32 88 24 68 24 50 C24 34 32 12 50 12 Z',
  round: 'M50 14 A36 36 0 1 1 49.9 14 Z',
  square: 'M28 14 H72 Q82 14 82 24 V76 Q82 86 72 86 H28 Q18 86 18 76 V24 Q18 14 28 14 Z',
  oblong: 'M34 8 H66 Q78 8 78 20 V80 Q78 92 66 92 H34 Q22 92 22 80 V20 Q22 8 34 8 Z',
  heart: 'M24 26 Q24 12 38 12 H62 Q76 12 76 26 Q76 58 50 88 Q24 58 24 26 Z',
  diamond: 'M50 10 Q78 34 78 52 Q78 70 50 90 Q22 70 22 52 Q22 34 50 10 Z',
  triangle: 'M40 12 H60 Q68 12 70 22 L80 76 Q82 88 70 88 H30 Q18 88 20 76 L30 22 Q32 12 40 12 Z',
};
