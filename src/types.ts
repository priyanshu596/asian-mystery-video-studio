export interface WordTiming {
  word: string;
  startMs: number;
  endMs: number;
}

export interface CaptionChunk {
  text: string;
  startMs: number;
  endMs: number;
  words: WordTiming[];
}

export type CameraMotion =
  | 'slow_push_in'
  | 'slow_pull_out'
  | 'drift_left'
  | 'drift_right'
  | 'handheld_dread'
  | 'vertigo_creeping';

export type AtmosphereType = 'fog' | 'rain' | 'snow' | 'dust' | 'none';

export interface TimelineScene {
  id: string;
  beat: string;
  narration: string;
  image: string;
  video?: string | null;
  cameraMotion: CameraMotion;
  atmosphere: AtmosphereType;
  colorGrade?: string;
  chyron?: string | null;
  chapterTitle?: string | null;
  startFrame: number;
  durationInFrames: number;
  startMs: number;
  endMs: number;
  words: WordTiming[];
}

export interface EpisodeTimeline {
  id: string;
  slug: string;
  title: string;
  subtitle: string;
  country: string;
  region: string;
  year: string;
  coordinates: string;
  category: string;
  closingQuestion: string;
  caseStatus: string;
  accentColor: string;
  fps: number;
  width: number;
  height: number;
  durationInFrames: number;
  durationSeconds: number;
  audioTrack: string;
  captions: CaptionChunk[];
  scenes: TimelineScene[];
}
