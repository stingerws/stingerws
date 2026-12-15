import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, Sequence} from 'remotion';
import {BlenderLayer, Bloom} from '../components/BlenderLayer';
import {ArabicTitle, Hairline, Latin} from '../components/Typography';
import {Logo} from '../components/Logo';
import {PhotoReveal} from '../components/PhotoReveal';
import {Dashboard} from '../components/Dashboard';
import {LightFlash} from '../components/Overlays';
import {AR, LAT, C, ease, easeOut} from '../theme';
import {BRAND} from '../data/brand';

const center: React.CSSProperties = {display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'};

export const Scene1: React.FC = () => (
  <AbsoluteFill>
    <Bloom><BlenderLayer id="s01" push={0.05} /></Bloom>
    <AbsoluteFill style={{...center, justifyContent: 'flex-end', paddingBottom: '17%'}}>
      <ArabicTitle text="الضوء يصنع الهوية" start={62} size={104} />
      <div style={{height: 22}} /><Hairline start={80} width={420} />
    </AbsoluteFill>
  </AbsoluteFill>
);

const X: React.FC = () => <svg width="34" height="34" viewBox="0 0 34 34"><path d="M6 6 28 28M28 6 6 28" stroke="#ff6b4a" strokeWidth="4" strokeLinecap="round" /></svg>;
export const Scene2: React.FC = () => {
  const f = useCurrentFrame(); const items = ['كشّافات متفرّقة', 'تفاصيل مسطّحة', 'هوية ضائعة'];
  return (
    <AbsoluteFill>
      <BlenderLayer id="s02" dim={0.1} push={0.08} />
      <AbsoluteFill style={{background: 'linear-gradient(270deg, rgba(5,7,13,.86) 0%, rgba(5,7,13,.2) 55%, rgba(5,7,13,0) 100%)'}} />
      <div dir="rtl" style={{position: 'absolute', right: '7%', top: '17%', width: '40%'}}>
        <ArabicTitle text="إضاءة بلا فكرة" start={10} size={92} align="right" />
        <div style={{height: 36}} />
        {items.map((t, i) => {
          const a = easeOut((f - 58 - i * 26) / 22);
          return (
            <div key={t} style={{display: 'flex', alignItems: 'center', gap: 22, padding: '20px 28px', marginBottom: 20, borderRadius: 22, background: 'rgba(255,255,255,.06)', border: '1px solid rgba(255,120,90,.3)', backdropFilter: 'blur(16px)', fontFamily: AR, fontSize: 46, fontWeight: 600, color: C.ink, opacity: a, transform: `translateX(${(1 - a) * 90}px)`}}>
              <X />{t}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Scene3: React.FC = () => {
  const f = useCurrentFrame(); const conv = 1 - ease((f - 95) / 30); const photo = ease((f - 88) / 26);
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, opacity: conv}}><Bloom><BlenderLayer id="s03" push={0.04} /></Bloom></div>
      <div style={{position: 'absolute', inset: 0, opacity: photo}}><PhotoReveal file="photo_facade.png" start={96} dur={70} zoom={[1.02, 1.12]} pan={[2.5, 0]} /></div>
      <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(5,7,13,.82) 0%, rgba(5,7,13,0) 42%)', opacity: photo}} />
      <div style={{position: 'absolute', top: '6%', left: 0, right: 0, ...center, opacity: ease((f - 20) / 30) * (1 - 0.0)}}>
        <Logo start={22} size={f < 100 ? 360 : 190} />
        <div style={{height: 12}} /><Latin size={26}>{BRAND.subEn}</Latin>
      </div>
      <AbsoluteFill style={{...center, justifyContent: 'flex-end', paddingBottom: '15%'}}>
        <ArabicTitle text="نصمّم الضوء كما يُصمَّم المعمار" start={112} size={84} />
      </AbsoluteFill>
      <LightFlash at={86} />
    </AbsoluteFill>
  );
};

const LAYERS = ['إضاءة أرضية صاعدة', 'غسيل ضوئي ناعم', 'خطوط ضوء خفيّة', 'مشربيّات مضاءة', 'إضاءة المدخل'];
export const Scene4: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Bloom amount={0.5}><BlenderLayer id="s04" push={0.03} /></Bloom>
      <AbsoluteFill style={{background: 'linear-gradient(270deg, rgba(5,7,13,.8) 0%, rgba(5,7,13,0) 48%)'}} />
      <div dir="rtl" style={{position: 'absolute', right: '6%', top: '15%', width: '34%'}}>
        <ArabicTitle text="طبقةٌ فوق طبقة" start={6} size={88} align="right" />
        <div style={{height: 30}} />
        {LAYERS.map((t, i) => {
          const a = easeOut((f - 30 - i * 34) / 22);
          return (
            <div key={t} style={{display: 'flex', alignItems: 'center', gap: 20, marginBottom: 18, opacity: a, transform: `translateX(${(1 - a) * 70}px)`}}>
              <div style={{fontFamily: LAT, fontSize: 24, color: C.gold, width: 46, height: 46, borderRadius: 23, border: `1px solid ${C.glassLine}`, ...center, boxShadow: `0 0 ${24 * a}px rgba(255,157,60,.5)`}}>{i + 1}</div>
              <div style={{fontFamily: AR, fontSize: 40, fontWeight: 600, color: C.ink}}>{t}</div>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: '5%', bottom: '10%', display: 'flex', gap: 22}}>
        {[['photo_jali.png', 190], ['photo_entrance.jpeg', 250]].map(([file, st], i) => {
          const a = easeOut((f - (st as number)) / 28);
          return <div key={file} style={{width: 330, height: 200, borderRadius: 22, overflow: 'hidden', border: `1px solid ${C.glassLine}`, opacity: a, transform: `translateY(${(1 - a) * 40}px)`, boxShadow: '0 20px 60px rgba(0,0,0,.5)'}}><Img src={staticFile('assets/' + file)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></div>;
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Scene5: React.FC = () => (
  <AbsoluteFill>
    <BlenderLayer id="s05" dim={0.35} blur={6} push={0.05} />
    <AbsoluteFill style={{background: 'rgba(5,7,13,.45)'}} />
    <Dashboard />
  </AbsoluteFill>
);

const PHOTOS: {file: string; cap: string; zoom: [number, number]; pan: [number, number]}[] = [
  {file: 'photo_jali.png', cap: 'مشربيّات تتنفّس الضوء', zoom: [1.02, 1.14], pan: [-2, 0]},
  {file: 'photo_entrance.jpeg', cap: 'مدخلٌ يستقبلك بدفء', zoom: [1.02, 1.12], pan: [0, -2]},
  {file: 'photo_corner.png', cap: 'قوسٌ وضوءٌ وظلال', zoom: [1.02, 1.12], pan: [2, 0]},
  {file: 'photo_east.png', cap: 'تفاصيلٌ تُرى بالليل', zoom: [1.04, 1.12], pan: [-3, 0]},
];
export const Scene6: React.FC = () => {
  const f = useCurrentFrame(); const step = 66;
  return (
    <AbsoluteFill style={{background: '#02030a'}}>
      {PHOTOS.map((p, i) => (
        <Sequence key={p.file} from={i * step} durationInFrames={step + 14}>
          <FadeIn><PhotoReveal file={p.file} start={4} dur={36} zoom={p.zoom} pan={p.pan} /></FadeIn>
        </Sequence>
      ))}
      <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(5,7,13,.78) 0%, rgba(5,7,13,0) 38%)'}} />
      <div style={{position: 'absolute', top: '7%', left: 0, right: 0, ...center}}>
        <ArabicTitle text="مشروعٌ حقيقي يضيء بهويّته" start={8} size={66} />
      </div>
      <div style={{position: 'absolute', bottom: '18%', left: 0, right: 0, ...center}}>
        {PHOTOS.map((p, i) => {
          const t = f - i * step; const a = easeOut((t - 18) / 14) * (1 - ease((t - (step - 8)) / 10));
          return <div key={p.cap} dir="rtl" style={{position: 'absolute', fontFamily: AR, fontWeight: 800, fontSize: 56, color: C.ink, opacity: a, transform: `translateY(${(1 - a) * 18}px)`, textShadow: '0 4px 30px rgba(0,0,0,.7)'}}>{p.cap}</div>;
        })}
      </div>
    </AbsoluteFill>
  );
};
const FadeIn: React.FC<{children: React.ReactNode}> = ({children}) => { const f = useCurrentFrame(); return <AbsoluteFill style={{opacity: Math.min(1, f / 12)}}>{children}</AbsoluteFill>; };

export const Scene7: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Bloom amount={0.6}><BlenderLayer id="s07" push={0.04} /></Bloom>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 46%, rgba(5,7,13,.55) 0%, rgba(5,7,13,.1) 60%)'}} />
      <AbsoluteFill style={{...center, paddingBottom: '4%'}}>
        <Logo start={60} size={400} />
        <div style={{height: 26}} />
        <ArabicTitle text={BRAND.nameAr} start={96} size={92} />
        <div style={{height: 14}} /><Hairline start={112} width={520} />
        <div style={{height: 22}} />
        <ArabicTitle text={BRAND.taglineAr} start={128} size={46} weight={600} color={C.gold} glow={false} />
        <div style={{height: 52, }} />
        <div style={{opacity: easeOut((f - 170) / 25), ...center, gap: 10}}>
          <Latin size={34} color={C.ink} spacing={0.14}>{BRAND.phone}</Latin>
          <Latin size={30} spacing={0.14} style={{textTransform: 'none'}}>{BRAND.site}</Latin>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
