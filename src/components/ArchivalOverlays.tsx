import React from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { loadFont as loadSerif } from '@remotion/google-fonts/CormorantGaramond';
import { loadFont as loadSans } from '@remotion/google-fonts/Inter';
import { loadFont as loadMono } from '@remotion/google-fonts/IBMPlexMono';
import { EpisodeTimeline, TimelineScene } from '../types';

const { fontFamily: serifFont } = loadSerif();
const { fontFamily: sansFont } = loadSans();
const { fontFamily: monoFont } = loadMono();

interface ArchivalOverlaysProps {
  timeline: EpisodeTimeline;
  activeScene: TimelineScene;
  sceneLocalFrame: number;
}

export const ArchivalOverlays: React.FC<ArchivalOverlaysProps> = ({
  timeline,
  activeScene,
  sceneLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames, width } = useVideoConfig();
  const currentMs = (frame / fps) * 1000;
  const isVertical = width <= 1080;

  // --- 1. Opening Case Title Card (first 4.2s) ---
  const titleEndFrame = Math.min(Math.round(fps * 4.4), timeline.scenes[0]?.durationInFrames ?? 120);
  const titleOpacity = interpolate(
    frame,
    [8, 26, Math.max(28, titleEndFrame - 22), titleEndFrame],
    [0, 1, 1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const titleLift = interpolate(frame, [8, 28], [18, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  // --- 2. Archival Case-File Chyron (per scene when specified) ---
  const chyronOpacity = activeScene.chyron
    ? interpolate(
        sceneLocalFrame,
        [6, 20, Math.max(24, activeScene.durationInFrames - 18), activeScene.durationInFrames - 4],
        [0, 1, 1, 0],
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
      )
    : 0;

  // --- 3. Word-Synchronized Prestige Documentary Subtitles ---
  const activeChunk = timeline.captions.find(
    (c) => currentMs >= c.startMs - 40 && currentMs <= c.endMs + 140
  );

  // --- 4. Haunting Closing Card (final 2.4s) ---
  const outroStart = Math.max(0, durationInFrames - Math.round(fps * 2.5));
  const outroOpacity = interpolate(
    frame,
    [outroStart, outroStart + 24, durationInFrames - 6, durationInFrames],
    [0, 1, 1, 0.92],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  const recPulse = 0.45 + 0.55 * Math.sin((frame / fps) * 4.2);

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* Top Safe-Zone Archival Case Header */}
      <div
        style={{
          position: 'absolute',
          top: isVertical ? 88 : 48,
          left: isVertical ? 56 : 64,
          right: isVertical ? 56 : 64,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          fontFamily: monoFont,
          fontSize: isVertical ? 20 : 18,
          letterSpacing: '0.14em',
          color: 'rgba(234, 228, 218, 0.78)',
          textTransform: 'uppercase',
          textShadow: '0 2px 10px rgba(0,0,0,0.85)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span
            style={{
              width: 10,
              height: 10,
              borderRadius: '50%',
              backgroundColor: timeline.accentColor,
              opacity: recPulse,
              boxShadow: `0 0 12px ${timeline.accentColor}`,
              display: 'inline-block',
            }}
          />
          <span>
            {timeline.country} // {timeline.year}
          </span>
        </div>
        <span style={{ opacity: 0.65 }}>{timeline.coordinates}</span>
      </div>

      {/* Scene Documentary Chyron Stamp */}
      {activeScene.chyron && chyronOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: isVertical ? 148 : 98,
            left: isVertical ? 56 : 64,
            opacity: chyronOpacity,
            display: 'flex',
            alignItems: 'center',
            gap: 14,
          }}
        >
          <div
            style={{
              width: 3,
              height: 26,
              backgroundColor: timeline.accentColor,
            }}
          />
          <div
            style={{
              fontFamily: monoFont,
              fontSize: isVertical ? 22 : 20,
              fontWeight: 500,
              letterSpacing: '0.12em',
              color: 'rgba(244, 238, 228, 0.92)',
              textTransform: 'uppercase',
              backgroundColor: 'rgba(6, 8, 12, 0.56)',
              padding: '6px 14px',
              border: '1px solid rgba(255,255,255,0.12)',
            }}
          >
            {activeScene.chyron}
          </div>
        </div>
      )}

      {/* Opening Prestige Documentary Title Overlay */}
      {titleOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: isVertical ? '26%' : '28%',
            left: isVertical ? 64 : 96,
            right: isVertical ? 64 : 96,
            opacity: titleOpacity,
            transform: `translateY(${titleLift}px)`,
            textAlign: 'center',
          }}
        >
          <div
            style={{
              fontFamily: monoFont,
              fontSize: isVertical ? 22 : 20,
              letterSpacing: '0.28em',
              color: timeline.accentColor,
              textTransform: 'uppercase',
              marginBottom: 16,
              textShadow: '0 2px 14px rgba(0,0,0,0.95)',
            }}
          >
            ARCHIVAL CASE DOSSIER
          </div>
          <div
            style={{
              fontFamily: serifFont,
              fontSize: isVertical ? 88 : 92,
              fontWeight: 700,
              lineHeight: 0.98,
              letterSpacing: '-0.01em',
              color: '#F5EFE6',
              textShadow: '0 6px 28px rgba(0,0,0,0.92), 0 2px 6px rgba(0,0,0,0.9)',
            }}
          >
            {timeline.title}
          </div>
          <div
            style={{
              width: 110,
              height: 2,
              backgroundColor: timeline.accentColor,
              margin: '24px auto 20px',
            }}
          />
          <div
            style={{
              fontFamily: sansFont,
              fontSize: isVertical ? 26 : 24,
              fontWeight: 400,
              letterSpacing: '0.16em',
              textTransform: 'uppercase',
              color: 'rgba(235, 228, 218, 0.86)',
              textShadow: '0 2px 12px rgba(0,0,0,0.95)',
            }}
          >
            {timeline.region}
          </div>
        </div>
      )}

      {/* Word-Synchronized Lower-Third Subtitles (Mobile-Safe Area) */}
      {activeChunk && outroOpacity < 0.35 && (
        <div
          style={{
            position: 'absolute',
            bottom: isVertical ? '16.5%' : '11%',
            left: isVertical ? 56 : 160,
            right: isVertical ? 56 : 160,
            display: 'flex',
            justifyContent: 'center',
          }}
        >
          <div
            style={{
              backgroundColor: 'rgba(5, 7, 11, 0.62)',
              borderTop: '1px solid rgba(255,255,255,0.10)',
              borderBottom: '1px solid rgba(255,255,255,0.10)',
              padding: isVertical ? '16px 26px' : '14px 30px',
              textAlign: 'center',
              maxWidth: '100%',
            }}
          >
            <span
              style={{
                fontFamily: sansFont,
                fontSize: isVertical ? 44 : 40,
                fontWeight: 600,
                lineHeight: 1.28,
                letterSpacing: '-0.01em',
                textShadow: '0 3px 14px rgba(0,0,0,0.95)',
              }}
            >
              {activeChunk.words.map((w, idx) => {
                const isSpoken = currentMs >= w.startMs - 30 && currentMs <= w.endMs + 90;
                const isPast = currentMs > w.endMs + 90;
                return (
                  <span
                    key={`${w.word}-${idx}`}
                    style={{
                      color: isSpoken
                        ? '#FFFFFF'
                        : isPast
                          ? 'rgba(236, 230, 220, 0.88)'
                          : 'rgba(205, 200, 192, 0.64)',
                      borderBottom: isSpoken
                        ? `3px solid ${timeline.accentColor}`
                        : '3px solid transparent',
                      paddingBottom: 2,
                      marginRight: idx < activeChunk.words.length - 1 ? 12 : 0,
                      display: 'inline-block',
                    }}
                  >
                    {w.word}
                  </span>
                );
              })}
            </span>
          </div>
        </div>
      )}

      {/* Subtle Progress Hairline at Very Bottom */}
      <div
        style={{
          position: 'absolute',
          bottom: isVertical ? 76 : 36,
          left: isVertical ? 56 : 64,
          right: isVertical ? 56 : 64,
          height: 2,
          backgroundColor: 'rgba(255, 255, 255, 0.14)',
        }}
      >
        <div
          style={{
            width: `${Math.min(100, (frame / Math.max(durationInFrames - 1, 1)) * 100)}%`,
            height: '100%',
            backgroundColor: timeline.accentColor,
          }}
        />
      </div>

      {/* Closing Unsolved Case Card */}
      {outroOpacity > 0.01 && (
        <AbsoluteFill
          style={{
            backgroundColor: `rgba(4, 6, 10, ${(outroOpacity * 0.76).toFixed(3)})`,
            opacity: outroOpacity,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
            padding: isVertical ? '0 76px' : '0 180px',
            textAlign: 'center',
          }}
        >
          <div
            style={{
              fontFamily: monoFont,
              fontSize: isVertical ? 22 : 20,
              letterSpacing: '0.26em',
              color: timeline.accentColor,
              border: `1px solid ${timeline.accentColor}`,
              padding: '8px 20px',
              marginBottom: 34,
              textTransform: 'uppercase',
            }}
          >
            STATUS: {timeline.caseStatus}
          </div>
          <div
            style={{
              fontFamily: serifFont,
              fontSize: isVertical ? 58 : 60,
              fontWeight: 600,
              fontStyle: 'italic',
              lineHeight: 1.2,
              color: '#F4EFE6',
              textShadow: '0 4px 20px rgba(0,0,0,0.9)',
            }}
          >
            {timeline.closingQuestion}
          </div>
          <div
            style={{
              width: 84,
              height: 2,
              backgroundColor: 'rgba(244, 239, 230, 0.35)',
              marginTop: 34,
              marginBottom: 20,
            }}
          />
          <div
            style={{
              fontFamily: monoFont,
              fontSize: 19,
              letterSpacing: '0.18em',
              color: 'rgba(224, 218, 208, 0.65)',
              textTransform: 'uppercase',
            }}
          >
            ASIAN MYSTERY ARCHIVES
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
