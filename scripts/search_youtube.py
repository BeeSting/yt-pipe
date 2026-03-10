#!/usr/bin/env python3
"""YouTube search and caption extraction using yt-dlp.

Searches YouTube for videos matching a query, extracts metadata and captions,
and outputs a JSON file for downstream processing.

Usage:
    python search_youtube.py "AI infrastructure trends" --max-results 10 --output videos.json
    python search_youtube.py --urls "https://youtube.com/watch?v=ID1" "https://youtube.com/watch?v=ID2" --output videos.json
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def run_yt_dlp(args: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    """Run yt-dlp with the given arguments."""
    cmd = ["yt-dlp"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def search_youtube(query: str, max_results: int = 5, sleep_interval: float = 2.0) -> list[dict]:
    """Search YouTube and return video metadata."""
    print(f"Searching YouTube for: {query} (max {max_results} results)")

    args = [
        f"ytsearch{max_results}:{query}",
        "--print-json",
        "--no-download",
        "--sleep-interval", str(sleep_interval),
        "--no-warnings",
    ]

    result = run_yt_dlp(args, timeout=max_results * 30 + 60)

    if result.returncode != 0:
        print(f"Warning: yt-dlp exited with code {result.returncode}", file=sys.stderr)
        if result.stderr:
            print(f"stderr: {result.stderr[:500]}", file=sys.stderr)

    videos = []
    for line in result.stdout.strip().split("\n"):
        if not line.strip():
            continue
        try:
            data = json.loads(line)
            video = {
                "id": data.get("id", ""),
                "title": data.get("title", "Unknown"),
                "url": data.get("webpage_url", f"https://www.youtube.com/watch?v={data.get('id', '')}"),
                "channel": data.get("channel", data.get("uploader", "Unknown")),
                "upload_date": data.get("upload_date", ""),
                "view_count": data.get("view_count", 0),
                "duration": data.get("duration", 0),
                "description": data.get("description", ""),
            }
            videos.append(video)
        except json.JSONDecodeError:
            continue

    print(f"Found {len(videos)} videos")
    return videos


def extract_captions(video_id: str, url: str, temp_dir: str) -> str | None:
    """Extract captions for a single video using yt-dlp."""
    args = [
        url,
        "--write-auto-sub",
        "--write-sub",
        "--sub-langs", "en.*,en",
        "--skip-download",
        "--sub-format", "vtt/srt/best",
        "--output", os.path.join(temp_dir, f"{video_id}.%(ext)s"),
        "--no-warnings",
        "--quiet",
    ]

    try:
        result = run_yt_dlp(args, timeout=60)
    except subprocess.TimeoutExpired:
        return None

    # Look for subtitle files
    for ext in ["en.vtt", "en.srt", "en-orig.vtt", "en-orig.srt",
                "en-US.vtt", "en-US.srt", "en.vtt", "en.srt"]:
        sub_file = os.path.join(temp_dir, f"{video_id}.{ext}")
        if os.path.exists(sub_file):
            return parse_subtitle_file(sub_file)

    # Try any subtitle file that was created
    import glob
    sub_files = glob.glob(os.path.join(temp_dir, f"{video_id}.*"))
    for f in sub_files:
        if f.endswith((".vtt", ".srt")):
            return parse_subtitle_file(f)

    return None


def parse_subtitle_file(filepath: str) -> str:
    """Parse VTT/SRT subtitle file into plain text."""
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()

    lines = []
    seen = set()

    for line in content.split("\n"):
        line = line.strip()
        # Skip VTT headers, timestamps, sequence numbers, and empty lines
        if not line:
            continue
        if line.startswith("WEBVTT"):
            continue
        if line.startswith("NOTE"):
            continue
        if "-->" in line:
            continue
        if line.startswith("Kind:") or line.startswith("Language:"):
            continue
        # Skip pure numeric lines (SRT sequence numbers)
        if line.isdigit():
            continue
        # Remove HTML-like tags
        import re
        line = re.sub(r"<[^>]+>", "", line)
        line = line.strip()

        if line and line not in seen:
            seen.add(line)
            lines.append(line)

    return " ".join(lines)


def process_urls(urls: list[str]) -> list[dict]:
    """Process specific YouTube URLs (skip search)."""
    print(f"Processing {len(urls)} video URLs")
    videos = []

    for url in urls:
        args = [url, "--print-json", "--no-download", "--no-warnings"]
        result = run_yt_dlp(args, timeout=30)

        if result.returncode == 0 and result.stdout.strip():
            try:
                data = json.loads(result.stdout.strip().split("\n")[0])
                video = {
                    "id": data.get("id", ""),
                    "title": data.get("title", "Unknown"),
                    "url": data.get("webpage_url", url),
                    "channel": data.get("channel", data.get("uploader", "Unknown")),
                    "upload_date": data.get("upload_date", ""),
                    "view_count": data.get("view_count", 0),
                    "duration": data.get("duration", 0),
                    "description": data.get("description", ""),
                }
                videos.append(video)
            except json.JSONDecodeError:
                print(f"Warning: Could not parse metadata for {url}", file=sys.stderr)
                videos.append({
                    "id": url.split("v=")[-1].split("&")[0] if "v=" in url else url,
                    "title": "Unknown",
                    "url": url,
                    "channel": "Unknown",
                    "upload_date": "",
                    "view_count": 0,
                    "duration": 0,
                    "description": "",
                })
        else:
            print(f"Warning: Could not fetch metadata for {url}", file=sys.stderr)
            videos.append({
                "id": url.split("v=")[-1].split("&")[0] if "v=" in url else url,
                "title": "Unknown",
                "url": url,
                "channel": "Unknown",
                "upload_date": "",
                "view_count": 0,
                "duration": 0,
                "description": "",
            })

    return videos


def main():
    parser = argparse.ArgumentParser(description="Search YouTube and extract captions")
    parser.add_argument("query", nargs="?", help="Search query")
    parser.add_argument("--urls", nargs="+", help="Specific YouTube URLs (skip search)")
    parser.add_argument("--max-results", type=int, default=5, help="Max search results (default: 5)")
    parser.add_argument("--output", "-o", default="videos.json", help="Output JSON file (default: videos.json)")
    parser.add_argument("--sleep-interval", type=float, default=2.0, help="Sleep between requests (default: 2.0)")
    parser.add_argument("--no-captions", action="store_true", help="Skip caption extraction")

    args = parser.parse_args()

    if not args.query and not args.urls:
        parser.error("Either a search query or --urls must be provided")

    # Get video metadata
    if args.urls:
        videos = process_urls(args.urls)
    else:
        videos = search_youtube(args.query, args.max_results, args.sleep_interval)

    if not videos:
        print("No videos found.", file=sys.stderr)
        sys.exit(1)

    # Extract captions
    if not args.no_captions:
        with tempfile.TemporaryDirectory() as temp_dir:
            for i, video in enumerate(videos):
                video_id = video["id"]
                url = video["url"]
                print(f"  [{i+1}/{len(videos)}] Extracting captions: {video['title'][:60]}...")

                captions = extract_captions(video_id, url, temp_dir)
                if captions:
                    video["captions"] = captions
                    video["has_captions"] = True
                    print(f"    → {len(captions)} chars of captions")
                else:
                    # Fall back to description
                    video["captions"] = video.get("description", "")
                    video["has_captions"] = False
                    print(f"    → No captions, using description ({len(video['captions'])} chars)")

                if i < len(videos) - 1:
                    time.sleep(args.sleep_interval)
    else:
        for video in videos:
            video["captions"] = ""
            video["has_captions"] = False

    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(videos, f, indent=2, ensure_ascii=False)

    print(f"\nWrote {len(videos)} videos to {output_path}")

    # Summary
    with_caps = sum(1 for v in videos if v.get("has_captions"))
    print(f"  With captions: {with_caps}/{len(videos)}")
    for v in videos:
        cap_status = "✓ captions" if v.get("has_captions") else "✗ no captions"
        views = f"{v.get('view_count', 0):,}" if v.get("view_count") else "?"
        print(f"  - {v['title'][:60]} ({views} views) [{cap_status}]")


if __name__ == "__main__":
    main()
