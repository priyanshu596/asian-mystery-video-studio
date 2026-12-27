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
  viralMode?: boolean;
}

export const CinematicShot: React.FC<CinematicShotProps> = ({
  scene,
  isFirst,
  isLast,
  viralMode = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = Math.max(scene.durationInFrames, 1);
  const progress = interpolate(frame, [0, dur], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.sin),
  });

  let scale = 1.12;
  let tx = 0;
  let ty = 0;
  let rotate = 0;

  switch (scene.cameraMotion) {
    case 'punch_zoom': {
      // Viral 0-second hook snap: aggressive punch-in settle then eerie creep
      const snap = interpolate(frame, [0, 7], [1.26, 1.11], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.out(Easing.cubic),
      });
      scale = snap + progress * 0.09;
      ty = interpolate(progress, [0, 1], [1.0, -1.5]);
      break;
    }
    case 'whip_pan_left': {
      const entry = interpolate(frame, [0, 6], [6.5, 2.2], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.out(Easing.cubic),
      });
      scale = 1.18 + progress * 0.05;
      tx = entry - progress * 4.2;
      break;
    }
    case 'whip_pan_right': {
      const entry = interpolate(frame, [0, 6], [-6.5, -2.2], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.out(Easing.cubic),
      });
      scale = 1.18 + progress * 0.05;
      tx = entry + progress * 4.2;
      break;
    }
    case 'slow_push_in':
      scale = interpolate(progress, [0, 1], [1.06, 1.21]);
      ty = interpolate(progress, [0, 1], [1.2, -1.2]);
      break;
    case 'slow_pull_out':
      scale = interpolate(progress, [0, 1], [1.22, 1.07]);
      ty = interpolate(progress, [0, 1], [-1.0, 1.2]);
      break;
    case 'drift_left':
      scale = interpolate(progress, [0, 1], [1.14, 1.19]);
      tx = interpolate(progress, [0, 1], [2.6, -2.6]);
      break;
    case 'drift_right':
      scale = interpolate(progress, [0, 1], [1.14, 1.19]);
      tx = interpolate(progress, [0, 1], [-2.6, 2.6]);
      break;
    case 'handheld_dread': {
      const t = frame / fps;
      scale = interpolate(progress, [0, 1], [1.10, 1.21]);
      tx = noise2D('hx', t * 0.6, 0.2) * 1.6;
      ty = noise2D('hy', 0.8, t * 0.6) * 1.2;
      rotate = noise2D('hr', t * 0.45, 1.7) * 0.65;
      break;
    }
    case 'vertigo_creeping':
      scale = interpolate(progress, [0, 1], [1.08, 1.25]);
      rotate = interpolate(progress, [0, 1], [-0.45, 0.6]);
      ty = interpolate(progress, [0, 1], [1.6, -1.8]);
      break;
  }

  if (scene.cameraMotion !== 'handheld_dread') {
    const t = frame / fps;
    tx += noise2D('bx', t * 0.26, 0.1) * 0.36;
    ty += noise2D('by', 0.4, t * 0.26) * 0.30;
  }

  // Viral Shorts cut IMMEDIATELY on frame 0 (no slow fade-in that loses swipe-stay!)
  let opacity = 1;
  if (!viralMode) {
    const fadeInFrames = isFirst ? 18 : 10;
    const fadeOutFrames = isLast ? 24 : 8;
    opacity = interpolate(
      frame,
      [0, fadeInFrames, Math.max(fadeInFrames + 1, dur - fadeOutFrames), dur],
      [isFirst ? 0 : 0.18, 1, 1, isLast ? 0.15 : 0.25],
      { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
    );
  } else if (!isFirst) {
    // Crisp 3-frame micro-cut
    opacity = interpolate(frame, [0, 3], [0.25, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
  }

  // 3-frame horror flash shock pulse on twist scenes
  const flashOpacity =
    scene.shockCut && frame < 4
      ? interpolate(frame, [0, 1, 3], [0.42, 0.22, 0], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;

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
      {flashOpacity > 0.01 && (
        <AbsoluteFill
          style={{ backgroundColor: `rgba(245, 240, 232, ${flashOpacity.toFixed(3)})` }}
        />
      )}
    </AbsoluteFill>
  );
};
