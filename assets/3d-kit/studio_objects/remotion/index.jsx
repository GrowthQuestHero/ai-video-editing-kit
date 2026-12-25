import React from 'react'
import { Composition, Still, registerRoot } from 'remotion'
import TL from '@work/timeline.json'
import { Cover, Short } from './Short.jsx'
registerRoot(() => <><Composition id="Short" component={Short} durationInFrames={Math.round(TL.end * 30)} fps={30} width={1080} height={1920} /><Still id="Cover" component={Cover} width={1080} height={1920} /></>)
