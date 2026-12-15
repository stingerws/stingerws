import React from 'react';
import {useCurrentFrame, interpolate} from 'remotion';
import {AR, LAT, C, easeOut} from '../theme';

/** Arabic headline revealed word by word (RTL-safe: words are inline-blocks in an RTL flow, so the order reads right-to-left). */
export const ArabicTitle: React.FC<{text: string; start?: number; size?: number; weight?: number; color?: string; stagger?: number; align?: 'center' | 'right' | 'left'; glow?: boolean}> =
({text, start = 0, size = 96, weight = 900, color = C.ink, stagger = 5, align = 'center', glow = true}) => {
  const f = useCurrentFrame(); const words = text.split(' ');
  return (
    <div dir="rtl" style={{fontFamily: AR, fontSize: size, fontWeight: weight, color, textAlign: align, lineHeight: 1.25, textShadow: glow ? '0 0 40px rgba(255,170,70,.35)' : undefined}}>
      {words.map((w, i) => {
        const t = easeOut((f - start - i * stagger) / 18);
        return <span key={i} style={{display: 'inline-block', marginInline: '0.14em', opacity: t, transform: `translateY(${(1 - t) * 28}px)`, filter: `blur(${(1 - t) * 10}px)`}}>{w}</span>;
      })}
    </div>
  );
};

export const Hairline: React.FC<{start?: number; width?: number; dur?: number}> = ({start = 0, width = 360, dur = 30}) => {
  const f = useCurrentFrame(); const t = easeOut((f - start) / dur);
  return <div style={{height: 2, width: width * t, background: `linear-gradient(90deg, transparent, ${C.gold}, transparent)`, margin: '0 auto', opacity: t}} />;
};

export const Latin: React.FC<{children: React.ReactNode; size?: number; spacing?: number; color?: string; weight?: number; style?: React.CSSProperties}> = ({children, size = 30, spacing = 0.28, color = C.mute, weight = 500, style}) => (
  <div dir="ltr" style={{fontFamily: LAT, fontSize: size, letterSpacing: `${spacing}em`, color, fontWeight: weight, textTransform: 'uppercase', ...style}}>{children}</div>
);
