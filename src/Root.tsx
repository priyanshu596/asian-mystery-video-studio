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
  fps: 24,
  width: 1080,
  height: 1920,
  durationInFrames: 1080,
  durationSeconds: 45,
  audioTrack: 'episodes/01-beijing-bus-375/audio/final_mix.mp3',
  captions: [],
  scenes: [
    {
      id: 'scene_01',
      beat: 'cold_open',
      narration: '',
      image: 'episodes/01-beijing-bus-375/scenes/scene_01.jpg',
      cameraMotion: 'slow_push_in',
      atmosphere: 'fog',
      startFrame: 0,
      durationInFrames: 1080,
      startMs: 0,
      endMs: 45000,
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

const EPISODE_COMPOSITIONS: Array<{ id: string; slug: string }> = [
  { id: 'Bus375Beijing', slug: '01-beijing-bus-375' },
  { id: 'RoopkundSkeletonLake', slug: '02-roopkund-skeleton-lake' },
  { id: 'KuldharaCurseEN', slug: '03-en-kuldhara-curse' },
  { id: 'LopNurPengJiamuEN', slug: '04-en-lop-nur-peng-jiamu' },
  { id: 'InunakiTunnelEN', slug: '05-en-inunaki-tunnel' },
  { id: 'BhangarhFortHI', slug: '06-hi-bhangarh-fort' },
  { id: 'JatingaValleyHI', slug: '07-hi-jatinga-valley' },
  { id: 'FengmenVillageHI', slug: '08-hi-fengmen-village' },
  { id: 'ShaniwarWadaV2HI', slug: '09-v2-hi-shaniwar-wada' },
  { id: 'BeijingGhostSubwayV2EN', slug: '10-v2-en-beijing-ghost-subway' },
];

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {EPISODE_COMPOSITIONS.map((ep) => (
        <Composition
          key={ep.id}
          id={ep.id}
          component={MysteryEpisode}
          durationInFrames={1080}
          fps={24}
          width={1080}
          height={1920}
          defaultProps={{ timeline: FALLBACK_TIMELINE }}
          calculateMetadata={() => loadTimelineMetadata(ep.slug)}
        />
      ))}
    </>
  );
};
