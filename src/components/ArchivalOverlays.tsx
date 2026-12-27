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
import { loadFont as loadDevanagari } from '@remotion/google-fonts/NotoSansDevanagari';
import { EpisodeTimeline, TimelineScene } from '../types';

const { fontFamily: serifFont } = loadSerif();
const { fontFamily: sansFont } = loadSans();
const { fontFamily: monoFont } = loadMono();
const { fontFamily: devanagariFont } = loadDevanagari();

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
  const isViral = Boolean(timeline.viralMode);
  const isHindi = timeline.language === 'hi';

  const captionFont = isHindi ? `${devanagariFont}, ${sansFont}` : sansFont;
  const displayFont = isHindi ? `${devanagariFont}, ${serifFont}` : serifFont;

  // --- 1. Opening Title / Viral 2.4s Hook Stamp ---
  const titleEndFrame = isViral
    ? Math.round(fps * 2.5)
    : Math.min(Math.round(fps * 4.4), timeline.scenes[0]?.durationInFrames ?? 120);

  const titleOpacity = isViral
    ? interpolate(frame, [0, 4, titleEndFrame - 8, titleEndFrame], [1, 1, 1, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : interpolate(
        frame,
        [8, 26, Math.max(28, titleEndFrame - 22), titleEndFrame],
        [0, 1, 1, 0],
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
      );

  const titleLift = isViral
    ? interpolate(frame, [0, 6], [10, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.out(Easing.cubic),
      })
    : interpolate(frame, [8, 28], [18, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.out(Easing.cubic),
      });

  // --- 2. Archival Case-File Chyron ---
  const chyronOpacity = activeScene.chyron
    ? interpolate(
        sceneLocalFrame,
        [3, 10, Math.max(14, activeScene.durationInFrames - 10), activeScene.durationInFrames - 2],
        [0, 1, 1, 0],
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
      )
    : 0;

  // --- 3. Word-Synchronized Kinetic Captions ---
  const activeChunk = timeline.captions.find(
    (c) => currentMs >= c.startMs - 50 && currentMs <= c.endMs + 120
  );

  // --- 4. Closing Card (disabled in viralMode for seamless >100% replay loops!) ---
  const outroStart = Math.max(0, durationInFrames - Math.round(fps * 2.5));
  const outroOpacity = isViral
    ? 0
    : interpolate(
        frame,
        [outroStart, outroStart + 24, durationInFrames - 6, durationInFrames],
        [0, 1, 1, 0.92],
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
      );

  const recPulse = 0.45 + 0.55 * Math.sin((frame / fps) * 4.8);

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* Top Safe-Zone Archival Case Header */}
      <div
        style={{
          position: 'absolute',
          top: isVertical ? 84 : 48,
          left: isVertical ? 52 : 64,
          right: isVertical ? 52 : 64,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          fontFamily: monoFont,
          fontSize: isVertical ? 20 : 18,
          letterSpacing: '0.14em',
          color: 'rgba(238, 232, 222, 0.82)',
          textTransform: 'uppercase',
          textShadow: '0 2px 10px rgba(0,0,0,0.9)',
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
        <span style={{ opacity: 0.7 }}>{timeline.coordinates}</span>
      </div>

      {/* Scene Documentary Chyron Stamp */}
      {activeScene.chyron && chyronOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: isVertical ? 142 : 98,
            left: isVertical ? 52 : 64,
            opacity: chyronOpacity,
            display: 'flex',
            alignItems: 'center',
            gap: 12,
          }}
        >
          <div style={{ width: 4, height: 28, backgroundColor: timeline.accentColor }} />
          <div
            style={{
              fontFamily: isHindi ? `${devanagariFont}, ${monoFont}` : monoFont,
              fontSize: isVertical ? 22 : 20,
              fontWeight: 600,
              letterSpacing: isHindi ? '0.02em' : '0.12em',
              color: 'rgba(248, 244, 236, 0.95)',
              textTransform: isHindi ? 'none' : 'uppercase',
              backgroundColor: 'rgba(6, 8, 12, 0.64)',
              padding: '6px 14px',
              border: '1px solid rgba(255,255,255,0.14)',
            }}
          >
            {activeScene.chyron}
          </div>
        </div>
      )}

      {/* Opening Hook Banner (viralMode: crisp 2.5s scroll-stopper; documentary mode: prestige title) */}
      {titleOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: isViral ? '20%' : isVertical ? '26%' : '28%',
            left: isVertical ? 54 : 96,
            right: isVertical ? 54 : 96,
            opacity: titleOpacity,
            transform: `translateY(${titleLift}px)`,
            textAlign: 'center',
          }}
        >
          <div
            style={{
              display: 'inline-block',
              fontFamily: isHindi ? `${devanagariFont}, ${monoFont}` : monoFont,
              fontSize: isVertical ? 22 : 20,
              fontWeight: 700,
              letterSpacing: isHindi ? '0.04em' : '0.22em',
              color: '#FFFFFF',
              backgroundColor: timeline.accentColor,
              padding: '6px 18px',
              textTransform: isHindi ? 'none' : 'uppercase',
              marginBottom: 16,
              boxShadow: '0 4px 18px rgba(0,0,0,0.65)',
            }}
          >
            {timeline.hookBanner || 'REAL UNSOLVED CASE'}
          </div>
          <div
            style={{
              fontFamily: displayFont,
              fontSize: isViral ? (isHindi ? 64 : 74) : isVertical ? 88 : 92,
              fontWeight: 800,
              lineHeight: isHindi ? 1.18 : 1.0,
              letterSpacing: isHindi ? '0em' : '-0.01em',
              color: '#FAF6EE',
              textShadow:
                '0 6px 26px rgba(0,0,0,0.96), 0 2px 8px rgba(0,0,0,0.95), 0 0 2px rgba(0,0,0,1)',
            }}
          >
            {timeline.title}
          </div>
        </div>
      )}

      {/* Word-Synchronized Kinetic Subtitles (Viral Bold Mobile+TV Safe Zone) */}
      {activeChunk && outroOpacity < 0.35 && (
        <div
          style={{
            position: 'absolute',
            bottom: isViral ? '23%' : isVertical ? '16.5%' : '11%',
            left: isVertical ? 48 : 160,
            right: isVertical ? 48 : 160,
            display: 'flex',
            justifyContent: 'center',
          }}
        >
          <div
            style={{
              backgroundColor: isViral ? 'rgba(5, 7, 11, 0.72)' : 'rgba(5, 7, 11, 0.62)',
              borderTop: isViral ? 'none' : '1px solid rgba(255,255,255,0.10)',
              borderBottom: isViral ? 'none' : '1px solid rgba(255,255,255,0.10)',
              borderRadius: isViral ? 12 : 0,
              padding: isViral ? '14px 26px' : isVertical ? '16px 26px' : '14px 30px',
              textAlign: 'center',
              maxWidth: '100%',
              boxShadow: isViral ? '0 10px 30px rgba(0,0,0,0.65)' : 'none',
            }}
          >
            <span
              style={{
                fontFamily: captionFont,
                fontSize: isViral ? (isHindi ? 54 : 58) : isVertical ? 44 : 40,
                fontWeight: isViral ? 800 : 600,
                lineHeight: isHindi ? 1.38 : 1.24,
                letterSpacing: isHindi ? '0em' : '-0.015em',
                textShadow: '0 4px 16px rgba(0,0,0,0.98), 0 2px 4px rgba(0,0,0,0.98)',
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
                        ? isViral
                          ? '#FFE082'
                          : '#FFFFFF'
                        : isPast
                          ? 'rgba(248, 244, 236, 0.96)'
                          : 'rgba(225, 220, 212, 0.78)',
                      borderBottom: isSpoken
                        ? `4px solid ${timeline.accentColor}`
                        : '4px solid transparent',
                      transform: isSpoken && isViral ? 'scale(1.03)' : 'scale(1)',
                      paddingBottom: 2,
                      marginRight: idx < activeChunk.words.length - 1 ? 18 : 0,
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

      {/* Subtle Progress Hairline */}
      <div
        style={{
          position: 'absolute',
          bottom: isVertical ? 74 : 36,
          left: isVertical ? 52 : 64,
          right: isVertical ? 52 : 64,
          height: 3,
          backgroundColor: 'rgba(255, 255, 255, 0.16)',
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

      {/* Closing Case Card (documentary mode only; skipped in viralMode for seamless loop!) */}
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
              fontFamily: displayFont,
              fontSize: isVertical ? 58 : 60,
              fontWeight: 600,
              fontStyle: isHindi ? 'normal' : 'italic',
              lineHeight: 1.2,
              color: '#F4EFE6',
              textShadow: '0 4px 20px rgba(0,0,0,0.9)',
            }}
          >
            {timeline.closingQuestion}
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
