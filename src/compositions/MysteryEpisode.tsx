import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import { EpisodeTimeline } from '../types';
import { CinematicShot } from '../components/CinematicShot';
import { AtmosphereOverlay } from '../components/AtmosphereOverlay';
import { ArchivalOverlays } from '../components/ArchivalOverlays';

export type MysteryEpisodeProps = {
  timeline: EpisodeTimeline;
};

export const MysteryEpisode: React.FC<MysteryEpisodeProps> = ({ timeline }) => {
  const frame = useCurrentFrame();

  // Locate active scene for atmosphere & archival chyron synchronization
  const activeScene =
    timeline.scenes.find(
      (s) => frame >= s.startFrame && frame < s.startFrame + s.durationInFrames
    ) ?? timeline.scenes[timeline.scenes.length - 1];

  const sceneLocalFrame = Math.max(0, frame - activeScene.startFrame);

  return (
    <AbsoluteFill style={{ backgroundColor: '#040507' }}>
      {/* Mastered -14 LUFS Voice + Layered Horror Soundscape Track */}
      <Audio src={staticFile(timeline.audioTrack)} />

      {/* Audio-Anchored Photorealistic Cinema Scenes */}
      {timeline.scenes.map((scene, index) => (
        <Sequence
          key={scene.id}
          from={scene.startFrame}
          durationInFrames={scene.durationInFrames}
          name={`${scene.id} - ${scene.beat}`}
        >
          <CinematicShot
            scene={scene}
            isFirst={index === 0}
            isLast={index === timeline.scenes.length - 1}
            viralMode={Boolean(timeline.viralMode)}
          />
        </Sequence>
      ))}

      {/* Volumetric Mist / Rain / Himalayan Snow + 35mm Grain + Vignette */}
      <AtmosphereOverlay
        atmosphere={activeScene.atmosphere}
        accentColor={timeline.accentColor}
      />

      {/* Archival Case Header, Chyrons, Word-Synced Captions & Unsolved End Card */}
      <ArchivalOverlays
        timeline={timeline}
        activeScene={activeScene}
        sceneLocalFrame={sceneLocalFrame}
      />
    </AbsoluteFill>
  );
};
