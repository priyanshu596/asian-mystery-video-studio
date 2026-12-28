import React from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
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

const pad2 = (n: number) => String(Math.floor(n)).padStart(2, '0');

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
  const isV2 = Boolean(timeline.viralV2);
  const isHindi = timeline.language === 'hi';

  const captionFont = isHindi ? `${devanagariFont}, ${sansFont}` : sansFont;
  const displayFont = isHindi ? `${devanagariFont}, ${serifFont}` : serifFont;

  const dreadSet = new Set((timeline.dreadWords ?? []).map((w) => w.toLowerCase()));

  // Live ticking found-footage CCTV timecode (e.g. 03:12:41:14)
  const totalSec = Math.floor(frame / fps);
  const tcSec = (12 + totalSec) % 60;
  const tcMin = 12 + Math.floor((12 + totalSec) / 60);
  const tcFrame = frame % fps;
  const liveTimecode = `03:${pad2(tcMin)}:${pad2(tcSec)}:${pad2(tcFrame)}`;

  // --- 1. Opening Title / Viral 2.2s Hook Stamp ---
  const titleEndFrame = isV2
    ? Math.round(fps * 2.1)
    : isViral
      ? Math.round(fps * 2.5)
      : Math.min(Math.round(fps * 4.4), timeline.scenes[0]?.durationInFrames ?? 120);

  const titleOpacity = isViral
    ? interpolate(frame, [0, 3, titleEndFrame - 6, titleEndFrame], [1, 1, 1, 0], {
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
    ? interpolate(frame, [0, 5], [12, 0], {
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
        [2, 8, Math.max(12, activeScene.durationInFrames - 8), activeScene.durationInFrames - 2],
        [0, 1, 1, 0],
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
      )
    : 0;

  // --- 3. Word-Synchronized Kinetic Captions ---
  const activeChunk = timeline.captions.find(
    (c) => currentMs >= c.startMs - 50 && currentMs <= c.endMs + 110
  );

  // Spring pop for Viral V2 Hormozi-Horror captions on each new chunk
  const chunkStartFrame = activeChunk ? Math.round((activeChunk.startMs / 1000) * fps) : frame;
  const chunkPop = isV2
    ? spring({
        frame: Math.max(0, frame - chunkStartFrame),
        fps,
        config: { damping: 14, stiffness: 280, mass: 0.6 },
      })
    : 1;
  const chunkScale = isV2 ? interpolate(chunkPop, [0, 1], [0.84, 1.0]) : 1;

  // --- 4. Closing Card (documentary mode only) ---
  const outroStart = Math.max(0, durationInFrames - Math.round(fps * 2.5));
  const outroOpacity = isViral
    ? 0
    : interpolate(
        frame,
        [outroStart, outroStart + 24, durationInFrames - 6, durationInFrames],
        [0, 1, 1, 0.92],
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
      );

  const recBlink = Math.floor((frame / fps) * 2) % 2 === 0;
  const recPulse = 0.45 + 0.55 * Math.sin((frame / fps) * 4.8);

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* Viral V2 Subtle CCTV Scanlines + Corner Viewfinder Brackets */}
      {isV2 && activeScene.cctvCam && (
        <>
          <div
            style={{
              position: 'absolute',
              inset: 0,
              backgroundImage:
                'repeating-linear-gradient(0deg, rgba(0,0,0,0.13) 0px, rgba(0,0,0,0.13) 1px, transparent 1px, transparent 4px)',
              opacity: 0.48,
            }}
          />
          {/* Authentic Viewfinder Corner Brackets */}
          {[
            { top: 54, left: 36, borderTop: '3px solid rgba(255,255,255,0.45)', borderLeft: '3px solid rgba(255,255,255,0.45)' },
            { top: 54, right: 36, borderTop: '3px solid rgba(255,255,255,0.45)', borderRight: '3px solid rgba(255,255,255,0.45)' },
            { bottom: 96, left: 36, borderBottom: '3px solid rgba(255,255,255,0.45)', borderLeft: '3px solid rgba(255,255,255,0.45)' },
            { bottom: 96, right: 36, borderBottom: '3px solid rgba(255,255,255,0.45)', borderRight: '3px solid rgba(255,255,255,0.45)' },
          ].map((st, idx) => (
            <div key={idx} style={{ position: 'absolute', width: 34, height: 34, ...st }} />
          ))}
        </>
      )}

      {/* Top Safe-Zone Header (CCTV Live REC HUD in V2, Archival Header in V1) */}
      <div
        style={{
          position: 'absolute',
          top: isVertical ? 80 : 48,
          left: isVertical ? 54 : 64,
          right: isVertical ? 54 : 64,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          fontFamily: monoFont,
          fontSize: isVertical ? 21 : 18,
          fontWeight: isV2 ? 600 : 400,
          letterSpacing: '0.13em',
          color: 'rgba(244, 240, 232, 0.88)',
          textTransform: 'uppercase',
          textShadow: '0 2px 10px rgba(0,0,0,0.95)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span
            style={{
              width: 11,
              height: 11,
              borderRadius: '50%',
              backgroundColor: isV2 ? '#FF2E2E' : timeline.accentColor,
              opacity: isV2 ? (recBlink ? 1 : 0.25) : recPulse,
              boxShadow: `0 0 14px ${isV2 ? '#FF2E2E' : timeline.accentColor}`,
              display: 'inline-block',
            }}
          />
          <span>
            {isV2 && activeScene.cctvCam
              ? `REC · ${activeScene.cctvCam}`
              : `${timeline.country} // ${timeline.year}`}
          </span>
        </div>
        <span style={{ opacity: 0.82 }}>
          {isV2 && activeScene.cctvCam ? liveTimecode : timeline.coordinates}
        </span>
      </div>

      {/* Scene Chyron Stamp */}
      {activeScene.chyron && chyronOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: isVertical ? 136 : 98,
            left: isVertical ? 54 : 64,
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
              letterSpacing: isHindi ? '0.02em' : '0.11em',
              color: 'rgba(250, 246, 240, 0.96)',
              textTransform: isHindi ? 'none' : 'uppercase',
              backgroundColor: 'rgba(6, 8, 12, 0.68)',
              padding: '6px 14px',
              border: '1px solid rgba(255,255,255,0.16)',
            }}
          >
            {activeScene.chyron}
          </div>
        </div>
      )}

      {/* Viral V2 Tactical Anomaly Focus Reticle (Zack D. / Found-Footage Retention Hook!) */}
      {isV2 && activeScene.callout && (
        <div
          style={{
            position: 'absolute',
            left: `${activeScene.callout.xPct}%`,
            top: `${activeScene.callout.yPct}%`,
            transform: 'translate(-50%, -50%)',
            opacity: interpolate(sceneLocalFrame, [4, 10, Math.max(14, activeScene.durationInFrames - 6), activeScene.durationInFrames], [0, 1, 1, 0], {
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            }),
          }}
        >
          <div
            style={{
              width: 170,
              height: 170,
              borderRadius: '50%',
              border: '3px dashed rgba(255, 59, 48, 0.92)',
              boxShadow: '0 0 28px rgba(255, 59, 48, 0.45), inset 0 0 22px rgba(255, 59, 48, 0.2)',
              transform: `scale(${0.96 + 0.06 * Math.sin((frame / fps) * 8)})`,
            }}
          />
          <div
            style={{
              marginTop: 10,
              textAlign: 'center',
              fontFamily: isHindi ? `${devanagariFont}, ${monoFont}` : monoFont,
              fontSize: 22,
              fontWeight: 800,
              letterSpacing: isHindi ? '0.02em' : '0.14em',
              color: '#FFFFFF',
              backgroundColor: 'rgba(220, 38, 38, 0.92)',
              padding: '5px 14px',
              borderRadius: 4,
              boxShadow: '0 4px 16px rgba(0,0,0,0.85)',
            }}
          >
            {activeScene.callout.label}
          </div>
        </div>
      )}

      {/* Opening 2.1s Hook Banner */}
      {titleOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: isViral ? '19%' : isVertical ? '26%' : '28%',
            left: isVertical ? 52 : 96,
            right: isVertical ? 52 : 96,
            opacity: titleOpacity,
            transform: `translateY(${titleLift}px)`,
            textAlign: 'center',
          }}
        >
          <div
            style={{
              display: 'inline-block',
              fontFamily: isHindi ? `${devanagariFont}, ${monoFont}` : monoFont,
              fontSize: isVertical ? 23 : 20,
              fontWeight: 800,
              letterSpacing: isHindi ? '0.03em' : '0.2em',
              color: '#FFFFFF',
              backgroundColor: '#D92626',
              padding: '7px 20px',
              textTransform: isHindi ? 'none' : 'uppercase',
              marginBottom: 16,
              boxShadow: '0 6px 22px rgba(0,0,0,0.8)',
            }}
          >
            {timeline.hookBanner || 'REAL RECORDED INCIDENT'}
          </div>
          <div
            style={{
              fontFamily: displayFont,
              fontSize: isViral ? (isHindi ? 64 : 74) : isVertical ? 88 : 92,
              fontWeight: 900,
              lineHeight: isHindi ? 1.18 : 1.0,
              color: '#FFFFFF',
              textShadow:
                '0 6px 26px rgba(0,0,0,0.98), 0 3px 8px rgba(0,0,0,0.98), -2px -2px 0 #000, 2px -2px 0 #000, -2px 2px 0 #000, 2px 2px 0 #000',
            }}
          >
            {timeline.title}
          </div>
        </div>
      )}

      {/* Word-Synchronized Kinetic Subtitles */}
      {activeChunk && outroOpacity < 0.35 && (
        <div
          style={{
            position: 'absolute',
            bottom: isV2 ? '26%' : isViral ? '23%' : isVertical ? '16.5%' : '11%',
            left: isVertical ? 44 : 160,
            right: isVertical ? 44 : 160,
            display: 'flex',
            justifyContent: 'center',
            transform: `scale(${chunkScale.toFixed(3)})`,
          }}
        >
          <div
            style={{
              backgroundColor: isV2
                ? 'transparent'
                : isViral
                  ? 'rgba(5, 7, 11, 0.72)'
                  : 'rgba(5, 7, 11, 0.62)',
              borderTop: isViral ? 'none' : '1px solid rgba(255,255,255,0.10)',
              borderBottom: isViral ? 'none' : '1px solid rgba(255,255,255,0.10)',
              borderRadius: isViral && !isV2 ? 12 : 0,
              padding: isV2 ? '6px 12px' : isViral ? '14px 26px' : isVertical ? '16px 26px' : '14px 30px',
              textAlign: 'center',
              maxWidth: '100%',
              boxShadow: isViral && !isV2 ? '0 10px 30px rgba(0,0,0,0.65)' : 'none',
            }}
          >
            <span
              style={{
                fontFamily: captionFont,
                fontSize: isV2 ? (isHindi ? 66 : 72) : isViral ? (isHindi ? 54 : 58) : isVertical ? 44 : 40,
                fontWeight: isV2 ? 900 : isViral ? 800 : 600,
                lineHeight: isHindi ? 1.35 : 1.18,
                letterSpacing: isHindi ? '0em' : isV2 ? '0.015em' : '-0.02em',
                textTransform: isV2 && !isHindi ? 'uppercase' : 'none',
              }}
            >
              {activeChunk.words.map((w, idx) => {
                const isSpoken = currentMs >= w.startMs - 30 && currentMs <= w.endMs + 90;
                const isPast = currentMs > w.endMs + 90;
                const cleanToken = w.word.replace(/[.,!?;:'"—\-()]/g, '').toLowerCase();
                const isDread = isV2 && dreadSet.has(cleanToken);

                const wordColor = isV2
                  ? isDread
                    ? '#FF3B30'
                    : isSpoken
                      ? '#FFE042'
                      : '#FFFFFF'
                  : isSpoken
                    ? isViral
                      ? '#FFE082'
                      : '#FFFFFF'
                    : isPast
                      ? 'rgba(248, 244, 236, 0.96)'
                      : 'rgba(225, 220, 212, 0.78)';

                const strokeShadow = isV2
                  ? isDread
                    ? '0 0 26px rgba(255,59,48,0.85), -4px -4px 0 #000, 4px -4px 0 #000, -4px 4px 0 #000, 4px 4px 0 #000, 0 8px 20px rgba(0,0,0,0.98)'
                    : '-4px -4px 0 #000, 4px -4px 0 #000, -4px 4px 0 #000, 4px 4px 0 #000, 0 8px 20px rgba(0,0,0,0.98)'
                  : '0 4px 16px rgba(0,0,0,0.98), 0 2px 4px rgba(0,0,0,0.98)';

                return (
                  <span
                    key={`${w.word}-${idx}`}
                    style={{
                      color: wordColor,
                      textShadow: strokeShadow,
                      borderBottom:
                        !isV2 && isSpoken
                          ? `4px solid ${timeline.accentColor}`
                          : '4px solid transparent',
                      transform: isSpoken && isV2 ? 'scale(1.07)' : isSpoken && isViral ? 'scale(1.03)' : 'scale(1)',
                      paddingBottom: 2,
                      marginRight: idx < activeChunk.words.length - 1 ? (isV2 ? (isHindi ? 26 : 36) : 18) : 0,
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
            backgroundColor: isV2 ? '#FF3B30' : timeline.accentColor,
          }}
        />
      </div>

      {/* Documentary Closing Case Card (skipped in viralMode/viralV2 for seamless loop!) */}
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
