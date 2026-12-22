import React from 'react';
import {Img, staticFile, useCurrentFrame} from 'remotion';
import {AR, LAT, C, ease, easeOut} from '../theme';
import {LUX, CUES} from '../data/brand';

const glass: React.CSSProperties = {background: C.glass, border: `1px solid ${C.glassLine}`, borderRadius: 26, backdropFilter: 'blur(22px)', boxShadow: '0 30px 80px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.08)'};

const Count: React.FC<{to: [number, number]; start: number}> = ({to, start}) => {
  const f = useCurrentFrame(); const t = easeOut((f - start) / 50);
  const a = Math.round(to[0] * t), b = Math.round(to[1] * t);
  return <span dir="ltr">{to[0] === to[1] ? a : `${a}–${b}`}</span>;
};

/** Lighting-design dashboard: zone lux cards, the heat-map study from the deck, and the staged cue timeline.
 *  Values are the design levels printed in the deck; this is an illustrative visualisation, not live telemetry. */
export const Dashboard: React.FC = () => {
  const f = useCurrentFrame(); const enter = easeOut(f / 30);
  return (
    <div dir="rtl" style={{position: 'absolute', inset: '5% 6% 19% 6%', display: 'grid', gridTemplateColumns: '1.05fr 1.2fr', gridTemplateRows: 'auto minmax(0, 1fr) auto', gap: 28, opacity: enter, transform: `translateY(${(1 - enter) * 40}px) scale(${0.97 + 0.03 * enter})`, fontFamily: AR, color: C.ink}}>
      <div style={{gridColumn: '1 / -1', display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
        <div style={{fontSize: 54, fontWeight: 900}}>لوحة تصميم الإضاءة</div>
        <div dir="ltr" style={{fontFamily: LAT, fontSize: 22, letterSpacing: '.3em', color: C.mute}}>LIGHTING DESIGN DASHBOARD · ILLUSTRATIVE</div>
      </div>
      <div style={{display: 'flex', flexDirection: 'column', gap: 20, minHeight: 0}}>
        {LUX.map((z, i) => {
          const t = easeOut((f - 14 - i * 12) / 28); const bar = z.range[1] / 200;
          return (
            <div key={z.key} style={{...glass, padding: '22px 30px', opacity: t, transform: `translateX(${(1 - t) * 60}px)`, flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
                <div style={{fontSize: 34, fontWeight: 600, color: C.mute}}>{z.ar}</div>
                <div style={{fontFamily: LAT, fontSize: 70, fontWeight: 700, color: C.gold, textShadow: '0 0 30px rgba(255,170,70,.45)'}}><Count to={[z.range[0], z.range[1]]} start={22 + i * 12} /><span style={{fontSize: 28, marginInlineStart: 8, color: C.mute}}>lx</span></div>
              </div>
              <div style={{height: 8, background: 'rgba(255,255,255,.08)', borderRadius: 8, marginTop: 14, overflow: 'hidden'}}>
                <div style={{height: '100%', width: `${bar * 100 * ease((f - 30 - i * 12) / 40)}%`, marginInlineStart: 'auto', background: `linear-gradient(270deg, ${C.gold}, ${C.warm})`, borderRadius: 8, boxShadow: `0 0 18px ${C.warm}`}} />
              </div>
            </div>
          );
        })}
      </div>
      <div style={{...glass, padding: 18, display: 'flex', flexDirection: 'column', minHeight: 0, overflow: 'hidden', opacity: easeOut((f - 26) / 30)}}>
        <div style={{fontSize: 26, color: C.mute, padding: '4px 12px 12px'}}>دراسة مستويات الإضاءة</div>
        <div style={{flex: 1, minHeight: 0, borderRadius: 18, overflow: 'hidden', position: 'relative', background: '#000'}}>
          <Img src={staticFile('assets/study_heatmap.png')} style={{width: '100%', height: '100%', objectFit: 'contain', transform: `scale(${1.02 + 0.05 * ease(f / 300)})`}} />
          <div style={{position: 'absolute', top: 0, bottom: 0, width: 3, left: `${((f * 1.1) % 130) - 15}%`, background: `linear-gradient(180deg, transparent, ${C.gold}, transparent)`, boxShadow: `0 0 30px ${C.gold}`, opacity: 0.55}} />
        </div>
      </div>
      <div style={{gridColumn: '1 / -1', ...glass, padding: '22px 34px', opacity: easeOut((f - 50) / 30)}}>
        <div style={{fontSize: 26, color: C.mute, marginBottom: 14}}>تسلسل تشغيل الإضاءة</div>
        <div style={{display: 'flex', alignItems: 'center', gap: 0}}>
          {CUES.map((c, i) => {
            const on = ease((f - 90 - i * 22) / 20);
            return (
              <React.Fragment key={c}>
                <div style={{textAlign: 'center', minWidth: 150}}>
                  <div style={{width: 26, height: 26, borderRadius: 13, margin: '0 auto 10px', background: on > 0.05 ? C.gold : 'rgba(255,255,255,.14)', boxShadow: `0 0 ${34 * on}px ${C.warm}`, transform: `scale(${1 + 0.35 * Math.sin(Math.PI * on)})`}} />
                  <div style={{fontSize: 28, fontWeight: 600, color: on > 0.5 ? C.ink : C.mute}}>{c}</div>
                </div>
                {i < CUES.length - 1 && <div style={{flex: 1, height: 3, background: 'rgba(255,255,255,.1)', position: 'relative', top: -14}}><div style={{height: '100%', width: `${ease((f - 100 - i * 22) / 22) * 100}%`, marginInlineStart: 'auto', background: C.gold, boxShadow: `0 0 12px ${C.warm}`}} /></div>}
              </React.Fragment>
            );
          })}
        </div>
      </div>
    </div>
  );
};
