# NotebookLM CLI Command Reference

Full reference for `notebooklm-py` v0.3.3 CLI commands.

## Authentication

```bash
# Log in via browser (opens Chromium, saves to ~/.notebooklm/storage_state.json)
notebooklm login

# Quick auth check
notebooklm auth check

# Full auth check with network test
notebooklm auth check --test

# JSON output for scripting
notebooklm auth check --json
```

## Session Management

```bash
# Set active notebook context
notebooklm use <notebook_id>

# Show current context (active notebook, auth status)
notebooklm status

# Clear current notebook context
notebooklm clear
```

## Notebooks

```bash
# List all notebooks
notebooklm list
notebooklm list --json

# Create a new notebook
notebooklm create "Notebook Title"
notebooklm create "Title" --json    # Returns {"id": "...", "title": "..."}

# Delete a notebook (destructive!)
notebooklm delete <notebook_id>

# Rename a notebook
notebooklm rename <notebook_id> "New Title"

# Get notebook summary with AI-generated insights
notebooklm summary
```

## Sources

```bash
# Add a source (URL, file, YouTube URL)
notebooklm source add "https://example.com"
notebooklm source add "https://youtube.com/watch?v=ID"
notebooklm source add ./document.pdf
notebooklm source add "text content" --json

# Add source with explicit notebook ID (parallel-safe)
notebooklm source add "URL" --notebook <notebook_id>

# Add from Google Drive
notebooklm source add-drive "search query"

# Add via web research
notebooklm source add-research "query"                    # Fast mode (default)
notebooklm source add-research "query" --mode deep        # Deep research
notebooklm source add-research "query" --mode deep --no-wait  # Non-blocking
notebooklm source add-research "query" --from drive       # Search Google Drive

# List sources
notebooklm source list
notebooklm source list --json

# Get source details
notebooklm source get <source_id>

# Get indexed full text of a source
notebooklm source fulltext <source_id>
notebooklm source fulltext <source_id> --json

# Get source guide (auto-generated summary)
notebooklm source guide <source_id>

# Wait for source processing
notebooklm source wait <source_id>
notebooklm source wait <source_id> -n <notebook_id> --timeout 120

# Check for stale sources
notebooklm source stale

# Refresh a source
notebooklm source refresh <source_id>

# Rename a source
notebooklm source rename <source_id> "New Title"

# Delete a source
notebooklm source delete <source_id>
```

## Research

```bash
# Check research status
notebooklm research status
notebooklm research status -n <notebook_id>

# Wait for research completion and import sources
notebooklm research wait --import-all
notebooklm research wait -n <notebook_id> --import-all --timeout 300
```

## Chat

```bash
# Ask a question
notebooklm ask "What are the key points?"

# Ask with specific sources
notebooklm ask "question" -s <source_id1> -s <source_id2>

# Ask with JSON output (includes references/citations)
notebooklm ask "question" --json

# Save answer as a note
notebooklm ask "question" --save-as-note
notebooklm ask "question" --save-as-note --note-title "Summary"

# Continue a specific conversation
notebooklm ask "follow-up" -c <conversation_id>

# Show conversation history
notebooklm history
notebooklm history --save                    # Save as note
notebooklm history --save --note-title "Research Log"

# Configure chat persona
notebooklm configure
```

## Notes

```bash
# Create a note
notebooklm note create "Note content" --title "My Note"

# List notes
notebooklm note list

# Get a note
notebooklm note get <note_id>

# Rename a note
notebooklm note rename <note_id> "New Title"

# Delete a note
notebooklm note delete <note_id>

# Save a note
notebooklm note save "content" --title "Title"
```

## Generation

All generate commands support:
- `--json` for machine-readable output
- `-s <source_id>` to use specific sources (repeatable)
- `--language <code>` to set output language
- `--retry N` for automatic retry on rate limits
- `--notebook <id>` for parallel-safe execution

```bash
# Audio (Podcast)
notebooklm generate audio                              # Default
notebooklm generate audio "Focus on key insights"      # With instructions
notebooklm generate audio --format deep-dive            # Format: deep-dive|brief|critique|debate
notebooklm generate audio --length short                # Length: short|default|long
notebooklm generate audio --json                        # Returns task_id

# Video
notebooklm generate video                              # Default
notebooklm generate video "Explain the main concepts"  # With instructions
notebooklm generate video --format explainer            # Format: explainer|brief
notebooklm generate video --style whiteboard            # Style: auto|classic|whiteboard|kawaii|anime|watercolor|retro-print|heritage|paper-craft

# Report (Study Guide, Briefing, Blog, Custom)
notebooklm generate report --format study-guide
notebooklm generate report --format briefing-doc
notebooklm generate report --format blog-post
notebooklm generate report --format custom --append "Create a detailed comparison"
notebooklm generate report --format study-guide --append "Target audience: beginners"

# Quiz
notebooklm generate quiz                               # Default
notebooklm generate quiz --difficulty hard              # Difficulty: easy|medium|hard
notebooklm generate quiz --quantity more                # Quantity: fewer|standard|more

# Flashcards
notebooklm generate flashcards
notebooklm generate flashcards --difficulty easy --quantity more

# Infographic
notebooklm generate infographic
notebooklm generate infographic --orientation landscape  # landscape|portrait|square
notebooklm generate infographic --detail detailed        # concise|standard|detailed

# Slide Deck
notebooklm generate slide-deck
notebooklm generate slide-deck --format detailed         # detailed|presenter
notebooklm generate slide-deck --length short            # default|short

# Slide Revision (modify a specific slide)
notebooklm generate revise-slide "Make it more concise" --artifact <id> --slide 0

# Mind Map (sync, instant — no wait needed)
notebooklm generate mind-map

# Data Table (requires description)
notebooklm generate data-table "Extract all mentioned statistics"
```

## Artifacts

```bash
# List all artifacts
notebooklm artifact list
notebooklm artifact list --json

# Get artifact details
notebooklm artifact get <artifact_id>

# Wait for artifact completion
notebooklm artifact wait <artifact_id>
notebooklm artifact wait <artifact_id> -n <notebook_id> --timeout 600

# Poll artifact status
notebooklm artifact poll <artifact_id>

# Get artifact suggestions
notebooklm artifact suggestions

# Rename an artifact
notebooklm artifact rename <artifact_id> "New Name"

# Delete an artifact
notebooklm artifact delete <artifact_id>

# Export to Google Docs/Sheets
notebooklm artifact export <artifact_id> google-docs
notebooklm artifact export <artifact_id> google-sheets
```

## Downloads

```bash
# Audio
notebooklm download audio ./podcast.mp3
notebooklm download audio ./podcast.mp3 -a <artifact_id> -n <notebook_id>

# Video
notebooklm download video ./video.mp4

# Report (study guide, briefing, etc.)
notebooklm download report ./report.md

# Slide Deck
notebooklm download slide-deck ./slides.pdf              # Default PDF
notebooklm download slide-deck ./slides.pptx --format pptx  # Editable PPTX

# Quiz
notebooklm download quiz ./quiz.json                     # Default JSON
notebooklm download quiz --format markdown ./quiz.md     # Markdown
notebooklm download quiz --format html ./quiz.html       # HTML

# Flashcards
notebooklm download flashcards ./cards.json
notebooklm download flashcards --format markdown ./cards.md

# Infographic
notebooklm download infographic ./infographic.png

# Mind Map
notebooklm download mind-map ./map.json

# Data Table
notebooklm download data-table ./data.csv

# Batch download all of a type
notebooklm download audio --all
```

## Language

```bash
# List supported languages (80+)
notebooklm language list

# Get current language
notebooklm language get

# Set language (global setting)
notebooklm language set en
notebooklm language set zh_Hans   # Simplified Chinese
notebooklm language set ja        # Japanese

# Local-only (skip server sync)
notebooklm language set zh_Hans --local
notebooklm language get --local
```

## Sharing

```bash
# Check sharing status
notebooklm share status

# Set public access
notebooklm share public --level viewer

# Add specific user
notebooklm share add "user@example.com" --level editor

# Remove user
notebooklm share remove "user@example.com"

# Update access level
notebooklm share update "user@example.com" --level viewer

# Set view level
notebooklm share view-level viewer
```

## Debugging

```bash
# Verbose output
notebooklm -v <command>      # INFO level
notebooklm -vv <command>     # DEBUG level

# Environment variable for debug
NOTEBOOKLM_LOG_LEVEL=DEBUG notebooklm <command>

# Version
notebooklm --version

# Help
notebooklm --help
notebooklm <command> --help

# Skill management
notebooklm skill install
notebooklm skill show
notebooklm skill status
notebooklm skill uninstall
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Error (not found, processing failed, rate limited) |
| 2 | Timeout (wait commands only) |

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `NOTEBOOKLM_HOME` | Custom config directory (default: `~/.notebooklm`) |
| `NOTEBOOKLM_AUTH_JSON` | Inline auth JSON for CI/CD |
| `NOTEBOOKLM_LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING) |
