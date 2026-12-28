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
  | 'vertigo_creeping'
  | 'punch_zoom'
  | 'whip_pan_left'
  | 'whip_pan_right';

export type AtmosphereType = 'fog' | 'rain' | 'snow' | 'dust' | 'none';

export interface ReticleCallout {
  xPct: number;
  yPct: number;
  label: string;
}

export interface TimelineScene {
  id: string;
  beat: string;
  narration: string;
  image: string;
  video?: string | null;
  cameraMotion: CameraMotion;
  atmosphere: AtmosphereType;
  colorGrade?: string;
  shockCut?: boolean;
  cctvCam?: string | null;
  callout?: ReticleCallout | null;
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
  language?: 'en' | 'hi';
  viralMode?: boolean;
  viralV2?: boolean;
  hookBanner?: string;
  dreadWords?: string[];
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
