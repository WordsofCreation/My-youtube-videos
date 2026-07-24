# Implementation Plan

1. Build the CLI and local project folder/state system.
2. Define Pydantic schemas for content, scripts, scenes, assets, and project state.
3. Implement provider abstractions for stock, TTS, music, image/video generation, language models, and storage.
4. Implement agents in dependency order from extraction through report generation.
5. Generate reproducible FFmpeg commands and persist them in the render folder.
6. Add automated tests for validation, segmentation, subtitles, dedupe/fallback, retries, commands, resume, cost limits, license completeness, and an end-to-end mocked pipeline.
7. Run the apple crisp demonstration in dry-run mode.
8. Later phases add richer rendering, visual preview, dashboard, editor, optional paid providers, and publishing integrations.
