import React from 'react';
import {Img, staticFile, useCurrentFrame, interpolate} from 'remotion';
import {C, easeOut} from '../theme';

/** The Jellyfish mark (white PNG from the deck) with a bloom-in and a slow breathing glow. */
export const Logo: React.FC<{start?: number; size?: number; glow?: number}> = ({start = 0, size = 320, glow = 1}) => {
  const f = useCurrentFrame(); const t = easeOut((f - start) / 40); const breathe = 0.6 + 0.4 * Math.sin((f - start) / 18);
  return (
    <div style={{position: 'relative', width: size, height: size * 0.954, opacity: t, transform: `scale(${0.86 + 0.14 * t})`}}>
      <Img src={staticFile('assets/logo_white.png')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'contain', filter: `blur(${size * 0.09}px) brightness(1.6)`, opacity: 0.7 * glow * breathe, mixBlendMode: 'screen'}} />
      <Img src={staticFile('assets/logo_white.png')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'contain', filter: `drop-shadow(0 0 ${size * 0.05}px ${C.gold})`}} />
    </div>
  );
};
