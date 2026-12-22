import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {ease} from '../theme';

/** A real project photo that starts unlit and lights up from the bottom to the top (same idea as the reference film).
 *  The photo is never altered geometrically: only brightness mask + a slow push/pan. */
export const PhotoReveal: React.FC<{file: string; start?: number; dur?: number; zoom?: [number, number]; pan?: [number, number]; fit?: 'cover' | 'contain'; origin?: string}> =
({file, start = 0, dur = 55, zoom = [1.04, 1.16], pan = [0, 0], fit = 'cover', origin = '50% 50%'}) => {
  const f = useCurrentFrame(); const p = ease((f - start) / dur); const u = Math.min(1, Math.max(0, f / 240));
  const sc = zoom[0] + (zoom[1] - zoom[0]) * ease(u); const px = pan[0] * ease(u); const py = pan[1] * ease(u);
  const edge = p * 130 - 15;   // percent from the bottom
  const img = (extra: React.CSSProperties) => <Img src={staticFile('assets/' + file)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: fit, transformOrigin: origin, transform: `translate(${px}%, ${py}%) scale(${sc})`, ...extra}} />;
  return (
    <AbsoluteFill style={{background: '#02030a', overflow: 'hidden'}}>
      {img({filter: 'brightness(.16) saturate(.55) contrast(1.05)'})}
      <AbsoluteFill style={{WebkitMaskImage: `linear-gradient(to top, #000 ${Math.max(0, edge - 22)}%, transparent ${edge + 22}%)`, maskImage: `linear-gradient(to top, #000 ${Math.max(0, edge - 22)}%, transparent ${edge + 22}%)`}}>
        {img({filter: 'brightness(1.04) contrast(1.03)'})}
      </AbsoluteFill>
      <AbsoluteFill style={{mixBlendMode: 'screen', opacity: 0.35 * p, filter: 'blur(26px) brightness(1.6)'}}>{img({})}</AbsoluteFill>
    </AbsoluteFill>
  );
};
