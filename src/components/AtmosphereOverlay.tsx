import React, { useMemo } from 'react';
import { AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { noise2D } from '@remotion/noise';
import { AtmosphereType } from '../types';

interface AtmosphereOverlayProps {
  atmosphere: AtmosphereType;
  accentColor: string;
}

export const AtmosphereOverlay: React.FC<AtmosphereOverlayProps> = ({
  atmosphere,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;

  // Deterministic particle seeds for rain / snow / dust
  const particles = useMemo(() => {
    const count = atmosphere === 'rain' ? 56 : atmosphere === 'snow' ? 48 : 26;
    return Array.from({ length: count }, (_, i) => {
      const s1 = Math.sin(i * 12.9898) * 43758.5453;
      const s2 = Math.sin(i * 78.233) * 43758.5453;
      const s3 = Math.sin(i * 39.425) * 43758.5453;
      return {
        x: s1 - Math.floor(s1),
        y: s2 - Math.floor(s2),
        speed: 0.45 + (s3 - Math.floor(s3)) * 0.9,
        size: 1.5 + ((i * 7) % 10) * 0.35,
        opacity: 0.14 + ((i * 13) % 10) * 0.032,
      };
    });
  }, [atmosphere]);

  // Subtle 35mm film gate flicker
  const flicker = 0.018 + Math.abs(noise2D('flicker', t * 3.2, 0.5)) * 0.024;

  // Drifting fog transforms (pure alpha composite — fast on CPU & GPU)
  const fogX1 = ((t * 14) % 40) - 20;
  const fogX2 = -(((t * 10) % 36) - 18);

  // Per-frame organic 35mm grain tile shift
  const grainX = (frame * 53) % 256;
  const grainY = (frame * 97) % 256;

  return (
    <AbsoluteFill style={{ pointerEvents: 'none', overflow: 'hidden' }}>
      {/* Volumetric Fog / Mist Layer */}
      {(atmosphere === 'fog' || atmosphere === 'rain' || atmosphere === 'snow') && (
        <>
          <div
            style={{
              position: 'absolute',
              inset: '-15%',
              background:
                'radial-gradient(ellipse 85% 42% at 50% 82%, rgba(205,218,228,0.14) 0%, rgba(185,200,215,0.05) 45%, transparent 75%)',
              transform: `translate3d(${fogX1}%, ${Math.sin(t * 0.35) * 1.8}%, 0)`,
            }}
          />
          <div
            style={{
              position: 'absolute',
              inset: '-15%',
              background:
                'radial-gradient(ellipse 70% 35% at 35% 30%, rgba(185,200,215,0.08) 0%, transparent 70%)',
              transform: `translate3d(${fogX2}%, ${Math.cos(t * 0.25) * 1.4}%, 0)`,
            }}
          />
        </>
      )}

      {/* Rain Streaks */}
      {atmosphere === 'rain' && (
        <svg
          width={width}
          height={height}
          style={{ position: 'absolute', inset: 0, opacity: 0.52 }}
        >
          {particles.map((p, i) => {
            const py = ((p.y + t * (1.35 + p.speed * 0.85)) % 1.15) * height - 80;
            const px = (((p.x - t * 0.14) % 1) + 1) % 1 * width;
            const len = 34 + p.size * 12;
            return (
              <line
                key={i}
                x1={px}
                y1={py}
                x2={px - len * 0.16}
                y2={py + len}
                stroke="rgba(225, 232, 240, 0.55)"
                strokeWidth={1.1}
                strokeOpacity={p.opacity}
              />
            );
          })}
        </svg>
      )}

      {/* High-Altitude Himalayan Snow / Spindrift */}
      {atmosphere === 'snow' && (
        <svg
          width={width}
          height={height}
          style={{ position: 'absolute', inset: 0 }}
        >
          {particles.map((p, i) => {
            const py = ((p.y + t * (0.14 + p.speed * 0.11)) % 1.08) * height - 20;
            const sway = Math.sin(t * 1.1 + i) * 28 + t * 42 * p.speed;
            const px = (((p.x * width + sway) % width) + width) % width;
            return (
              <circle
                key={i}
                cx={px}
                cy={py}
                r={p.size * 0.9}
                fill="rgba(236, 244, 255, 0.82)"
                fillOpacity={p.opacity * 1.25}
              />
            );
          })}
        </svg>
      )}

      {/* Subtle Floating Dust Motes */}
      {atmosphere === 'dust' && (
        <svg
          width={width}
          height={height}
          style={{ position: 'absolute', inset: 0 }}
        >
          {particles.map((p, i) => {
            const py = (((p.y - t * 0.03 * p.speed) % 1) + 1) % 1 * height;
            const px =
              (((p.x * width + Math.sin(t * 0.6 + i) * 18) % width) + width) % width;
            return (
              <circle
                key={i}
                cx={px}
                cy={py}
                r={p.size * 0.7}
                fill="rgba(245, 224, 190, 0.7)"
                fillOpacity={p.opacity}
              />
            );
          })}
        </svg>
      )}

      {/* Fast Tiled 35mm Film Grain Texture */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: `url(${staticFile('assets/film_grain.png')})`,
          backgroundRepeat: 'repeat',
          backgroundPosition: `${grainX}px ${grainY}px`,
          opacity: 0.75,
        }}
      />

      {/* Deep Cinematic Vignette + Top/Bottom Readability Scrims */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'radial-gradient(ellipse 82% 72% at 50% 46%, rgba(0,0,0,0) 42%, rgba(4,6,10,0.68) 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'linear-gradient(180deg, rgba(4,6,10,0.62) 0%, rgba(4,6,10,0.0) 18%, rgba(4,6,10,0.0) 64%, rgba(4,6,10,0.88) 100%)',
        }}
      />

      {/* Subtle 35mm Gate Micro-Flicker */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundColor: `rgba(0, 0, 0, ${flicker.toFixed(3)})`,
        }}
      />
    </AbsoluteFill>
  );
};
