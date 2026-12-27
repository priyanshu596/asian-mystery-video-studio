---
name: photorealistic-cinema-prompting
description: Photorealistic 35mm documentary cinema image and AI video prompting skill for realistic Asian mystery and horror productions. Use when writing image generation prompts (Gemini Imagen, FLUX.2, Midjourney) or image-to-video motion prompts (Kling, Veo, LTX-2, Wan 2.2) to avoid synthetic CGI plastic aesthetics and maintain shot-to-shot continuity.
---

# Photorealistic Cinema Prompting (Anti-AI-Slop Visual Bible)

The single biggest failure mode in AI horror videos is the **glossy, overly symmetrical, neon-saturated CGI look** that instantly screams "AI generated". Our goal is **indistinguishable from an A24 / HBO / BBC prestige documentary shot on 35mm film**.

## 1. The Realism Formula (Required in Every Prompt)

Structure every shot prompt in 6 explicit layers:
1. **Shot Framing & Lens**: Exact cinematic shot size + real lens (`35mm anamorphic medium wide shot`, `50mm handheld eye-level documentary close-up`, `85mm shallow depth of field telephoto`).
2. **Real Subject & Period Accuracy**: Authentic clothing, vehicles, weathered textures, imperfect posture, natural faces (never airbrushed models).
3. **Specific Geography & Era**: E.g., `1995 outer Beijing suburban bus stop, weathered concrete shelter, peeling faded red Chinese municipal signage` or `1942 Garhwal Himalayas, slate-grey scree slopes, half-frozen glacial tarn at 16,500 feet`.
4. **Motivated Practical Lighting ONLY**: Every light source must physically exist in the scene — `flickering sodium-vapor streetlight`, `dim tungsten bus ceiling fluorescent`, `pale overcast Himalayan flat daylight`, `single kerosene lantern flame`. **Never** use generic "dramatic glowing blue/red rim lights".
5. **Atmospheric Depth & Imperfection**: `fine mist rolling across wet asphalt`, `condensation droplets on scratched glass`, `wind-whipped freezing drizzle`, `subtle lens halation`, `slight motion blur`.
6. **Film Stock & Color Science**: `Shot on Kodak Vision3 500T 35mm film, fine organic film grain, muted desaturated natural color grade, crushed moody shadows, documentary photojournalism realism, raw unpolished cinema still`.

## 2. Strict Negative Guardrails (What to Avoid)

NEVER include or imply:
- Glowing eyes, cartoonish skeletons, exaggerated monster grins, floating CGI ghosts, neon cyberpunk cyan/magenta washes.
- Plastic smooth skin, hyper-sharp HDR tone mapping, video-game Unreal Engine gloss, centered symmetrical stock-photo compositions.
- Garbled on-image text or subtitles (all typography and archival chyrons are rendered crisply in Remotion!).

## 3. Visual Continuity Anchor Card

Before generating frames for an episode, define a **1-line Continuity Anchor** reused verbatim across every scene prompt in that episode:
- *Example (Beijing Bus 375)*: `"1995 Beijing late-autumn midnight documentary film still, Kodak Vision3 500T 35mm grain, muted sodium-amber and wet slate-teal night palette, realistic atmospheric fog, natural practical lighting, candid photojournalistic realism, no text, no watermarks."`
- *Example (Roopkund Skeleton Lake)*: `"High-altitude Himalayan documentary cinema still, 35mm Kodak 250D film grain, desaturated slate-blue ice and cold overcast silver daylight, raw weathered textures, BBC/National Geographic archival realism, no text, no watermarks."`

## 4. Image-to-Video Motion Prompts (Kling / Veo / LTX-2 / Wan 2.2)

When upgrading a keyframe to full AI video motion via `pipeline/generate_video_clips.py`:
- Describe **only subtle physical camera & environment movement** — never ask the model to invent complex new actions or morph faces.
- Good: `"Slow handheld 35mm dolly push-in; cold mist drifts slowly past the wet bus windows; distant sodium streetlight flickers subtly; zero sudden morphing."`
- Bad: `"Ghost jumps at the camera and transforms into a monster while lightning explodes."`
