import React from 'react';
import {useCurrentFrame, useVideoConfig, interpolate} from 'remotion';
import vo from '../data/voiceover.json';
import {AR, LAT, C} from '../theme';

type Line = {id: number; start: number; end: number; ar: string; en: string};
export const Subtitles: React.FC<{lang?: 'ar' | 'en' | 'both'}> = ({lang = 'ar'}) => {
  const f = useCurrentFrame(); const {fps, width} = useVideoConfig(); const t = f / fps;
  const line = (vo.lines as Line[]).find((l) => t >= l.start - 0.1 && t <= l.end + 0.25);
  if (!line) return null;
  const a = interpolate(t, [line.start - 0.1, line.start + 0.2, line.end, line.end + 0.25], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const size = Math.round(width * 0.0225);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: '6.5%', display: 'flex', justifyContent: 'center', opacity: a, transform: `translateY(${(1 - a) * 10}px)`}}>
      <div style={{maxWidth: '78%', padding: `${size * 0.35}px ${size * 0.9}px`, borderRadius: size, background: 'rgba(5,7,13,.58)', backdropFilter: 'blur(14px)', border: `1px solid ${C.glassLine}`, textAlign: 'center'}}>
        {(lang === 'ar' || lang === 'both') && <div dir="rtl" style={{fontFamily: AR, fontWeight: 600, fontSize: size, color: C.ink, lineHeight: 1.5}}>{line.ar}</div>}
        {(lang === 'en' || lang === 'both') && <div dir="ltr" style={{fontFamily: LAT, fontWeight: 400, fontSize: size * 0.62, color: C.mute, marginTop: 4}}>{line.en}</div>}
      </div>
    </div>
  );
};
