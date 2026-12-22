import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate} from 'remotion';
import {SCENES, OVERLAP, FPS} from './timing';
import {Scene1, Scene2, Scene3, Scene4, Scene5, Scene6, Scene7} from './scenes/Scenes';
import {Subtitles} from './components/Subtitles';
import {Vignette, Grain, LightFlash, Fade} from './components/Overlays';
import manifest from './data/manifest.json';
import vo from './data/voiceover.json';
import {C} from './theme';

const audio = (manifest as {audio: Record<string, boolean>}).audio;

export const Launch: React.FC<{subs?: 'ar' | 'en' | 'both' | 'none'}> = ({subs = 'ar'}) => {
  const f = useCurrentFrame();
  const list: [keyof typeof SCENES, React.FC][] = [['s1', Scene1], ['s2', Scene2], ['s3', Scene3], ['s4', Scene4], ['s5', Scene5], ['s6', Scene6], ['s7', Scene7]];
  // music ducks under the voice-over
  const t = f / FPS;
  const talking = (vo.lines as {start: number; end: number}[]).some((l) => t >= l.start - 0.2 && t <= l.end + 0.2);
  const musicVol = interpolate(Math.min(1, Math.max(0, t / 2)), [0, 1], [0, 1]) * (talking ? 0.2 : 0.55) * interpolate(t, [60, 66], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: C.bg}}>
      {list.map(([k, S], i) => {
        const s = SCENES[k]; const dur = s.dur + (i < list.length - 1 ? OVERLAP : 0);
        return <Sequence key={k} from={s.from} durationInFrames={dur}><Fade inF={i === 0 ? 1 : OVERLAP} outAt={s.dur} outF={OVERLAP}><S /></Fade></Sequence>;
      })}
      <LightFlash at={SCENES.s2.from - 8} /><LightFlash at={SCENES.s4.from - 6} len={12} /><LightFlash at={SCENES.s7.from - 6} len={12} />
      <Vignette /><Grain />
      {subs !== 'none' && <Subtitles lang={subs} />}
      {audio['music.mp3'] && <Audio src={staticFile('audio/music.mp3')} volume={musicVol} />}
      {audio['voiceover.mp3'] && <Audio src={staticFile('audio/voiceover.mp3')} volume={1} />}
    </AbsoluteFill>
  );
};
