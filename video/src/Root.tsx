import React from 'react'
import { Composition } from 'remotion'
import { Demo, T } from './Demo'

export const Root: React.FC = () => <Composition id="MuayinDemo" component={Demo} durationInFrames={T.total} fps={30} width={1920} height={1080} />
