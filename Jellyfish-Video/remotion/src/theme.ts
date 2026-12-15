import {loadFont as loadCairo} from '@remotion/google-fonts/Cairo';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
export const cairo = loadCairo('normal', {weights: ['400', '600', '800', '900'], subsets: ['arabic', 'latin']});
export const inter = loadInter('normal', {weights: ['400', '500', '700'], subsets: ['latin']});
export const AR = `${cairo.fontFamily}, sans-serif`;
export const LAT = `${inter.fontFamily}, ${cairo.fontFamily}, sans-serif`;
export const C = {
  bg: '#05070d', ink: '#f4ecde', mute: 'rgba(244,236,222,.62)', gold: '#ffc476', warm: '#ff9d3c',
  glass: 'rgba(255,255,255,.06)', glassLine: 'rgba(255,214,150,.28)', cool: '#8fb4ff',
};
export const ease = (t: number) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
export const easeOut = (t: number) => 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 3);
