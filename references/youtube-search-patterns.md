# YouTube Search Patterns with yt-dlp

Reference for yt-dlp search syntax, caption extraction, and filtering.

## Search Syntax

```bash
# Basic search (N results)
yt-dlp "ytsearch5:your query here" --print-json --no-download

# Search with more results
yt-dlp "ytsearch20:AI trends 2024" --print-json --no-download

# Single result
yt-dlp "ytsearch1:exact video title" --print-json --no-download
```

## Caption Extraction

```bash
# Extract auto-generated or manual English captions
yt-dlp URL --write-auto-sub --write-sub --sub-langs "en.*,en" --skip-download --sub-format vtt

# Extract all available subtitle languages
yt-dlp URL --write-auto-sub --write-sub --sub-langs all --skip-download --list-subs

# List available subtitles without downloading
yt-dlp URL --list-subs

# Preferred format order
yt-dlp URL --write-auto-sub --sub-langs "en" --sub-format "vtt/srt/best" --skip-download
```

### Caption Language Priority
- `en` — Manual English subtitles (highest quality)
- `en-orig` — Original English auto-generated
- `en-US` — US English variant
- `en.*` — Any English variant (wildcard)

### Handling Auto-Generated vs Manual Captions
- `--write-sub` — Download manual (human-created) subtitles
- `--write-auto-sub` — Download auto-generated subtitles
- Use both flags together: manual takes priority if available, auto-gen as fallback

## Rate Limiting & Throttling Prevention

```bash
# Sleep between requests (RECOMMENDED for batch operations)
yt-dlp --sleep-interval 2 --max-sleep-interval 5

# Sleep between subtitle downloads
yt-dlp --sleep-requests 1

# Limit download rate
yt-dlp --limit-rate 1M

# Retry on failure
yt-dlp --retries 3 --retry-sleep 5
```

**Best practices:**
- Always use `--sleep-interval 2` for searches with 5+ results
- Use `--sleep-requests 1` when extracting captions from multiple videos
- If you get 429 errors, increase sleep intervals to 5-10 seconds

## Filtering Results

### By Date
```bash
# Videos uploaded after a date
yt-dlp "ytsearch10:query" --dateafter 20240101

# Videos uploaded before a date
yt-dlp "ytsearch10:query" --datebefore 20241231

# Date range
yt-dlp "ytsearch10:query" --dateafter 20240601 --datebefore 20240630

# Relative dates (last 30 days)
yt-dlp "ytsearch10:query" --dateafter now-30days
```

### By Duration
```bash
# Match filter for duration (in seconds)
yt-dlp "ytsearch20:query" --match-filter "duration > 300"     # > 5 minutes
yt-dlp "ytsearch20:query" --match-filter "duration < 1800"    # < 30 minutes
yt-dlp "ytsearch20:query" --match-filter "duration > 600 & duration < 3600"  # 10-60 min
```

### By View Count
```bash
# Minimum view count
yt-dlp "ytsearch20:query" --match-filter "view_count > 10000"

# Combined filters
yt-dlp "ytsearch20:query" --match-filter "view_count > 5000 & duration > 300"
```

## Metadata Extraction

```bash
# Print specific fields only
yt-dlp URL --print "%(title)s" --print "%(view_count)s" --no-download

# Full JSON metadata (for parsing)
yt-dlp URL --print-json --no-download

# Key fields in JSON output:
#   id              - Video ID
#   title           - Video title
#   webpage_url     - Full URL
#   channel         - Channel name
#   uploader        - Uploader name
#   upload_date     - YYYYMMDD format
#   view_count      - Number of views
#   like_count      - Number of likes
#   duration        - Duration in seconds
#   description     - Video description
#   tags            - List of tags
#   categories      - List of categories
#   thumbnail       - Thumbnail URL
```

## Playlist & Channel Operations

```bash
# Extract from a playlist
yt-dlp "https://youtube.com/playlist?list=PLxx" --print-json --no-download

# Extract from a channel (latest N videos)
yt-dlp "https://youtube.com/@channelname" --playlist-end 10 --print-json --no-download

# Extract from channel's specific tab
yt-dlp "https://youtube.com/@channelname/videos" --playlist-end 5 --print-json --no-download
```

## Common Patterns for yt-pipe

### Quick Topic Search
```bash
yt-dlp "ytsearch5:topic" \
  --print-json \
  --no-download \
  --sleep-interval 2 \
  --no-warnings
```

### Deep Research (More Results, Filtered)
```bash
yt-dlp "ytsearch20:topic" \
  --print-json \
  --no-download \
  --match-filter "duration > 300 & view_count > 1000" \
  --sleep-interval 3 \
  --no-warnings
```

### Caption Extraction for Known URL
```bash
yt-dlp "https://youtube.com/watch?v=ID" \
  --write-auto-sub \
  --write-sub \
  --sub-langs "en.*,en" \
  --sub-format vtt \
  --skip-download \
  --output "%(id)s.%(ext)s" \
  --no-warnings \
  --quiet
```

### Batch Caption Extraction
```bash
# From a file of URLs (one per line)
yt-dlp -a urls.txt \
  --write-auto-sub \
  --write-sub \
  --sub-langs "en.*,en" \
  --sub-format vtt \
  --skip-download \
  --sleep-interval 2 \
  --output "captions/%(id)s.%(ext)s"
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| 429 Too Many Requests | Increase `--sleep-interval` to 5-10 |
| No captions found | Check `--list-subs` to see available languages |
| Search returns wrong results | Try more specific queries, add year/topic keywords |
| Slow downloads | Use `--no-download` with `--print-json` for metadata only |
| Permission errors | Some videos are age-restricted or private |
| Format errors | Use `--sub-format "vtt/srt/best"` for fallback chain |
