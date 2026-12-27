import React from 'react';
import { Composition, staticFile } from 'remotion';
import { MysteryEpisode, MysteryEpisodeProps } from './compositions/MysteryEpisode';
import { EpisodeTimeline } from './types';

const FALLBACK_TIMELINE: EpisodeTimeline = {
  id: 'placeholder',
  slug: '01-beijing-bus-375',
  title: 'Asian Mystery Archive',
  subtitle: '',
  country: 'Asia',
  region: 'Archive',
  year: '1995',
  coordinates: '',
  category: 'unsolved',
  closingQuestion: 'What really happened?',
  caseStatus: 'UNSOLVED',
  accentColor: '#c83e2b',
  fps: 30,
  width: 1080,
  height: 1920,
  durationInFrames: 1800,
  durationSeconds: 60,
  audioTrack: 'episodes/01-beijing-bus-375/audio/final_mix.mp3',
  captions: [],
  scenes: [
    {
      id: 'scene_01',
      beat: 'cold_open',
      narration: '',
      image: 'episodes/01-beijing-bus-375/scenes/scene_01.png',
      cameraMotion: 'slow_push_in',
      atmosphere: 'fog',
      startFrame: 0,
      durationInFrames: 1800,
      startMs: 0,
      endMs: 60000,
      words: [],
    },
  ],
};

async function loadTimelineMetadata(slug: string): Promise<{
  durationInFrames: number;
  fps: number;
  width: number;
  height: number;
  props: MysteryEpisodeProps;
}> {
  const res = await fetch(staticFile(`episodes/${slug}/timeline.json`));
  const timeline = (await res.json()) as EpisodeTimeline;
  return {
    durationInFrames: timeline.durationInFrames,
    fps: timeline.fps,
    width: timeline.width,
    height: timeline.height,
    props: { timeline },
  };
}

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Bus375Beijing"
        component={MysteryEpisode}
        durationInFrames={1800}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ timeline: FALLBACK_TIMELINE }}
        calculateMetadata={() => loadTimelineMetadata('01-beijing-bus-375')}
      />
      <Composition
        id="RoopkundSkeletonLake"
        component={MysteryEpisode}
        durationInFrames={1800}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ timeline: FALLBACK_TIMELINE }}
        calculateMetadata={() => loadTimelineMetadata('02-roopkund-skeleton-lake')}
      />
    </>
  );
};
