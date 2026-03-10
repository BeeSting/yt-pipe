---
name: yt-pipe
description: >
  Use this skill whenever the user wants to research YouTube videos using
  NotebookLM, push YouTube content into NotebookLM, extract captions from
  YouTube videos, create notebooks from video content, generate audio overviews
  or podcasts from YouTube sources, build study guides or infographics from
  video research, or run any YouTube-to-NotebookLM pipeline. Also triggers for:
  "analyze this YouTube video", "create a podcast from these videos", "research
  trending videos on [topic]", "add YouTube captions to NotebookLM", "generate
  a quiz from this video". Always use this skill when NotebookLM + YouTube are
  mentioned together, even casually.
---

# yt-pipe: YouTube → NotebookLM Research Pipeline

Free research pipeline: find YouTube videos with `yt-dlp`, push them into NotebookLM, generate analysis deliverables (podcasts, study guides, quizzes, etc.) — all without consuming Claude tokens for analysis.

**Scripts location:** `~/.claude/skills/yt-pipe/scripts/`
**References:** `~/.claude/skills/yt-pipe/references/`

## Prerequisites

```bash
# Verify tools are installed
yt-dlp --version          # Need 2024.01+
notebooklm --version      # Need 0.3.0+
notebooklm auth check     # Must pass — run `notebooklm login` if not
```

Python 3.12: `/opt/homebrew/bin/python3.12`

## Quick Start (3-Command Flow)

```bash
# 1. Search YouTube and extract metadata + captions
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/search_youtube.py \
  "your search query" --max-results 5 --output videos.json

# 2. Push videos into a new NotebookLM notebook
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/youtube_to_notebook.py \
  --name "Research: Your Topic" --videos videos.json --output notebook_id.txt

# 3. Generate deliverables from the notebook
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/batch_generate.py \
  --notebook-id $(cat notebook_id.txt) --types audio study-guide --output-dir ./output/
```

## Authentication

NotebookLM requires Google auth. Check and refresh:

```bash
notebooklm auth check          # Quick check
notebooklm auth check --test   # Full validation with network test
notebooklm login               # Re-authenticate (opens Chromium browser)
```

Auth is stored at `~/.notebooklm/storage_state.json`. Google session cookies expire every few weeks — user must re-run `notebooklm login` when that happens.

## Step 1: YouTube Search & Caption Extraction

### Basic Search
```bash
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/search_youtube.py \
  "AI infrastructure trends" --max-results 10 --output videos.json
```

### What It Does
- Uses `yt-dlp` to search YouTube: `yt-dlp "ytsearch{N}:{query}" --print-json`
- Extracts per video: title, URL, description, upload date, view count, channel
- Extracts English captions (auto-generated or manual)
- Falls back to description if no captions available
- Outputs JSON with video metadata + caption text

### Output Format (videos.json)
```json
[
  {
    "id": "dQw4w9WgXcQ",
    "title": "Video Title",
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "channel": "Channel Name",
    "upload_date": "20240115",
    "view_count": 123456,
    "description": "Video description...",
    "captions": "Full caption text here...",
    "has_captions": true
  }
]
```

### Advanced Search Options
```bash
# Search with date filter (via yt-dlp flags passed through)
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/search_youtube.py \
  "topic" --max-results 20 --output results.json

# Specific video URLs (skip search, just extract captions)
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/search_youtube.py \
  --urls "https://youtube.com/watch?v=ID1" "https://youtube.com/watch?v=ID2" \
  --output videos.json
```

## Step 2: Push Sources to NotebookLM

### From Search Results
```bash
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/youtube_to_notebook.py \
  --name "Research: AI Trends" --videos videos.json --output notebook_id.txt
```

### From Direct URLs
```bash
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/youtube_to_notebook.py \
  --name "Video Analysis" \
  --urls "https://youtube.com/watch?v=ID1" "https://youtube.com/watch?v=ID2" \
  --output notebook_id.txt
```

### Into Existing Notebook
```bash
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/youtube_to_notebook.py \
  --notebook-id abc123de-... --videos videos.json
```

### What It Does
1. Creates or selects a NotebookLM notebook
2. Adds YouTube URLs directly as sources (NotebookLM handles transcription natively)
3. If URL method fails for a video, falls back to uploading extracted caption text
4. Waits for source processing to complete
5. Prints notebook ID for downstream use

## Step 3: Generate Deliverables

### Single Type
```bash
notebooklm use $(cat notebook_id.txt)
notebooklm generate audio "Focus on key insights"
```

### Multiple Types (Batch)
```bash
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/batch_generate.py \
  --notebook-id $(cat notebook_id.txt) \
  --types audio study-guide quiz \
  --output-dir ./research_output/
```

### All Supported Types

| Type | Command | Download Format |
|------|---------|-----------------|
| Podcast | `generate audio` | .mp3 |
| Video | `generate video` | .mp4 |
| Study Guide | `generate report --format study-guide` | .md |
| Briefing Doc | `generate report --format briefing-doc` | .md |
| FAQ | `generate report --format briefing-doc --append "Format as FAQ"` | .md |
| Quiz | `generate quiz` | .json/.md |
| Flashcards | `generate flashcards` | .json/.md |
| Infographic | `generate infographic` | .png |
| Slide Deck | `generate slide-deck` | .pdf/.pptx |
| Mind Map | `generate mind-map` | .json |
| Data Table | `generate data-table "Extract key data"` | .csv |
| Timeline | `generate report --format custom --append "Create a timeline"` | .md |

## Batch Workflows

### Full Pipeline: Topic Research
```bash
# Search → Push → Generate (all automated)
QUERY="quantum computing breakthroughs 2024"
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/search_youtube.py \
  "$QUERY" --max-results 8 --output /tmp/videos.json

/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/youtube_to_notebook.py \
  --name "Research: $QUERY" --videos /tmp/videos.json --output /tmp/nb_id.txt

/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/batch_generate.py \
  --notebook-id $(cat /tmp/nb_id.txt) \
  --types audio study-guide quiz flashcards \
  --output-dir ./quantum_research/
```

### Channel Deep-Dive
```bash
# Extract captions from specific channel videos
/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/search_youtube.py \
  --urls "URL1" "URL2" "URL3" --output channel_vids.json

/opt/homebrew/bin/python3.12 ~/.claude/skills/yt-pipe/scripts/youtube_to_notebook.py \
  --name "Channel Analysis" --videos channel_vids.json --output nb.txt
```

## Download & Export

After generation completes:

```bash
notebooklm download audio ./podcast.mp3
notebooklm download report ./study-guide.md
notebooklm download quiz --format markdown ./quiz.md
notebooklm download flashcards --format markdown ./cards.md
notebooklm download slide-deck --format pptx ./slides.pptx
notebooklm download mind-map ./mindmap.json
notebooklm download data-table ./data.csv
```

## Error Handling

| Error | Cause | Fix |
|-------|-------|-----|
| Auth check fails | Session expired | `notebooklm login` |
| No captions found | Video has no subs | Falls back to description automatically |
| `yt-dlp` rate limited | Too many requests | Add `--sleep-interval 2` |
| Generation rate limited | Google API limit | Wait 5-10 min, retry with `--retry 3` |
| Source add fails for URL | NotebookLM rejection | Script auto-falls back to text upload |
| `artifact wait` timeout | Long generation | Increase `--timeout` or check manually |

## Autonomy Rules

**Run automatically (no confirmation):**
- `search_youtube.py` — search and extract captions
- `youtube_to_notebook.py` — create notebook and add sources
- `notebooklm source list` — check source status
- `notebooklm artifact list` — check artifact status

**Ask before running:**
- `batch_generate.py` — triggers generation (long-running)
- `notebooklm generate *` — content generation
- `notebooklm download *` — writes files to disk

## Tips

- **Token efficiency:** NotebookLM's Gemini analysis does NOT consume Claude tokens. Keep analysis in NotebookLM, keep orchestration in Claude Code.
- **YouTube URLs preferred:** NotebookLM handles transcription natively from URLs. Only fall back to raw caption text if URL method fails.
- **Rate limits:** Use `--retry 3` on generate commands and `--sleep-interval 2` in yt-dlp to avoid throttling.
- **Debug:** `NOTEBOOKLM_LOG_LEVEL=DEBUG notebooklm {command}`
