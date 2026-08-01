# Chef Scott Video Agents

A modular Python CLI that turns an approved recipe script into Phase 1 YouTube video artifacts: project state, validated script JSON, storyboard, free-stock asset metadata or local fallback cards, Kokoro-compatible narration, subtitles, FFmpeg render command, QC report, license report, and production report.

## Architecture

- `app/pipeline/state.py` persists resumable project state with atomic JSON writes.
- `app/agents/script.py` validates text, Markdown, CLI text, and structured JSON scripts.
- `app/agents/storyboard.py` divides narration into 5–12 second scenes and concrete culinary stock-media queries.
- `app/providers/stock.py` contains Pexels and Pixabay provider seams using environment API keys.
- `app/agents/media.py` ranks assets deterministically and creates local fallback SVG title/step cards when stock media is unavailable.
- `app/providers/local.py` detects Kokoro and otherwise creates labeled development fallback WAV narration.
- `app/agents/subtitles.py` writes SRT, WebVTT, and JSON subtitle timelines.
- `app/rendering/ffmpeg.py` builds safe argument-array FFmpeg commands for 1920x1080 H.264/AAC MP4 output.
- `app/agents/post.py` generates QC, license, and production reports.

## Installation

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Install FFmpeg with your platform package manager, for example `apt-get install ffmpeg`, `brew install ffmpeg`, or a Windows FFmpeg build on PATH. Rendering and FFprobe QC require `ffmpeg` and `ffprobe`.

Install Kokoro TTS locally according to the current Kokoro project instructions. If Kokoro is not installed, the pipeline still runs with a clearly labeled development fallback WAV that is not final production narration.

## Environment variables

Copy `.env.example` to `.env` and fill only local secrets. Never commit real credentials.

- `PEXELS_API_KEY` enables Pexels stock search/downloads.
- `PIXABAY_API_KEY` enables Pixabay fallback search/downloads.
- `VIDEO_AGENT_LOG_LEVEL` controls logging verbosity.
- `VIDEO_AGENT_DEFAULT_VOICE` can select a Kokoro voice.
- `VIDEO_AGENT_MAX_DOWNLOAD_MB` controls download safety limits.

## CLI workflow

```bash
python -m app create-project --title "How to Make Apple Crisp for 50 People" --script examples/apple_crisp_script.md
python -m app plan-scenes --project projects/how-to-make-apple-crisp-for-50-people --script examples/apple_crisp_script.md --no-download
python -m app fetch-assets --project projects/how-to-make-apple-crisp-for-50-people --script examples/apple_crisp_script.md --no-download
python -m app generate-narration --project projects/how-to-make-apple-crisp-for-50-people --script examples/apple_crisp_script.md --no-download
python -m app generate-subtitles --project projects/how-to-make-apple-crisp-for-50-people --script examples/apple_crisp_script.md --no-download
python -m app render --project projects/how-to-make-apple-crisp-for-50-people --script examples/apple_crisp_script.md --no-download
python -m app qc --project projects/how-to-make-apple-crisp-for-50-people --script examples/apple_crisp_script.md --no-download
python -m app build-video --project projects/how-to-make-apple-crisp-for-50-people --script examples/apple_crisp_script.md --no-download --render
```

Useful flags include `--dry-run`, `--resume`, `--force`, `--skip-approval`, `--max-scenes`, `--no-download`, `--no-narration`, `--no-subtitles`, and `--verbose`.

## Approval checkpoints

File approvals are stored in `approvals/`:

```bash
python -m app approve --project projects/how-to-make-apple-crisp-for-50-people --stage storyboard
```

Tests, dry runs, and `--skip-approval` do not require approval.

## Demonstration

The included script is `examples/apple_crisp_script.md`. It targets a 4–6 minute professional-chef explanation and labels food-safety holding/cooling/reheating details for review instead of inventing exact rules.

## Licensing responsibilities

Pexels and Pixabay metadata is recorded, but operators remain responsible for verifying current provider license terms and suitability before publishing. Local fallback cards are original generated assets.

## Troubleshooting

- Missing FFmpeg: install `ffmpeg` and ensure `ffmpeg`/`ffprobe` are on PATH.
- Missing Kokoro: install Kokoro and voices; until then, narration is development fallback only.
- Missing stock API keys: run with `--no-download` or rely on fallback visuals.
- QC below 80: inspect `reports/qc-report.md` for exact corrections.

## Known limitations

Phase 1 uses simple cards/solid rendering and does not yet perform advanced clip compositing, cinematic edits, automatic YouTube publishing, paid generation APIs, or full speech alignment.

## Phase 2 review workflow

Phase 2 adds deterministic storyboard enrichment, asset-candidate review, local approval controls, brand presets, optional local music command construction, Short edit plans, thumbnail variants, expanded QC, and dependency-aware scene revisions while keeping default media-production cost at $0.

Key commands:

```bash
python -m app dashboard --project projects/how-to-make-apple-crisp-for-50-people
python -m app generate-candidates --project projects/how-to-make-apple-crisp-for-50-people --no-download
python -m app approve-asset --project projects/how-to-make-apple-crisp-for-50-people --scene 4 --candidate fallback-scene-4
python -m app replace-asset --project projects/how-to-make-apple-crisp-for-50-people --scene 7 --file local-assets/apple-topping.mp4
python -m app build-short --project projects/how-to-make-apple-crisp-for-50-people --candidate 1
python -m app build-thumbnails --project projects/how-to-make-apple-crisp-for-50-people
python -m app audio-qc --project projects/how-to-make-apple-crisp-for-50-people
python -m app revise-scene --project projects/how-to-make-apple-crisp-for-50-people --scene 7 --new-query "chef spreading oat crumble over sliced apples"
```

See `docs/phase2.md` for dashboard security, manual uploads, music licensing, Short workflow, thumbnail workflow, partial rerendering, QC scoring, and demonstration notes.
