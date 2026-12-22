import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame, interpolate} from 'remotion';
import manifest from '../data/manifest.json';

type M = {videos: Record<string, string>; stills: Record<string, string>};
const man = manifest as unknown as M;

/** Plays the rendered Blender clip `renders/sNN*.mp4`. If it has not been rendered yet, falls back to the still frame
 *  (slow push-in) and finally to a gradient, so the project always renders. */
export const BlenderLayer: React.FC<{id: string; dim?: number; push?: number; blur?: number}> = ({id, dim = 0, push = 0.06, blur = 0}) => {
  const f = useCurrentFrame();
  const v = man.videos[id]; const s = man.stills[id];
  const scale = 1 + push * Math.min(1, f / 300);
  const style: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover', filter: `brightness(${1 - dim}) blur(${blur}px)`};
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #1b1408 0%, #05070d 70%)'}}>
      {v ? <OffthreadVideo src={staticFile('renders/' + v)} style={style} muted />
        : s ? <Img src={staticFile('renders/' + s)} style={{...style, transform: `scale(${scale})`}} /> : null}
    </AbsoluteFill>
  );
};

/** Cheap bloom: a blurred, brightened copy of the whole frame screened on top (Blender's compositor glare needs a GPU box). */
export const Bloom: React.FC<{children: React.ReactNode; amount?: number}> = ({children, amount = 0.55}) => (
  <AbsoluteFill>
    <AbsoluteFill>{children}</AbsoluteFill>
    <AbsoluteFill style={{mixBlendMode: 'screen', opacity: amount, filter: 'blur(28px) brightness(1.5) saturate(1.2)'}}>{children}</AbsoluteFill>
  </AbsoluteFill>
);
