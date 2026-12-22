import React from 'react';
import {AbsoluteFill, useCurrentFrame, random} from 'remotion';

export const Vignette: React.FC = () => <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,.62) 100%)', pointerEvents: 'none'}} />;

/** Animated film grain made from deterministic noise dots (no external assets). */
export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.07}) => {
  const f = useCurrentFrame();
  const dots = React.useMemo(() => Array.from({length: 90}, (_, i) => i), []);
  return (
    <AbsoluteFill style={{opacity, mixBlendMode: 'overlay', pointerEvents: 'none'}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <filter id={`n${f % 4}`}><feTurbulence type="fractalNoise" baseFrequency={0.8 + (f % 4) * 0.07} numOctaves={2} seed={f % 7} /></filter>
        <rect width="100%" height="100%" filter={`url(#n${f % 4})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** Full-frame warm flash used as a light-wipe between scenes. */
export const LightFlash: React.FC<{at: number; len?: number}> = ({at, len = 14}) => {
  const f = useCurrentFrame(); const t = (f - at) / len;
  if (t < 0 || t > 1) return null;
  const o = Math.sin(Math.PI * t);
  return <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 55%, rgba(255,196,118,.95), rgba(255,157,60,.0) 70%)', opacity: o * 0.8, mixBlendMode: 'screen'}} />;
};

export const Fade: React.FC<{children: React.ReactNode; inF?: number; outAt?: number; outF?: number}> = ({children, inF = 15, outAt, outF = 15}) => {
  const f = useCurrentFrame();
  const a = Math.min(1, f / inF) * (outAt === undefined ? 1 : Math.max(0, Math.min(1, (outAt + outF - f) / outF)));
  return <AbsoluteFill style={{opacity: a}}>{children}</AbsoluteFill>;
};
