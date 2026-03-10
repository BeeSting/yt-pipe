# yt-pipe: YouTube → NotebookLM Research Pipeline

A Claude Code skill that turns YouTube videos into AI-powered research deliverables — podcasts, study guides, quizzes, slide decks, and more — using Google's NotebookLM as the analysis engine.

**Zero Claude tokens spent on analysis.** NotebookLM's Gemini handles all content processing. Claude Code just orchestrates the pipeline.

## What It Does

```
YouTube Search → Caption Extraction → NotebookLM Notebook → AI Deliverables
     yt-dlp           yt-dlp              notebooklm-py        notebooklm-py
```

1. **Search YouTube** for videos on any topic (or provide specific URLs)
2. **Extract captions** automatically (auto-generated or manual subtitles)
3. **Push into NotebookLM** as sources (URLs preferred, text fallback)
4. **Generate deliverables**: podcasts, videos, study guides, quizzes, flashcards, infographics, slide decks, mind maps, data tables, timelines

## Quick Start

### Prerequisites

```bash
# 1. Install yt-dlp (YouTube downloader)
brew install yt-dlp          # macOS
pip install yt-dlp            # or via pip

# 2. Install notebooklm-py (NotebookLM CLI)
pip install notebooklm-py

# 3. Authenticate with Google
notebooklm login              # Opens browser for OAuth

# 4. Install the Claude Code skill
git clone https://github.com/YOUR_USERNAME/yt-pipe.git ~/.claude/skills/yt-pipe
```

### 3-Command Pipeline

```bash
# 1. Search YouTube and extract captions
python3 ~/.claude/skills/yt-pipe/scripts/search_youtube.py \
  "AI infrastructure trends" --max-results 5 --output videos.json

# 2. Push videos into a new NotebookLM notebook
python3 ~/.claude/skills/yt-pipe/scripts/youtube_to_notebook.py \
  --name "Research: AI Infrastructure" --videos videos.json --output notebook_id.txt

# 3. Generate deliverables
python3 ~/.claude/skills/yt-pipe/scripts/batch_generate.py \
  --notebook-id $(cat notebook_id.txt) --types audio study-guide quiz --output-dir ./output/
```

### Or Just Use It in Claude Code

Once installed as a skill, Claude Code triggers it automatically when you say things like:

- "Create a podcast about quantum computing from YouTube videos"
- "Research AI trends on YouTube and make a study guide"
- "Analyze these YouTube videos in NotebookLM"
- "Generate flashcards from this YouTube playlist"

## Installation

### As a Claude Code Skill

```bash
# Clone into your skills directory
git clone https://github.com/YOUR_USERNAME/yt-pipe.git ~/.claude/skills/yt-pipe

# Verify
ls ~/.claude/skills/yt-pipe/SKILL.md
```

Claude Code automatically detects skills in `~/.claude/skills/`. No further configuration needed.

### Standalone (Without Claude Code)

The scripts work independently — no Claude Code required:

```bash
git clone https://github.com/YOUR_USERNAME/yt-pipe.git
cd yt-pipe
pip install yt-dlp notebooklm-py
notebooklm login
python3 scripts/search_youtube.py "your topic" --max-results 10 --output videos.json
```

## Scripts

### `search_youtube.py` — YouTube Search & Caption Extraction

```bash
# Search by query
python3 scripts/search_youtube.py "machine learning 2024" \
  --max-results 10 --output videos.json

# Specific URLs (skip search)
python3 scripts/search_youtube.py \
  --urls "https://youtube.com/watch?v=ID1" "https://youtube.com/watch?v=ID2" \
  --output videos.json

# Skip caption extraction (metadata only)
python3 scripts/search_youtube.py "topic" --no-captions --output videos.json
```

**Output:** JSON array with video metadata + extracted caption text.

**Options:**
| Flag | Default | Description |
|------|---------|-------------|
| `--max-results` | 5 | Number of search results |
| `--output` / `-o` | videos.json | Output file path |
| `--urls` | — | Specific URLs (skips search) |
| `--sleep-interval` | 2.0 | Delay between requests (rate limiting) |
| `--no-captions` | false | Skip caption extraction |

### `youtube_to_notebook.py` — Push to NotebookLM

```bash
# Create new notebook from search results
python3 scripts/youtube_to_notebook.py \
  --name "Research: Topic" --videos videos.json --output notebook_id.txt

# Add to existing notebook
python3 scripts/youtube_to_notebook.py \
  --notebook-id abc123 --videos videos.json

# Direct URLs (no videos.json needed)
python3 scripts/youtube_to_notebook.py \
  --name "Quick Analysis" \
  --urls "https://youtube.com/watch?v=ID1" "https://youtube.com/watch?v=ID2"
```

**How it works:**
1. Creates (or selects) a NotebookLM notebook
2. Adds YouTube URLs as sources (NotebookLM transcribes natively)
3. If URL fails, falls back to uploading extracted caption text
4. Waits for all sources to be processed

**Options:**
| Flag | Default | Description |
|------|---------|-------------|
| `--name` | — | Create new notebook with this name |
| `--notebook-id` | — | Use existing notebook |
| `--videos` | — | Path to videos.json |
| `--urls` | — | Direct YouTube URLs |
| `--output` / `-o` | — | File to write notebook ID to |
| `--no-wait` | false | Don't wait for source processing |
| `--timeout` | 300 | Source processing timeout (seconds) |

### `batch_generate.py` — Generate Deliverables

```bash
# Generate multiple types
python3 scripts/batch_generate.py \
  --notebook-id $(cat notebook_id.txt) \
  --types audio study-guide quiz flashcards \
  --output-dir ./research_output/

# Generate without downloading
python3 scripts/batch_generate.py \
  --notebook-id ID --types audio video --no-download

# Start generation without waiting
python3 scripts/batch_generate.py \
  --notebook-id ID --types audio --no-wait
```

**Supported types:**

| Type | Output | Typical Time |
|------|--------|-------------|
| `audio` | .mp3 (podcast) | 10-20 min |
| `video` | .mp4 | 15-45 min |
| `study-guide` | .md | 5-15 min |
| `briefing` | .md | 5-15 min |
| `faq` | .md | 5-15 min |
| `quiz` | .md | 5-15 min |
| `flashcards` | .md | 5-15 min |
| `infographic` | .png | 5-15 min |
| `slide-deck` | .pptx | 5-15 min |
| `mind-map` | .json | instant |
| `data-table` | .csv | 5-15 min |
| `timeline` | .md | 5-15 min |

## File Structure

```
yt-pipe/
├── SKILL.md                              # Claude Code skill definition
├── README.md                             # This file
├── scripts/
│   ├── search_youtube.py                 # YouTube search + caption extraction
│   ├── youtube_to_notebook.py            # Push sources to NotebookLM
│   └── batch_generate.py                 # Generate and download deliverables
└── references/
    ├── notebooklm-commands.md            # NotebookLM CLI reference
    └── youtube-search-patterns.md        # yt-dlp search syntax reference
```

## Example Workflows

### Topic Research → Podcast

```bash
python3 scripts/search_youtube.py "quantum computing breakthroughs" \
  --max-results 8 --output /tmp/videos.json

python3 scripts/youtube_to_notebook.py \
  --name "Quantum Computing Research" --videos /tmp/videos.json --output /tmp/nb.txt

notebooklm use $(cat /tmp/nb.txt)
notebooklm generate audio "Focus on practical applications and recent breakthroughs"
# Wait 10-20 minutes...
notebooklm download audio ./quantum-podcast.mp3
```

### Channel Deep-Dive → Study Guide

```bash
python3 scripts/search_youtube.py \
  --urls "https://youtube.com/watch?v=..." "https://youtube.com/watch?v=..." \
  --output channel.json

python3 scripts/youtube_to_notebook.py \
  --name "Channel Analysis" --videos channel.json --output nb.txt

python3 scripts/batch_generate.py \
  --notebook-id $(cat nb.txt) --types study-guide quiz flashcards \
  --output-dir ./channel_study/
```

### Conference Talks → Executive Summary

```bash
python3 scripts/search_youtube.py "NeurIPS 2024 keynote" \
  --max-results 5 --output talks.json

python3 scripts/youtube_to_notebook.py \
  --name "NeurIPS 2024 Highlights" --videos talks.json --output nb.txt

notebooklm use $(cat nb.txt)
notebooklm generate report --format briefing-doc
notebooklm download report ./neurips-summary.md
```

## Error Handling

| Error | Cause | Fix |
|-------|-------|-----|
| `notebooklm login` fails | Session expired | Re-run `notebooklm login` |
| No captions found | Video has no subtitles | Automatic fallback to description |
| yt-dlp rate limited | Too many requests | Increase `--sleep-interval` |
| Generation rate limited | Google API quota | Wait 5-10 min, retry |
| Source add fails | NotebookLM rejection | Automatic fallback to text upload |

## Dependencies

| Tool | Required Version | Install |
|------|-----------------|---------|
| Python | 3.10+ | — |
| yt-dlp | 2024.01+ | `brew install yt-dlp` or `pip install yt-dlp` |
| notebooklm-py | 0.3.0+ | `pip install notebooklm-py` |

## How It Works Under the Hood

1. **`search_youtube.py`** uses `yt-dlp` (a youtube-dl fork) to search YouTube and extract video metadata. It then downloads subtitle files (VTT/SRT format), strips timestamps and formatting, and produces clean caption text.

2. **`youtube_to_notebook.py`** uses the `notebooklm` CLI to create notebooks and add sources. YouTube URLs are added directly (NotebookLM handles transcription natively). If that fails, it uploads the extracted caption text as a plain text file.

3. **`batch_generate.py`** orchestrates multi-artifact generation: starts all generations, waits for completion, then downloads results. Each artifact type maps to specific `notebooklm generate` and `notebooklm download` commands.

## License

MIT
