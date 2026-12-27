import React from 'react';
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { noise2D } from '@remotion/noise';
import { TimelineScene } from '../types';

interface CinematicShotProps {
  scene: TimelineScene;
  isFirst: boolean;
  isLast: boolean;
}

export const CinematicShot: React.FC<CinematicShotProps> = ({
  scene,
  isFirst,
  isLast,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = Math.max(scene.durationInFrames, 1);
  const progress = interpolate(frame, [0, dur], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.sin),
  });

  // Calibrated cinema camera motion (always oversized >= 1.12x to prevent edge reveal)
  let scale = 1.12;
  let tx = 0;
  let ty = 0;
  let rotate = 0;

  switch (scene.cameraMotion) {
    case 'slow_push_in':
      scale = interpolate(progress, [0, 1], [1.06, 1.19]);
      ty = interpolate(progress, [0, 1], [1.2, -1.2]);
      break;
    case 'slow_pull_out':
      scale = interpolate(progress, [0, 1], [1.20, 1.07]);
      ty = interpolate(progress, [0, 1], [-1.0, 1.2]);
      break;
    case 'drift_left':
      scale = interpolate(progress, [0, 1], [1.14, 1.18]);
      tx = interpolate(progress, [0, 1], [2.4, -2.4]);
      break;
    case 'drift_right':
      scale = interpolate(progress, [0, 1], [1.14, 1.18]);
      tx = interpolate(progress, [0, 1], [-2.4, 2.4]);
      break;
    case 'handheld_dread': {
      const t = frame / fps;
      scale = interpolate(progress, [0, 1], [1.10, 1.20]);
      tx = noise2D('hx', t * 0.45, 0.2) * 1.45;
      ty = noise2D('hy', 0.8, t * 0.45) * 1.15;
      rotate = noise2D('hr', t * 0.35, 1.7) * 0.55;
      break;
    }
    case 'vertigo_creeping':
      scale = interpolate(progress, [0, 1], [1.08, 1.24]);
      rotate = interpolate(progress, [0, 1], [-0.4, 0.55]);
      ty = interpolate(progress, [0, 1], [1.5, -1.8]);
      break;
  }

  // Subtle organic camera breathing on all non-handheld shots so no frame is ever dead-still
  if (scene.cameraMotion !== 'handheld_dread') {
    const t = frame / fps;
    tx += noise2D('bx', t * 0.22, 0.1) * 0.32;
    ty += noise2D('by', 0.4, t * 0.22) * 0.28;
  }

  // Smooth cinematic fade in / subtle dip out
  const fadeInFrames = isFirst ? 18 : 10;
  const fadeOutFrames = isLast ? 24 : 8;
  const opacity = interpolate(
    frame,
    [0, fadeInFrames, Math.max(fadeInFrames + 1, dur - fadeOutFrames), dur],
    [isFirst ? 0 : 0.18, 1, 1, isLast ? 0.15 : 0.25],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  return (
    <AbsoluteFill style={{ backgroundColor: '#050608', opacity }}>
      <AbsoluteFill
        style={{
          transform: `translate3d(${tx}%, ${ty}%, 0) scale(${scale}) rotate(${rotate}deg)`,
          transformOrigin: 'center center',
        }}
      >
        {scene.video ? (
          <OffthreadVideo
            src={staticFile(scene.video)}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            muted
          />
        ) : (
          <Img
            src={staticFile(scene.image)}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
