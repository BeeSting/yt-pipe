#!/usr/bin/env python3
"""Push YouTube videos into a NotebookLM notebook.

Creates or uses an existing notebook, adds YouTube URLs as sources,
and waits for processing. YouTube URLs are preferred (NotebookLM handles
transcription natively). Falls back to uploading caption text if URL fails.

Usage:
    python youtube_to_notebook.py --name "Research Topic" --videos videos.json --output notebook_id.txt
    python youtube_to_notebook.py --name "Quick Analysis" --urls "https://youtube.com/watch?v=ID1" "https://youtube.com/watch?v=ID2"
    python youtube_to_notebook.py --notebook-id abc123 --videos videos.json
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def run_notebooklm(args: list[str], timeout: int = 60) -> subprocess.CompletedProcess:
    """Run notebooklm CLI with the given arguments."""
    cmd = ["notebooklm"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def create_notebook(name: str) -> str | None:
    """Create a new notebook and return its ID."""
    print(f"Creating notebook: {name}")
    result = run_notebooklm(["create", name, "--json"])

    if result.returncode != 0:
        print(f"Error creating notebook: {result.stderr}", file=sys.stderr)
        return None

    try:
        data = json.loads(result.stdout)
        # Handle both flat {"id": "..."} and nested {"notebook": {"id": "..."}}
        notebook_id = data.get("id") or data.get("notebook", {}).get("id", "")
        print(f"  → Notebook created: {notebook_id}")
        return notebook_id if notebook_id else None
    except json.JSONDecodeError:
        # Try to parse ID from non-JSON output
        for line in result.stdout.split("\n"):
            if "id" in line.lower() or len(line.strip()) > 30:
                return line.strip()
        print(f"Error parsing notebook ID: {result.stdout}", file=sys.stderr)
        return None


def set_notebook_context(notebook_id: str) -> bool:
    """Set the active notebook context."""
    result = run_notebooklm(["use", notebook_id])
    return result.returncode == 0


def add_source_url(url: str, notebook_id: str | None = None) -> dict | None:
    """Add a YouTube URL as a source. Returns source info dict or None on failure."""
    args = ["source", "add", url, "--json"]
    if notebook_id:
        args.extend(["--notebook", notebook_id])

    result = run_notebooklm(args, timeout=120)

    if result.returncode != 0:
        return None

    try:
        data = json.loads(result.stdout)
        # Handle nested {"source": {"id": "..."}} format
        source = data.get("source", data)
        return {"source_id": source.get("id", source.get("source_id", "unknown")), "status": "processing"}
    except json.JSONDecodeError:
        # If we got output but it's not JSON, consider it a success
        if result.stdout.strip():
            return {"source_id": "unknown", "status": "processing"}
        return None


def add_source_text(title: str, text: str, notebook_id: str | None = None) -> dict | None:
    """Add raw text as a source (fallback when URL fails)."""
    # Write text to a temp file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(f"# {title}\n\n{text}")
        temp_path = f.name

    try:
        args = ["source", "add", temp_path, "--json"]
        if notebook_id:
            args.extend(["--notebook", notebook_id])

        result = run_notebooklm(args, timeout=120)

        if result.returncode != 0:
            return None

        try:
            data = json.loads(result.stdout)
            source = data.get("source", data)
            return {"source_id": source.get("id", source.get("source_id", "unknown")), "status": "processing"}
        except json.JSONDecodeError:
            if result.stdout.strip():
                return {"source_id": "unknown", "status": "processing"}
            return None
    finally:
        os.unlink(temp_path)


def wait_for_sources(notebook_id: str, source_ids: list[str], timeout: int = 300):
    """Wait for all sources to be processed."""
    print(f"Waiting for {len(source_ids)} sources to process (timeout: {timeout}s)...")

    for source_id in source_ids:
        if source_id == "unknown":
            continue
        args = ["source", "wait", source_id, "-n", notebook_id, "--timeout", str(timeout)]
        result = run_notebooklm(args, timeout=timeout + 30)
        if result.returncode == 0:
            print(f"  → Source {source_id[:8]}... ready")
        elif result.returncode == 2:
            print(f"  → Source {source_id[:8]}... timeout (may still be processing)")
        else:
            print(f"  → Source {source_id[:8]}... error: {result.stderr.strip()[:100]}")


def load_videos(videos_path: str) -> list[dict]:
    """Load videos from JSON file."""
    with open(videos_path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Push YouTube videos into NotebookLM")
    parser.add_argument("--name", help="Notebook name (creates new notebook)")
    parser.add_argument("--notebook-id", help="Existing notebook ID (skip creation)")
    parser.add_argument("--videos", help="Path to videos.json from search_youtube.py")
    parser.add_argument("--urls", nargs="+", help="YouTube URLs to add directly")
    parser.add_argument("--output", "-o", help="File to write notebook ID to")
    parser.add_argument("--no-wait", action="store_true", help="Don't wait for source processing")
    parser.add_argument("--timeout", type=int, default=300, help="Source processing timeout (default: 300s)")

    args = parser.parse_args()

    if not args.name and not args.notebook_id:
        parser.error("Either --name (create new) or --notebook-id (use existing) is required")

    if not args.videos and not args.urls:
        parser.error("Either --videos or --urls must be provided")

    # Get or create notebook
    if args.notebook_id:
        notebook_id = args.notebook_id
        print(f"Using existing notebook: {notebook_id}")
    else:
        notebook_id = create_notebook(args.name)
        if not notebook_id:
            print("Failed to create notebook", file=sys.stderr)
            sys.exit(1)

    # Set context
    if not set_notebook_context(notebook_id):
        print(f"Warning: Could not set notebook context. Using --notebook flag.", file=sys.stderr)

    # Collect URLs to add
    urls_to_add = []
    video_metadata = {}  # url -> video dict for fallback

    if args.videos:
        videos = load_videos(args.videos)
        for v in videos:
            url = v.get("url", "")
            if url:
                urls_to_add.append(url)
                video_metadata[url] = v
    if args.urls:
        for url in args.urls:
            urls_to_add.append(url)

    if not urls_to_add:
        print("No URLs to add", file=sys.stderr)
        sys.exit(1)

    # Add sources
    source_ids = []
    print(f"\nAdding {len(urls_to_add)} sources to notebook...")

    for i, url in enumerate(urls_to_add):
        title = video_metadata.get(url, {}).get("title", url)
        print(f"  [{i+1}/{len(urls_to_add)}] Adding: {title[:60]}...")

        # Try URL first (preferred — NotebookLM handles transcription)
        result = add_source_url(url, notebook_id)

        if result:
            sid = result.get("source_id", "unknown")
            source_ids.append(sid)
            print(f"    → Added as URL source ({sid[:8]}...)")
        else:
            # Fallback: upload caption text
            video = video_metadata.get(url, {})
            captions = video.get("captions", "")
            if captions and len(captions) > 100:
                print(f"    → URL failed, falling back to text upload...")
                result = add_source_text(title, captions, notebook_id)
                if result:
                    sid = result.get("source_id", "unknown")
                    source_ids.append(sid)
                    print(f"    → Added as text source ({sid[:8]}...)")
                else:
                    print(f"    → Failed to add (both URL and text)")
            else:
                print(f"    → Failed to add (no caption text for fallback)")

        # Small delay between adds
        if i < len(urls_to_add) - 1:
            time.sleep(1)

    # Wait for processing
    if not args.no_wait and source_ids:
        wait_for_sources(notebook_id, source_ids, args.timeout)

    # Write notebook ID
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(notebook_id)
        print(f"\nNotebook ID written to: {args.output}")

    # Summary
    print(f"\n{'='*50}")
    print(f"Notebook ID: {notebook_id}")
    print(f"Sources added: {len(source_ids)}/{len(urls_to_add)}")
    print(f"\nNext steps:")
    print(f"  notebooklm use {notebook_id}")
    print(f"  notebooklm generate audio \"Focus on key insights\"")
    print(f"  notebooklm generate report --format study-guide")


if __name__ == "__main__":
    main()
