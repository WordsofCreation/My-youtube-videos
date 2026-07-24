# Chef Scott’s Recipe Table Video Agent System

A modular Python 3.11+ CLI application that converts a recipe, article, topic, text, or URL into project artifacts for a YouTube video: script, scene manifest, narration timing, subtitles, asset/license metadata, FFmpeg render commands, SEO metadata, thumbnail metadata, QC, and a production report.

The architecture separates responsibilities across specialized agents and provider interfaces so free/local tools are the default while future paid providers can be added without changing agent logic.

## Setup

1. Install Python 3.11+ and FFmpeg.
2. Create a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set `PEXELS_API_KEY` and `PIXABAY_API_KEY` if you want real stock downloads.

Secrets are read from environment variables and are never written to generated project reports.

## CLI examples

```bash
python -m app create-project --title "How to Make Apple Crisp for 50 People"
python -m app build-video --title "How to Make Apple Crisp for 50 People" --dry-run
python -m app build-video --project projects/how-to-make-apple-crisp-for-50-people --dry-run
python -m app render --project projects/how-to-make-apple-crisp-for-50-people
python -m app qc --project projects/how-to-make-apple-crisp-for-50-people
python -m app build-short --project projects/how-to-make-apple-crisp-for-50-people
python -m app regenerate-scene --project projects/how-to-make-apple-crisp-for-50-people --scene 7
python -m app report --project projects/how-to-make-apple-crisp-for-50-people
```

Use `--dry-run` to generate plans and manifests without API downloads or rendering. Generated binary media files such as WAV, MP4, PNG, and JPG are intentionally ignored by Git so pull requests remain text-reviewable.

## Agents

Implemented agents include project direction, content extraction, research/fact checking, scriptwriting, script critique, storyboard direction, visual assets, narration, audio direction, subtitles, video editing command generation, short-form adaptation, thumbnail metadata, SEO/publishing preparation, copyright/licensing, QC, cost control, and reporting.

## Current milestone status

Phase 1 is functional for dry-run/demo artifact generation and FFmpeg command construction. Kokoro TTS is exposed through a provider interface with a valid local WAV fallback when model files are not installed. Real Pexels/Pixabay downloads are used only when API keys are present and dry-run is disabled.

The system intentionally does not claim a generated video is production-ready until license and QC reports approve it.
