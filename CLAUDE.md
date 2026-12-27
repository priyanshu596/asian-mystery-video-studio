# CLAUDE.md

See [`AGENTS.md`](./AGENTS.md) for the complete architecture, installed skills, and production workflow.

When asked to create a new Asian mystery/horror video:
1. Read `skills/asian-mystery-director/SKILL.md` first.
2. Use `skills/asian-mystery-storytelling/SKILL.md` for the script and `skills/photorealistic-cinema-prompting/SKILL.md` for visuals.
3. Run `.venv/bin/python pipeline/build_episode.py <episode.json>` to generate voice, word-synced captions, soundscape, and `timeline.json`.
4. Render with `npx remotion render` and verify with `.venv/bin/python pipeline/qc_video.py`.
