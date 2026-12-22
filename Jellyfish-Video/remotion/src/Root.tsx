import React from 'react';
import {Composition, Still} from 'remotion';
import {Launch} from './Launch';
import {TOTAL, FPS} from './timing';

export const Root: React.FC = () => (
  <>
    <Composition id="JellyfishLaunch" component={Launch} durationInFrames={TOTAL} fps={FPS} width={1920} height={1080} defaultProps={{subs: 'ar' as const}} />
    <Composition id="JellyfishLaunchEN" component={Launch} durationInFrames={TOTAL} fps={FPS} width={1920} height={1080} defaultProps={{subs: 'en' as const}} />
    <Composition id="JellyfishLaunchVertical" component={Launch} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{subs: 'ar' as const}} />
  </>
);
